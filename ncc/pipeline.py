"""End-to-end orchestration: prices + text -> sentiment -> features -> model."""
from __future__ import annotations

import os
from datetime import datetime

import pandas as pd

from .features import build_feature_table
from .model import ModelReport, train_direction_model
from .prices import build_price_frame
from .sentiment import daily_sentiment, score_texts

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data_cache")
CORPUS_PATH = os.path.join(CACHE_DIR, "text_corpus.csv")


def collect_text(tickers, use_news=True, use_reddit=False) -> pd.DataFrame:
    """Gather dated text rows from the enabled sources for the given tickers."""
    frames = []
    if use_news:
        from .news_source import fetch_news

        for t in tickers:
            try:
                frames.append(fetch_news(t))
            except Exception as e:  # one feed failing shouldn't sink the run
                print(f"  [news] {t} failed: {e}")
    if use_reddit:
        from .reddit_source import fetch_reddit_posts

        try:
            frames.append(fetch_reddit_posts(tickers))
        except Exception as e:
            print(f"  [reddit] failed: {e}")

    frames = [f for f in frames if f is not None and not f.empty]
    if not frames:
        return pd.DataFrame(columns=["date", "ticker", "text", "source"])
    return pd.concat(frames, ignore_index=True)


def update_corpus(new_text: pd.DataFrame, path: str = CORPUS_PATH) -> pd.DataFrame:
    """Append new text to the on-disk corpus and de-duplicate.

    RSS only serves recent items, so history is built up by running this
    repeatedly (e.g. a daily scheduled task) rather than back-filled.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    existing = pd.read_csv(path, parse_dates=["date"]) if os.path.exists(path) else pd.DataFrame()
    combined = pd.concat([existing, new_text], ignore_index=True)
    if not combined.empty:
        combined = combined.drop_duplicates(subset=["ticker", "date", "text"]).reset_index(drop=True)
        combined.to_csv(path, index=False)
    return combined


def run_pipeline(
    tickers,
    start,
    end=None,
    use_news=True,
    use_reddit=False,
    model_kind="forest",
) -> tuple[pd.DataFrame, ModelReport | None]:
    """Run the whole thing and return (feature_table, report).

    report is None if there aren't enough rows to evaluate yet.
    """
    end = end or datetime.today().strftime("%Y-%m-%d")
    tickers = [t.upper() for t in tickers]

    print(f"[1/5] Prices for {len(tickers)} ticker(s)...")
    price_frames = [build_price_frame(t, start, end) for t in tickers]
    price_frames = [f for f in price_frames if not f.empty]
    if not price_frames:
        raise RuntimeError("No price data returned for any ticker.")
    prices = pd.concat(price_frames)  # each frame is indexed by date with a 'ticker' column

    print("[2/5] Collecting text...")
    new_text = collect_text(tickers, use_news=use_news, use_reddit=use_reddit)
    corpus = update_corpus(new_text)
    print(f"      {len(new_text)} new item(s); corpus now {len(corpus)} item(s).")

    print("[3/5] Scoring sentiment...")
    scored = score_texts(corpus)
    daily = daily_sentiment(scored)

    print("[4/5] Building feature table...")
    table = build_feature_table(prices, daily)
    print(f"      {len(table)} usable rows.")

    print("[5/5] Training model...")
    report = None
    try:
        report = train_direction_model(table, kind=model_kind)
    except ValueError as e:
        print(f"      Skipped: {e}")
    return table, report
