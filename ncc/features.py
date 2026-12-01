"""Join price features and daily sentiment into one model-ready table."""
from __future__ import annotations

import pandas as pd

from .indicators import PRICE_FEATURE_COLUMNS
from .sentiment import SENTIMENT_FEATURE_COLUMNS

FEATURE_COLUMNS = PRICE_FEATURE_COLUMNS + SENTIMENT_FEATURE_COLUMNS
TARGET_COLUMN = "target_up"


def build_feature_table(price_frames: pd.DataFrame, daily_sent: pd.DataFrame) -> pd.DataFrame:
    """Left-join sentiment onto prices per (ticker, date).

    Days with no text get neutral sentiment (zeros) plus has_sentiment=0, so
    the model still sees every trading day. Rows with no known next-day target
    or incomplete price features are dropped. Result is sorted by date, which
    is what the time-aware split relies on.
    """
    prices = price_frames.reset_index()  # 'date' becomes a column
    if "date" not in prices.columns:
        prices = prices.rename(columns={prices.columns[0]: "date"})

    if daily_sent is None or daily_sent.empty:
        merged = prices.copy()
        for col in SENTIMENT_FEATURE_COLUMNS:
            merged[col] = 0.0
        merged["has_sentiment"] = 0
    else:
        merged = prices.merge(daily_sent, on=["ticker", "date"], how="left")
        merged["has_sentiment"] = merged["sent_count"].notna().astype(int)
        for col in SENTIMENT_FEATURE_COLUMNS:
            merged[col] = merged[col].fillna(0.0)

    merged = merged.dropna(subset=[TARGET_COLUMN, *PRICE_FEATURE_COLUMNS])
    merged = merged.sort_values("date").reset_index(drop=True)
    return merged
