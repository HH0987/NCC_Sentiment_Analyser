"""Sentiment scoring (VADER) and aggregation to per-ticker, per-day features."""
from __future__ import annotations

import pandas as pd

_SIA = None
SENTIMENT_FEATURE_COLUMNS = ["sent_mean", "sent_pos_share", "sent_neg_share", "sent_count"]


def _analyser():
    """Lazily build a VADER analyser.

    Prefers the standalone `vaderSentiment` package (bundles its own lexicon,
    works offline with no download). Falls back to NLTK's VADER if that's what
    is installed instead.
    """
    global _SIA
    if _SIA is None:
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

            _SIA = SentimentIntensityAnalyzer()
        except ImportError:
            import nltk
            from nltk.sentiment import SentimentIntensityAnalyzer

            try:
                _SIA = SentimentIntensityAnalyzer()
            except LookupError:
                nltk.download("vader_lexicon", quiet=True)
                _SIA = SentimentIntensityAnalyzer()
    return _SIA


def score_texts(texts: pd.DataFrame) -> pd.DataFrame:
    """Add a 'compound' column (VADER, in [-1, 1]) to a text frame.

    `texts` needs a 'text' column; 'date' and 'ticker' are passed through.
    """
    if texts.empty:
        return texts.assign(compound=pd.Series(dtype="float"))
    sia = _analyser()
    out = texts.copy()
    out["compound"] = out["text"].fillna("").map(lambda s: sia.polarity_scores(s)["compound"])
    return out


def daily_sentiment(scored: pd.DataFrame) -> pd.DataFrame:
    """Aggregate scored text to one row per (ticker, date).

    Produces SENTIMENT_FEATURE_COLUMNS: mean compound, share of positive and
    negative items, and the item count (a confidence proxy).
    """
    if scored.empty:
        return pd.DataFrame(columns=["ticker", "date", *SENTIMENT_FEATURE_COLUMNS])

    def agg(g: pd.DataFrame) -> pd.Series:
        n = len(g)
        return pd.Series(
            {
                "sent_mean": g["compound"].mean(),
                "sent_pos_share": (g["compound"] > 0.05).sum() / n,
                "sent_neg_share": (g["compound"] < -0.05).sum() / n,
                "sent_count": float(n),
            }
        )

    return (
        scored.groupby(["ticker", "date"], as_index=False)
        .apply(agg, include_groups=False)
        .reset_index(drop=True)
    )
