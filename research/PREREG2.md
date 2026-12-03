# Pre-registration 2: fresh-data tests, 2018 onward (written 3 Dec 2026, before any of this data was fetched)

## Why
The liquid snap-back found in 2005-10 is concentrated in 2007-08 once hedged properly, and the reserved 2011-14 set is too small to judge it.
Data from 2018 onward has several separate stress episodes (2018, 2020, 2022, 2023, 2025). None of it has been seen by this project.
The reserved validate (2011-14) and vault (2015-17) sets stay unopened.

## Data
- Prices: Yahoo daily open/close/volume, adjusted for splits and dividends, for every ticker that was an S&P 500 member at any time since June 2017 (list in `spx_members_2017_on.txt`, from the public fja05680/sp500 dataset). Tickers that no longer download are counted and reported: they are the survivorship hole.
- Funding and volatility: FRED series SOFR, IORB, IOER, VIXCLS (public, no key).
- Test period: 2018-01-01 to the run date. This whole period is used once.

## The trade (identical in every test)
Universe: close >= $2, 60-day median dollar volume >= $20M, 250+ days of history.
Each day, take the worst tenth by 5-day return. Buy at the next open, sell at the close 5 trading days after the signal.
Hedge each stock by its own market exposure (120-day beta to the universe, known the day before).
Result is one number per day: the average hedged return of that day's trades. t-stats use a Newey-West correction for the 5-day overlap.
Cost budget: 15 bps round trip.

## Hypotheses and pass marks
- L1 (frozen rule): on days with VIX >= 25 the trade earns mean >= 40 bps, t >= 2.0, still positive entering one day late, and positive in at least 60% of calendar years that have 20+ such days (at least two such years).
- F1 funding stress. Spread = SOFR minus the Fed's interest-on-reserves rate (IOER to July 2021, IORB after). A day is funding-stressed if the latest published spread (yesterday's) is above the 90th percentile of the previous 250 published values.
  - F1a: on funding-stressed days with VIX < 25 the trade earns mean >= 30 bps, t >= 2.0. (Funding stress as a trigger the VIX misses.)
  - F1b: among VIX >= 25 days, funding-stressed days beat the rest by >= 30 bps, with 20+ such days.
- F2 (information only): quarter-end window, last 3 and first 2 trading days of a quarter.

## Rules
- No threshold is changed after the run. Anything tried afterwards on this data is exploration and is logged as such.
- A fail is recorded as a fail. If L1 fails here, the snap-back idea is closed.
- Known biases stated with the result: partial survivorship (unavailable tickers), Yahoo adjusted prices, no borrow or financing costs (long-only stock leg, index hedge).

## Amendment 1 (3 Dec 2026, before any data was obtained)
The first automated run could not reach FRED from the GitHub runner (four timeouts) and stopped before downloading anything. No prices, rates or results were seen.
Changes, sources only:
- SOFR and the fed funds target range now come from the New York Fed's public API; VIX from Yahoo (^VIX close, the same CBOE figure).
- The interest-on-reserves rate is not in that API. The funding spread is therefore SOFR minus the bottom of the target range. This differs from SOFR minus IOER/IORB by a fixed 5-15 bp offset that the Fed changed a handful of times; the trailing-percentile flag is otherwise unaffected.
All thresholds, pass marks and the trade are unchanged.
