"""Next-day direction model: binary classification, evaluated time-aware.

This fixes the three problems in the 2023 prototype:
  1. Target is direction (up/down), not the raw price change (regression).
  2. No shuffled train/test split — data is split chronologically, so the
     model is never trained on the future and tested on the past.
  3. No leakage features — only the lagged features in FEATURE_COLUMNS are used,
     never same-day Close-derived columns.

Honesty note: predicting daily direction from public sentiment is genuinely
hard. Accuracy in the low-to-mid 50s% is a realistic result, not a failure.
Always read accuracy against the majority-class baseline this reports.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .features import FEATURE_COLUMNS, TARGET_COLUMN


@dataclass
class ModelReport:
    n_rows: int
    n_features: int
    baseline_accuracy: float  # always predict the training-majority class
    holdout_accuracy: float
    holdout_precision: float
    holdout_auc: float
    cv_accuracy_mean: float
    cv_accuracy_std: float
    feature_importance: dict = field(default_factory=dict)

    def summary(self) -> str:
        lift = self.holdout_accuracy - self.baseline_accuracy
        lines = [
            f"rows={self.n_rows}  features={self.n_features}",
            f"baseline (majority class): {self.baseline_accuracy:.3f}",
            f"holdout accuracy:          {self.holdout_accuracy:.3f}  "
            f"({'+' if lift >= 0 else ''}{lift:.3f} vs baseline)",
            f"holdout precision (up):    {self.holdout_precision:.3f}",
            f"holdout ROC-AUC:           {self.holdout_auc:.3f}",
            f"walk-forward CV accuracy:  {self.cv_accuracy_mean:.3f} +/- {self.cv_accuracy_std:.3f}",
        ]
        return "\n".join(lines)


def _make_estimator(kind: str):
    if kind == "logistic":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    if kind == "forest":
        return RandomForestClassifier(
            n_estimators=300, max_depth=5, min_samples_leaf=20, random_state=42, n_jobs=-1
        )
    raise ValueError(f"unknown model kind: {kind}")


def train_direction_model(table: pd.DataFrame, kind: str = "forest", test_fraction: float = 0.2) -> ModelReport:
    """Train and evaluate on a chronological split of the feature table.

    `table` must come from features.build_feature_table (already sorted by date).
    """
    if len(table) < 60:
        raise ValueError(f"need at least ~60 rows to evaluate meaningfully, got {len(table)}")

    X = table[FEATURE_COLUMNS].to_numpy()
    y = table[TARGET_COLUMN].astype(int).to_numpy()

    split = int(len(table) * (1 - test_fraction))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    # Baseline: always predict the class that was most common in training.
    majority = int(round(y_train.mean()))
    baseline_acc = accuracy_score(y_test, np.full_like(y_test, majority))

    est = _make_estimator(kind)
    est.fit(X_train, y_train)
    pred = est.predict(X_test)
    try:
        proba = est.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, proba) if len(set(y_test)) > 1 else float("nan")
    except Exception:
        auc = float("nan")

    # Walk-forward cross-validation on the training portion only.
    cv_scores = []
    tscv = TimeSeriesSplit(n_splits=5)
    for tr, va in tscv.split(X_train):
        if len(set(y_train[tr])) < 2:
            continue
        m = _make_estimator(kind)
        m.fit(X_train[tr], y_train[tr])
        cv_scores.append(accuracy_score(y_train[va], m.predict(X_train[va])))
    cv_scores = cv_scores or [float("nan")]

    importance = {}
    if kind == "forest":
        importance = dict(
            sorted(
                zip(FEATURE_COLUMNS, est.feature_importances_),
                key=lambda kv: kv[1],
                reverse=True,
            )
        )

    return ModelReport(
        n_rows=len(table),
        n_features=len(FEATURE_COLUMNS),
        baseline_accuracy=baseline_acc,
        holdout_accuracy=accuracy_score(y_test, pred),
        holdout_precision=precision_score(y_test, pred, zero_division=0),
        holdout_auc=auc,
        cv_accuracy_mean=float(np.nanmean(cv_scores)),
        cv_accuracy_std=float(np.nanstd(cv_scores)),
        feature_importance=importance,
    )
