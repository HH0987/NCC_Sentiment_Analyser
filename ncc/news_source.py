"""Financial news headlines via free RSS feeds (no API key required).

Replaces the old Twitter scraper. Each feed entry becomes one dated text
row: (date, ticker, text, source). Headlines are deliberately short, which
VADER handles well.
"""
from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

# {ticker} is substituted in. Both are keyless and public.
FEED_TEMPLATES = {
    "yahoo": "https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US",
    "google": "https://news.google.com/rss/search?q={ticker}+stock&hl=en-US&gl=US&ceid=US:en",
}


def _entry_date(entry) -> pd.Timestamp | None:
    for key in ("published_parsed", "updated_parsed"):
        t = getattr(entry, key, None) or (entry.get(key) if hasattr(entry, "get") else None)
        if t:
            return pd.Timestamp(datetime(*t[:6], tzinfo=timezone.utc)).tz_localize(None).normalize()
    return None


def fetch_news(ticker: str, feeds=("yahoo", "google")) -> pd.DataFrame:
    """Pull current headlines for one ticker from the named RSS feeds.

    Returns columns: date, ticker, text, source. RSS only exposes recent
    items, so this is a *forward-looking* collector — run it on a schedule to
    accumulate history in your own cache rather than expecting back-fill.
    """
    import feedparser

    rows = []
    for name in feeds:
        url = FEED_TEMPLATES[name].format(ticker=ticker)
        parsed = feedparser.parse(url)
        for entry in parsed.entries:
            title = getattr(entry, "title", "") or ""
            summary = getattr(entry, "summary", "") or ""
            text = (title + ". " + summary).strip(". ").strip()
            if not text:
                continue
            rows.append(
                {
                    "date": _entry_date(entry),
                    "ticker": ticker,
                    "text": text,
                    "source": f"news:{name}",
                }
            )
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.dropna(subset=["date"]).reset_index(drop=True)
    return df
