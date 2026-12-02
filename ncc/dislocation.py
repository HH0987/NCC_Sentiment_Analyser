"""Price-dislocation detection: unsupervised anomaly flagging + supervised reversion.

A *dislocation* is a day whose price move is large and poorly explained by
sentiment and recent price behaviour — a candidate over-reaction. Two layers,
as requested:

1. Unsupervised (noise / anomaly):
   - Robust-standardise the feature space.
   - DBSCAN clusters ordinary days; the points it labels noise (cluster -1)
     are the anomalous days.
   - A residual "dislocation score": fit a quick linear model of the daily
     return on sentiment + momentum, and measure how far the actual move sits
     from it. A large standardised residual = a dislocation.
   A day is flagged if DBSCAN calls it noise OR its residual z-score is extreme.

2. Supervised (what happens next):
   - For flagged dislocations, a decision-tree / gradient-boosted classifier
     predicts whether the move mean-reverts over the next `horizon` days.
   - Evaluated chronologically (no shuffle) against the base reversion rate.

Honesty: this surfaces *candidates* and estimates reversion odds a few points
above chance at best. It is not, and cannot be, a 98%-accurate oracle — no
model of daily moves built on public data is. Read every accuracy against the
base rate this reports.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LinearRegression
from sklearn.metrics import accuracy_score, precision_score
from sklearn.preprocessing import RobustScaler
from sklearn.tree import DecisionTreeClassifier

from .features import FEATURE_COLUMNS

# Features that describe "what the day looked like" for anomaly detection.
ANOMALY_FEATURES = [c for c in FEATURE_COLUMNS if c in (
    "return_1d", "return_5d", "volume_change", "volatility_10d", "hl_range",
    "sent_mean", "sent_count",
)]
# What we try to explain the daily return with (residual model).
EXPLAIN_FEATURES = ["sent_mean", "return_5d", "rsi_14", "px_vs_sma10"]


def flag_anomalies(table: pd.DataFrame, eps: float = 1.5, min_samples: int = 10,
                   residual_z: float = 2.0) -> pd.DataFrame:
    """Add unsupervised dislocation flags to the feature table.

    Adds columns:
      dbscan_noise   1 if DBSCAN labels the day an outlier (cluster -1)
      resid_z        standardised residual of return vs sentiment+momentum fit
      dislocation    1 if dbscan_noise OR |resid_z| >= residual_z
    """
    df = table.copy()

    feats = [c for c in ANOMALY_FEATURES if c in df.columns]
    X = RobustScaler().fit_transform(df[feats].fillna(0.0).to_numpy())
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(X)
    df["dbscan_noise"] = (labels == -1).astype(int)

    expl = [c for c in EXPLAIN_FEATURES if c in df.columns]
    y_ret = df["return_1d"].fillna(0.0).to_numpy()
    Xe = df[expl].fillna(0.0).to_numpy()
    lin = LinearRegression().fit(Xe, y_ret)
    resid = y_ret - lin.predict(Xe)
    sd = resid.std() or 1.0
    df["resid_z"] = resid / sd

    df["dislocation"] = ((df["dbscan_noise"] == 1) | (df["resid_z"].abs() >= residual_z)).astype(int)
    return df


def label_reversion(table: pd.DataFrame, horizon: int = 3) -> pd.DataFrame:
    """Label whether each day's move reverts over the next `horizon` days.

    reverted = 1 if the sign of the cumulative forward return over the next
    `horizon` days is opposite to today's move (i.e. the move partly unwinds).
    Uses future returns for the TARGET only — never as a feature.
    """
    df = table.copy().sort_values(["ticker", "date"])
    fwd = (
        df.groupby("ticker")["return_1d"]
        .apply(lambda s: s.shift(-1).rolling(horizon).sum().shift(-(horizon - 1)))
        .reset_index(level=0, drop=True)
    )
    df["fwd_return"] = fwd
    df["reverted"] = ((np.sign(df["fwd_return"]) != np.sign(df["return_1d"]))
                      & df["fwd_return"].notna()).astype(float)
    df.loc[df["fwd_return"].isna(), "reverted"] = np.nan
    return df


@dataclass
class DislocationReport:
    n_days: int
    n_dislocations: int
    dislocation_rate: float
    n_evaluated: int
    base_reversion_rate: float
    model_accuracy: float
    model_precision: float
    lift_vs_base: float

    def summary(self) -> str:
        return "\n".join([
            f"days analysed:            {self.n_days}",
            f"dislocations flagged:     {self.n_dislocations} ({self.dislocation_rate:.1%})",
            f"evaluated (with outcome): {self.n_evaluated}",
            f"base reversion rate:      {self.base_reversion_rate:.3f}",
            f"model accuracy:           {self.model_accuracy:.3f} "
            f"({'+' if self.lift_vs_base >= 0 else ''}{self.lift_vs_base:.3f} vs base)",
            f"model precision (revert): {self.model_precision:.3f}",
        ])


def _estimator(kind: str):
    if kind == "tree":
        return DecisionTreeClassifier(max_depth=4, min_samples_leaf=15, random_state=42)
    if kind == "gbt":
        return GradientBoostingClassifier(random_state=42)
    raise ValueError(f"unknown kind: {kind}")


def analyse_dislocations(table: pd.DataFrame, horizon: int = 3, kind: str = "gbt",
                         test_fraction: float = 0.2) -> tuple[pd.DataFrame, DislocationReport | None]:
    """Full dislocation workflow: flag anomalies, label reversion, train a
    time-aware reversion classifier on the flagged days.

    Returns (annotated_table, report). report is None if too few flagged days
    have a known outcome to evaluate.
    """
    flagged = flag_anomalies(table)
    flagged = label_reversion(flagged, horizon=horizon)

    evaluable = flagged[(flagged["dislocation"] == 1) & flagged["reverted"].notna()]
    evaluable = evaluable.sort_values("date")

    report = None
    if len(evaluable) >= 40:
        X = evaluable[FEATURE_COLUMNS].fillna(0.0).to_numpy()
        y = evaluable["reverted"].astype(int).to_numpy()
        split = int(len(evaluable) * (1 - test_fraction))
        Xtr, Xte, ytr, yte = X[:split], X[split:], y[:split], y[split:]
        base = int(round(ytr.mean()))
        base_acc = accuracy_score(yte, np.full_like(yte, base))
        est = _estimator(kind).fit(Xtr, ytr)
        pred = est.predict(Xte)
        acc = accuracy_score(yte, pred)
        report = DislocationReport(
            n_days=len(flagged),
            n_dislocations=int(flagged["dislocation"].sum()),
            dislocation_rate=flagged["dislocation"].mean(),
            n_evaluated=len(evaluable),
            base_reversion_rate=float(y.mean()),
            model_accuracy=acc,
            model_precision=precision_score(yte, pred, zero_division=0),
            lift_vs_base=acc - base_acc,
        )
    return flagged, report
