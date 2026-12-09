"""Backward-compatible shim.

The sentiment logic now lives in ncc/sentiment.py. This file was empty in the
original prototype; it re-exports the real implementation so any old reference
to `sentiment_scores` keeps working.
"""
from ncc.sentiment import daily_sentiment, score_texts  # noqa: F401
