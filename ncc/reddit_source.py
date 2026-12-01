"""Reddit as a dated-text source, per ticker.

Needs Reddit API credentials in .env (see .env.example). This supersedes the
old karma-ranking scraper for the modelling pipeline, though that logic still
lives in the repo's reddit_scraper.py if you want influential-author weighting
later.
"""
from __future__ import annotations

import re

import pandas as pd

from .config import reddit_credentials

DEFAULT_SUBREDDITS = ["stocks", "StockMarket", "investing", "wallstreetbets", "pennystocks"]
_CASHTAG = re.compile(r"\$([A-Za-z]{1,5})\b")


def _reddit_client():
    import praw

    c = reddit_credentials()
    return praw.Reddit(
        client_id=c["CLIENT_ID"],
        client_secret=c["CLIENT_SECRET"],
        user_agent=c["USER_AGENT"],
        username=c["USERNAME"],
        password=c["PASSWORD"],
    )


def mentions_ticker(text: str, ticker: str) -> bool:
    """True if the post plausibly refers to this ticker ($TSLA or whole-word TSLA)."""
    up = ticker.upper()
    if f"${up}" in text.upper():
        return True
    return re.search(rf"\b{re.escape(up)}\b", text.upper()) is not None


def fetch_reddit_posts(tickers, subreddits=None, post_limit: int = 200, reddit=None) -> pd.DataFrame:
    """Scan hot/new posts across subreddits, keep those mentioning a ticker.

    Returns columns: date, ticker, text, source. One row per (post, ticker)
    so a post naming two tickers contributes to both.
    """
    subreddits = subreddits or DEFAULT_SUBREDDITS
    reddit = reddit or _reddit_client()
    tickers = [t.upper() for t in tickers]

    rows = []
    for sub in subreddits:
        for post in reddit.subreddit(sub).new(limit=post_limit):
            text = f"{post.title}. {getattr(post, 'selftext', '') or ''}".strip()
            date = pd.Timestamp(post.created_utc, unit="s").normalize()
            for t in tickers:
                if mentions_ticker(text, t):
                    rows.append({"date": date, "ticker": t, "text": text, "source": f"reddit:{sub}"})
    return pd.DataFrame(rows)
