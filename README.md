# NCC Sentiment Analyser

Scrape social media and financial news, score the sentiment, and use machine learning to predict whether stock and commodity prices will rise or fall.

Started in 2023 by Jasper Meyer and Harry Holt; revived in 2026.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your own API credentials
```

Credentials are read from `.env` (git-ignored) via `config.py`. Never commit real keys.

## Current components

| File | Purpose | Status |
|---|---|---|
| `reddit_scraper.py` | Finds high-karma authors on finance subreddits | Working |
| `authors_most_influential_posts.py` | Pulls those authors' top posts, filters for ticker mentions | Working |
| `top_level_load.py` | Top-level comment loader | Working |
| `twitter_scraper.py` | Pulls tweets for a user | Stub; X API now paid |
| `nltk_testing.py` | VADER sentiment experiments | Prototype |
| `sentiment_scores.py` | Sentiment scoring | Empty |
| `retrieve_historical_data.py` | Price history, RSI, RandomForest baseline | Prototype |
| `retrieve_option_dat.py` | Put/call ratio, open interest, implied volatility | Working |
