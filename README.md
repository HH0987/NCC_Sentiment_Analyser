# NCC Sentiment Analyser

Scrape financial text (news + Reddit), score its sentiment, and use machine
learning to predict whether a stock's price will rise or fall the next day.

Started in 2023 by Jasper Meyer and Harry Holt; rebuilt in 2026.

## What it does

```
prices (yfinance) ─┐
                   ├─> feature table ─> next-day direction model ─> report
news + Reddit ─> sentiment ─┘
```

1. **Prices** — daily OHLCV per ticker, turned into lagged, leak-free features
   (returns, RSI, momentum vs moving averages, realised volatility).
2. **Text** — headlines from free news RSS feeds (no API key) and, optionally,
   Reddit posts mentioning each ticker (needs Reddit API credentials).
3. **Sentiment** — VADER scores every item; scores are aggregated to one row
   per ticker per day (mean, positive/negative share, volume).
4. **Model** — a binary classifier predicts whether the next day closes up,
   evaluated on a **chronological** split with walk-forward cross-validation
   and compared against a majority-class baseline.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows;  source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
copy .env.example .env         # cp on macOS/Linux; fill in Reddit creds if using --reddit
```

## Run

```bash
# News sentiment + prices (no keys needed):
python main.py --tickers AAPL MSFT NVDA --start 2023-01-01

# Add Reddit (needs API creds in .env):
python main.py --tickers TSLA --start 2024-01-01 --reddit

# Linear model instead of random forest:
python main.py --tickers AAPL --start 2023-01-01 --model logistic

# Run the dislocation detector too:
python main.py --tickers AAPL NVDA --start 2023-01-01 --dislocations
```

## Dislocation detection

`ncc/dislocation.py` finds days where the price move is large and poorly
explained by sentiment and recent behaviour — candidate over-reactions.

- **Unsupervised (noise/anomaly):** features are robust-scaled; **DBSCAN** flags
  days it can't fit into any cluster (noise points), and a residual score flags
  days whose return sits far from what a sentiment + momentum fit predicts.
- **Supervised (reversion):** for flagged days, a **decision-tree / gradient-boosted**
  classifier estimates whether the move mean-reverts over the next few days,
  evaluated chronologically against the base reversion rate.

Validated offline by injecting known shocks into synthetic series and checking
recall (`tests/test_dislocation.py`).

### What "good" looks like (and what it doesn't)

Daily direction/reversion from public sentiment is near the limit of what's
predictable. A few points above the base rate, holding up out-of-sample, is a
real result. Any model here reporting ~98% accuracy is leaking the future into
its features — treat that as a bug to find, not a win.

Run the offline tests with `python tests/test_pipeline.py`.

## A realistic expectation

Predicting daily direction from public sentiment is genuinely hard. A holdout
accuracy in the low-to-mid 50s% is a normal result — always read it against the
baseline the model prints, not in isolation. News RSS only serves *recent*
headlines, so sentiment history builds up as you run the collector over time
(e.g. a daily scheduled job); prices back-fill fully from day one.

## Layout

| Path | Purpose |
|---|---|
| `ncc/prices.py`, `ncc/indicators.py` | Price download + technical features + target |
| `ncc/news_source.py` | Free RSS news collector (replaces the old Twitter scraper) |
| `ncc/reddit_source.py` | Reddit posts per ticker (API key) |
| `ncc/sentiment.py` | VADER scoring + daily aggregation |
| `ncc/features.py` | Join prices + sentiment into the model table |
| `ncc/model.py` | Direction classifier, time-aware evaluation |
| `ncc/pipeline.py`, `main.py` | Orchestration + CLI |
| `reddit_scraper.py`, `retrieve_option_dat.py` | Original prototypes (karma ranking, options data) kept for reference |
| `legacy/` | Superseded 2023 experiments |

## Security

Credentials load from `.env` (git-ignored) via `ncc/config.py`. Never commit real
keys. `python test_credentials.py` checks whether the keys in your `.env`
authenticate.

## Trade cost model

`ncc/costs.py` prices a trade's gross gap net of everything that eats it:
spread (Abdi–Ranaldo estimate from daily H/L/C), square-root market impact,
short borrow fees, SOFR-based financing, and Micro Russell 2000 (M2K) hedge
costs + margin. It flags trades above 10% of ADV as unexecutable and gives the
break-even gap (`breakeven_gap_bps`). Refresh margin, SOFR (100 − futures price)
and per-name borrow rates from live sources before trusting outputs.
