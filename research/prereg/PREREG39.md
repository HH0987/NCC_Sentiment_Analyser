# PREREG39 — An information diary to explain strategy P&L

Written 2026-12-10, before the data for this test is downloaded. This follows study 38, where a calendar of scheduled events explained nothing.

## Question
How much of each strategy's daily P&L can be explained by what happened that day: the size of surprises on event days, the flow of company events, and market state? How much do same-day moves in other markets add? Is any of it known the day before?

## Layers (added in this order)
- **A. Calendar.** The study 38 tags. Payrolls still use the first-Friday rule. CPI is missing until a FRED key is added.
- **B. Event surprises.** The 2-year yield change on FOMC days and on payroll days. The 10-year and 30-year yield change on auction days. Results-8-K intensity: log count of item 2.02 filings that day, against its trailing 250-day mean.
- **C. Company information flow.** For each 8-K item (1.01, 1.02, 1.03, 2.03, 2.04, 2.05, 2.06, 3.01, 4.01, 4.02, 5.02, 8.01) and for CFO departures: log(1 + count that day) minus its trailing 250-day mean.
- **D. Market state, known at the previous close.** VIX level, a VIX > 25 flag, S&P 500 drawdown from its 1-year high, and 20-day realised volatility.
- **E. Same-day moves in other markets** (labelled as market moves, not diary). Changes in the 2-year and 10-year yields, VIX, the dollar index, oil, and credit (HYG minus LQD return, from 2007). Plus the VIX change × VIX > 25 flag.

Sources:
- Yields from the US Treasury daily par yield curve, with Yahoo ^FVX and ^TNX as a fallback.
- Other markets from Yahoo.
- 8-K counts from research/data/events_8k.csv.gz.

## Strategies and periods
The 9 daily series from study 38. Sample: 2005-01-03 to 2025-06-30, where the 8-K table ends.
- Fit OLS on 2005-2015.
- Measure R² on 2016-2025-06 with the fitted coefficients unchanged (out-of-sample R²). The benchmark is the training-period mean.

## Measures
- Out-of-sample R² for the cumulative layers: A, A+B, A+B+C, A+B+C+D ("the diary"), and the diary plus E.
- In-sample R² for comparison.
- Predictive version: every regressor lagged one day (state is already lagged), out-of-sample R².

## Decision (diary = layers A to D, out-of-sample)
- LARGELY explains: R² ≥ 50%.
- PARTLY: 20-50%.
- NO: below 20%.

The same grades are reported for diary + E, labelled as including same-day market moves. A predictive out-of-sample R² above 1% would be flagged as a lead for a trading test under a new pre-registration.
