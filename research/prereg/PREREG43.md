# PREREG43 — Human-drive strategies, alone and on top of an ISA (bar: Sharpe 1.3)

Written 2026-12-15, before any data for these tests has been downloaded. The figures from the discussion behind docs/MARKET_MODEL.md were never reproduced here; they play no part.

## Benchmark
- The ISA proxy is the S&P 500 total-return index (^SP500TR, from 1988). Harry's ISA holdings are unknown, so this is a stand-in.
- Its Sharpe is reported for the full period, for 2013 onward, and for 2023 onward. The 2023-onward figure shows what a Sharpe of 1.3 means in context.
- All Sharpes are annualised, on daily returns in excess of 3-month T-bills (^IRX).

## Strategies (rules fixed now; any fitting uses only past data)
| ID | Rule | Costs |
|---|---|---|
| H01 CAPE | Monthly. Equity weight = 1 − 0.75 × the percentile of last month's CAPE within all CAPE history up to then (multpl.com monthly table, from 1881). The rest is in T-bills. | 2 bps × weight change |
| H02 Panic | If the VIX month-end close is ≥ 30, equity weight is 1.5 for the next 12 months, otherwise 1.0. Leverage costs T-bill + 0.5%. | 2 bps × weight change |
| H03 Regime | Two-state Gaussian hidden Markov model on weekly S&P log returns, refitted each year-end on all earlier weeks (5 starts, best likelihood). Forward-filtered (no look-ahead). Hold equities when P(low-volatility state) ≥ 0.5, else T-bills, from the second trading day after the week ends. Conventional comparison: 10-month moving-average rule. | 2 bps per switch |
| H09 Luxury vs wealth | Equal-weight USD luxury basket (LVMUY, HESAY, CFRUY, PPRUY, TPR, RL, CPRI). Held when the S&P 12-month return > 0 and US house prices (Case-Shiller national, FRED, lagged 2 months) are up on 12 months; else T-bills. Compared with holding the basket all the time. | 5 bps per switch |
| H10 Gold trend | Monthly. Hold gold (GC=F) when its 12-1 month return > 0, else T-bills. | 3 bps per switch |
| H11 Gifting season | Long XRT, short SPY, from the first trading day after 31 Oct to 24 Dec each year; flat otherwise. | 4 bps round trip per year |
| H12 Flows vs fundamentals | Stocks: the study 40 price set (about 780 US companies, current listings). Idiosyncratic return = excess return minus betas on the market and the French 12-industry return (betas from the prior 250 days, refreshed monthly). A shock is an idiosyncratic return ≥ 3 × its trailing 60-day standard deviation. A shock is "earnings" if an 8-K item 2.02 was filed on the day or the day before. Positions open at the next close and are held 20 trading days, hedged. **Drift book:** follow earnings shocks. **Flow book:** fade non-earnings shocks. | 20 bps each way, 0.5%/yr borrow on shorts |
| H08 Contagion fade | Events: an 8-K item 1.03, 2.06 or 4.02 on a day the filer's idiosyncratic return is ≤ −5%. Buy same-SIC-3 peers in the universe whose idiosyncratic return that day is ≤ −1.5%. Open next close, hold 20 days, hedged. | 20 bps each way |

## Periods
- Index strategies: screen to 2012-12-31, hold-out 2013 to latest.
- Stock-level books (H12, H08): screen 2009-2017, hold-out 2018 to 2025-06, where the 8-K table ends.

## "On top of the ISA"
- **Full portfolios** (H01, H03, H09, H10, the moving-average rule): blend (1 − w) × ISA + w × strategy, with w from 0 to 1 in steps of 0.1. w is chosen on the screen to maximise Sharpe, then applied unchanged to the hold-out.
- **Self-financing books** (H02 as an overlay over the ISA, H11, H12, H08): ISA + k × book, with k from 0 to 2 in steps of 0.25, chosen the same way.

## Decision
- **Beats the ISA bar:** hold-out standalone Sharpe with its 90% lower bound above 1.3.
- **Improves the ISA:** hold-out blended Sharpe at least 0.10 above the ISA proxy's hold-out Sharpe, with w or k > 0 chosen on the screen.
- Each standalone series also gets the DECISIONS.md verdict on the hold-out.

## Amendment 1 (2026-12-15, after the first run, data access only)
- multpl.com refused the connection and FRED timed out, so H01 and H09 did not run.
- CAPE now falls back to the Shiller data mirror on GitHub (datasets/s-and-p-500, column PE10).
- FRED is retried four times with a longer timeout.
- No rule changes. The other strategies are rerun unchanged; their first-run results are kept in the commit history.
