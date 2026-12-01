"""Smoke + correctness tests that run offline (no network, no API keys).

We synthesise a price series and a text corpus, then push them through the
real feature-build, sentiment, and model code.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ncc.features import FEATURE_COLUMNS, build_feature_table
from ncc.indicators import add_direction_target, add_price_features, rsi
from ncc.model import train_direction_model
from ncc.sentiment import daily_sentiment, score_texts


def _synthetic_prices(n=400, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2022-01-03", periods=n)
    # Random walk with slight drift so direction isn't degenerate.
    steps = rng.normal(0.0005, 0.02, n)
    close = 100 * np.exp(np.cumsum(steps))
    high = close * (1 + rng.uniform(0, 0.02, n))
    low = close * (1 - rng.uniform(0, 0.02, n))
    open_ = close * (1 + rng.normal(0, 0.01, n))
    vol = rng.integers(1_000_000, 5_000_000, n).astype(float)
    df = pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": vol}, index=dates
    )
    df.index.name = "date"
    return df


def test_rsi_bounds():
    df = _synthetic_prices()
    r = rsi(df["Close"])
    assert r.between(0, 100).all()


def test_no_target_leakage_in_features():
    # The feature set must not include the target or raw next-day info.
    assert "target_up" not in FEATURE_COLUMNS
    assert all("Next" not in c for c in FEATURE_COLUMNS)


def test_feature_table_builds_and_sorts():
    df = _synthetic_prices()
    df = add_price_features(df)
    df = add_direction_target(df)
    df["ticker"] = "TEST"
    table = build_feature_table(df, daily_sent=pd.DataFrame())
    assert len(table) > 300
    assert table["date"].is_monotonic_increasing
    assert table["target_up"].notna().all()
    assert not table[FEATURE_COLUMNS].isna().any().any()


def test_sentiment_scoring_and_aggregation():
    texts = pd.DataFrame(
        {
            "date": pd.to_datetime(["2022-01-03", "2022-01-03", "2022-01-04"]),
            "ticker": ["TEST", "TEST", "TEST"],
            "text": ["great earnings, stock soars", "terrible crash, huge losses", "flat day"],
        }
    )
    scored = score_texts(texts)
    assert scored["compound"].iloc[0] > 0
    assert scored["compound"].iloc[1] < 0
    daily = daily_sentiment(scored)
    assert set(["sent_mean", "sent_count"]).issubset(daily.columns)
    assert daily[daily["date"] == "2022-01-03"]["sent_count"].iloc[0] == 2


def test_model_trains_and_reports():
    df = _synthetic_prices()
    df = add_price_features(df)
    df = add_direction_target(df)
    df["ticker"] = "TEST"
    table = build_feature_table(df, daily_sent=pd.DataFrame())
    report = train_direction_model(table, kind="forest")
    # On a pure random walk the model shouldn't beat the baseline by much —
    # we only assert the machinery produces sane numbers.
    assert 0.0 <= report.holdout_accuracy <= 1.0
    assert 0.0 <= report.baseline_accuracy <= 1.0
    assert report.n_features == len(FEATURE_COLUMNS)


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
