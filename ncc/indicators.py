"""Technical indicators and price-derived features.

Everything here is a pure function of a price DataFrame with the standard
yfinance columns (Open, High, Low, Close, Volume) indexed by date.
"""
import numpy as np
import pandas as pd


def rsi(close: pd.Series, window: int = 14) -> pd.Series:
    """Wilder-style RSI. Returns values in [0, 100]."""
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = -delta.clip(upper=0.0)
    avg_gain = gain.ewm(alpha=1 / window, min_periods=window, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / window, min_periods=window, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    out = 100 - (100 / (1 + rs))
    return out.fillna(50.0)  # neutral before enough history


def add_price_features(data: pd.DataFrame) -> pd.DataFrame:
    """Add a set of lagged, leak-free features to a price frame.

    Every feature uses only information available at or before the close of
    that row's day, so a row can legitimately be used to predict the *next*
    day's move.
    """
    df = data.copy()
    close = df["Close"]

    df["return_1d"] = close.pct_change()
    df["return_5d"] = close.pct_change(5)
    df["volume_change"] = df["Volume"].pct_change()
    df["rsi_14"] = rsi(close, 14)

    # Distance from short/long moving averages (momentum proxies)
    sma_10 = close.rolling(10, min_periods=1).mean()
    sma_30 = close.rolling(30, min_periods=1).mean()
    df["px_vs_sma10"] = close / sma_10 - 1
    df["px_vs_sma30"] = close / sma_30 - 1

    # Realised volatility over the trailing window
    df["volatility_10d"] = df["return_1d"].rolling(10, min_periods=2).std()

    # Intraday range as a fraction of close
    df["hl_range"] = (df["High"] - df["Low"]) / close

    return df


PRICE_FEATURE_COLUMNS = [
    "return_1d",
    "return_5d",
    "volume_change",
    "rsi_14",
    "px_vs_sma10",
    "px_vs_sma30",
    "volatility_10d",
    "hl_range",
]


def add_direction_target(data: pd.DataFrame) -> pd.DataFrame:
    """Add the binary classification target: did the NEXT day close up?

    1 if next day's close > today's close, else 0. The last row has no
    known next day and is dropped by the feature builder.
    """
    df = data.copy()
    next_close = df["Close"].shift(-1)
    df["target_up"] = (next_close > df["Close"]).astype("float")
    df.loc[df["Close"].shift(-1).isna(), "target_up"] = np.nan
    return df
