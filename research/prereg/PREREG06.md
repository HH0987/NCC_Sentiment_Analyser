# Pre-registration 6: 119 fundamental strategies (written 3 Dec 2026, before any filing data was fetched)

## Data
- Fundamentals: SEC XBRL company facts (10-K and 10-Q). A number is used only from the day after the filing that first reported it. Balance-sheet items from the latest filing; flows from the latest full-year figure; a few single-quarter items.
- Prices: Yahoo, adjusted for returns; price-as-traded (splits undone) times reported shares for market value.
- Universe: companies that were actually in the S&P 500 on each date (public fja05680/sp500 membership history) and pass the liquidity filter. Members whose prices or filings no longer download are counted and reported.
- Macro switches: fed funds rate (NY Fed), dollar index, VIX, 10-year yield (Yahoo).

## Strategies (definitions in `battery_fund.py`)
T 40 treasury ideas: cash, net debt, debt due within a year, interest cover, cash conversion cycle and its parts (DSO, inventory days, DPO), cash backing of profit, free cash flow, working capital, deferred revenue, bad-debt allowance, unused credit lines, commercial paper, cost of debt, FX gains and losses, foreign profit share, restricted cash, cash tax, two composite scores.
TM 8 of those switched on by rising rates, dollar direction or market stress.
V 12 value. Q 20 quality. G 13 growth, investment and financing. E 10 earnings news and filing behaviour. C 16 combinations.
Monthly rebalance, top fifth long, bottom fifth short, $1 a side, one-day skip, 10 bps each way, 0.5% a year borrow. No tuning.

## Stages and gates (as PREREG4)
- Screen 1: 2012-2016. Screen 2: 2017-2022.
- Promoted only if net alpha is positive with t >= 1.5 in both screens.
- Confirm: 2023-2026, run automatically and only for promoted strategies. Pass: net alpha t >= 2.0 and positive in at least 3 of 4 years.
- With 119 tries about 8 clear one screen by luck and about 0.5 clear both.

## Known limits
- No sector adjustment (no sector codes in this data), so some signals partly sort by industry.
- Banks and insurers lack most working-capital items and drop out of those strategies.
- Share counts for multi-class companies can be wrong, which affects the value strategies.
- Strategies whose inputs are too sparse return zero and are reported as "no data".
- 2023-26 has not been seen by any earlier test.

## Note (4 Dec 2026)
The SEC returns 403 to GitHub's runners on both of its hosts (three-request probe, declared user agent). No filing data was obtained and no strategy was run.
The run moves, unchanged, to a home machine: `python research/battery_fund.py` with SEC_CONTACT set. No blocked host is retried from GitHub.

## Note 2 (4 Dec 2026)
The SEC also refused the declared requests from a home machine ("undeclared automated tool"), for a reason not identified. Still no filing data seen.
Source change only: the same company-facts data is read from the SEC's published bulk file (companyfacts.zip), downloaded by hand in a browser. The script makes no SEC requests. Strategies, periods and gates unchanged.
