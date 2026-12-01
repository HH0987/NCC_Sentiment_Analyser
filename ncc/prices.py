"""Price history via yfinance, turned into a model-ready feature frame."""
from __future__ import annotations

import pandas as pd

from .indicators import add_direction_target, add_price_features


def get_price_history(ticker: str, start, end) -> pd.DataFrame:
    """Download daily OHLCV for one ticker. Returns a flat-column frame
    indexed by date (tz-naive), or an empty frame if nothing came back."""
    import yfinance as yf

    data = yf.download(
        ticker, start=start, end=end, auto_adjust=True, progress=False
    )
    if data is None or len(data) == 0:
        return pd.DataFrame()
    # yfinance may return a MultiIndex column frame for a single ticker
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    data.index = pd.to_datetime(data.index).tz_localize(None)
    data.index.name = "date"
    return data


def build_price_frame(ticker: str, start, end) -> pd.DataFrame:
    """Full price-feature frame for one ticker: OHLCV + features + target.

    Columns include the PRICE_FEATURE_COLUMNS, 'target_up', and 'ticker'.
    """
    raw = get_price_history(ticker, start, end)
    if raw.empty:
        return pd.DataFrame()
    df = add_price_features(raw)
    df = add_direction_target(df)
    df["ticker"] = ticker
    return df
