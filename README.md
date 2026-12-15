# NCC Sentiment Analyser

A research system for finding, and honestly testing, systematic trading ideas built on public data: prices, company filings, news text and market calendars.

It began in 2023 as a news and Reddit sentiment model (Jasper Meyer and Harry Holt) and was rebuilt in 2026 into a test harness and a research programme. The programme's question: is there a repeatable edge in public data that draws on corporate treasury and settlement knowledge?

## Headline result

About 2,000 strategy and feature tests, organised as 36 pre-registered studies (2005 to 2026, US shares, bonds, currencies and news text):

- **No confirmed tradable edge.** Every candidate that passed a first test failed on data it had not seen, or was too small to survive trading costs.
- **What is consistent across the work:** large-company prices absorb public, computable information (accounts, headlines, tone, dated cash flows) by the close of the day it appears. The forced-flow effects that do exist (month-end rebalancing, auctions, index changes) are real but small, have faded since about 2018, and pay mainly in stressed markets.
- **Where under-reaction did appear:** only in smaller, less-watched companies (drift after payout rises, headline tone), and it did not carry into 2020 to 2023.
- **The method held up:** written rules before each run, placebos, hold-out periods and a three-way decision standard caught every false positive, including two that first looked like passes.

Read [docs/FINDINGS.md](docs/FINDINGS.md) for the summary and [research/README.md](research/README.md) for the index of all 42 studies.

## Repository map

| Path | What it is |
|---|---|
| [`docs/FINDINGS.md`](docs/FINDINGS.md) | What was found, what connects, what is still open |
| [`docs/MARKET_MODEL.md`](docs/MARKET_MODEL.md) | Why prices move: human drives, institutional constraints, regimes, reflexivity |
| [`docs/STRATEGY_LIBRARY.md`](docs/STRATEGY_LIBRARY.md) | 75 strategies broken into components, each tagged with its human driver |
| [`docs/METHOD.md`](docs/METHOD.md) | The testing protocol and decision standard |
| [`docs/DESIGN.md`](docs/DESIGN.md) | Design of the research database (`ncc/db`, `ncc/research`, `ncc/lab.py`) |
| [`research/`](research/README.md) | The research programme: studies, pre-registrations, results, reference data |
| `ncc/` | The Python package: sentiment pipeline, cost model, research database and lab |
| `main.py` | Command line for the sentiment pipeline |
| `tests/` | Offline tests (no network needed) |
| `tools/` | One-off helpers: write a local `.env`, check credentials |
| `legacy/` | The original 2023 prototypes, kept for reference |
| `.github/workflows/` | `tests.yml` runs the tests on every push; `research.yml` runs a study on GitHub's machines when `research/run_request.txt` changes |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q tests            # offline tests, about 10 seconds
```

Sentiment pipeline (no keys needed for news; Reddit needs API credentials in `.env`, see `.env.example` and `tools/setup_env.py`):

```bash
python main.py --tickers AAPL MSFT NVDA --start 2023-01-01
python main.py --tickers AAPL NVDA --start 2023-01-01 --dislocations
```

Re-running a study: each script in `research/studies/` names its pre-registration and usage in its first lines. Most fetch public data themselves; some need the SEC bulk file (`companyfacts.zip`) downloaded by hand. On GitHub, write the study's job name into `research/run_request.txt` and push; the workflow runs it and commits the output to `research/out/`.

## Data

All data is public: Yahoo Finance prices, SEC XBRL company facts, the FNSPID news archive (Hugging Face), New York Fed rates, US Treasury auction results, public S&P 500 membership history and Kaggle price sets. Only small reference files are stored here (`research/data/`); everything else is fetched at run time and is subject to its provider's terms. No client or confidential data is used anywhere in this repository.

Known limits, stated in each study: price histories are mostly survivors only (companies that later delisted are missing), and sector labels are current, not historical.

## Disclaimer

Research code and results only. Nothing here is investment advice or a recommendation to trade.
