"""Offline validation of the dislocation detector.

We build a calm synthetic series, inject known large shocks on specific days,
and check the unsupervised layer flags most of them (recall) without flagging
everything (the quiet days stay unflagged).
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ncc.dislocation import analyse_dislocations, flag_anomalies, label_reversion
from ncc.features import FEATURE_COLUMNS
from ncc.indicators import add_direction_target, add_price_features


def _series_with_shocks(n=500, shock_days=None, seed=3):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2021-01-04", periods=n)
    steps = rng.normal(0.0002, 0.008, n)  # calm baseline
    shock_days = shock_days or [80, 160, 240, 320, 400]
    for d in shock_days:
        steps[d] += rng.choice([-1, 1]) * rng.uniform(0.08, 0.12)  # big unexplained move
    close = 100 * np.exp(np.cumsum(steps))
    df = pd.DataFrame(
        {
            "Open": close * (1 + rng.normal(0, 0.002, n)),
            "High": close * (1 + rng.uniform(0, 0.005, n)),
            "Low": close * (1 - rng.uniform(0, 0.005, n)),
            "Close": close,
            "Volume": rng.integers(1_000_000, 2_000_000, n).astype(float),
        },
        index=dates,
    )
    df.index.name = "date"
    return df, shock_days


def _feature_table(df):
    df = add_price_features(df)
    df = add_direction_target(df)
    df["ticker"] = "TEST"
    for c in FEATURE_COLUMNS:
        if c not in df.columns:
            df[c] = 0.0  # neutral sentiment (no text in this synthetic test)
    return df.reset_index().dropna(subset=["return_1d"]).reset_index(drop=True)


def test_detector_catches_injected_shocks():
    df, shocks = _series_with_shocks()
    table = _feature_table(df)
    flagged = flag_anomalies(table)
    flagged_idx = set(flagged.index[flagged["dislocation"] == 1])
    # Each shock shows up as a big return on that row; check recall.
    hits = sum(any(abs(s_idx - fi) <= 1 for fi in flagged_idx) for s_idx in shocks)
    assert hits >= 4, f"only caught {hits}/5 injected shocks"
    # Sanity: it shouldn't flag the overwhelming majority of calm days.
    assert flagged["dislocation"].mean() < 0.25


def test_reversion_labelling_is_leakfree():
    df, _ = _series_with_shocks()
    table = _feature_table(df)
    labelled = label_reversion(flag_anomalies(table), horizon=3)
    # reverted must never be in the model features, and last rows are NaN.
    assert "reverted" not in FEATURE_COLUMNS
    assert "fwd_return" not in FEATURE_COLUMNS
    assert labelled["reverted"].isna().sum() >= 1


def test_full_workflow_runs():
    df, _ = _series_with_shocks(n=600)
    table = _feature_table(df)
    annotated, report = analyse_dislocations(table, horizon=3, kind="tree")
    assert "dislocation" in annotated.columns
    # report may be None if too few flagged days; if present, numbers are sane.
    if report is not None:
        assert 0.0 <= report.model_accuracy <= 1.0
        assert 0.0 <= report.base_reversion_rate <= 1.0


if __name__ == "__main__":
    import traceback

    passed = failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
                passed += 1
            except Exception:
                print(f"FAIL {name}")
                traceback.print_exc()
                failed += 1
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
