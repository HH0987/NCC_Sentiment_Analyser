# Pre-registration 31: 150 decision-tree strategies of rising complexity (written 8 Dec 2026, before running)

## Form
Every strategy is a tree: if an event happens, then an outcome follows with a measured probability; we take a position; at each later step we unwind or switch depending on what happens. Probabilities at every node are measured in a search period and checked in a hold-out.

## The 150
Five ideas x six instruments x five levels of complexity.

Ideas (event at the close; position opened at the next open):
- A. Rebound: the day's fall is more than 1.5 times normal daily movement -> buy.
- B. Fade: the day's rise is more than 1.5 times normal -> sell short.
- C. Breakout: close at a 50-day high -> buy.
- D. Breakdown: close at a 50-day low -> sell short.
- E. Streak: four falling closes in a row -> buy.

Instruments: SPY, QQQ, IWM, EFA, EEM (shares), TLT (long bonds).

Levels:
1. The event alone. Hold five trading days.
2. Plus trend: buys only above the 200-day average, shorts only below it.
3. Plus volatility: the reversal ideas (A, B, E) only when the VIX is above its one-year median; the continuation ideas (C, D) only when it is below.
4. Plus a second market: for share ETFs, buys only if credit (HYG against IEF) has not weakened over five days and shorts only if it has; for TLT, buys only if SPY fell over five days and shorts only if it rose.
5. Plus management: unwind at a gain of one normal five-day move; if instead it loses that much, unwind and switch to the opposite position for five days; otherwise unwind after ten days.

One position at a time per strategy. Costs 2 bps each way, 0.5% a year on shorts.

## Measurement
- Search: start of data to end 2016. Hold-out: 2017 to the run date. All 150 are run in both; nothing is selected on the hold-out.
- Each trade is compared with the instrument's ordinary return over the same number of days in the same direction, so a buy in a rising market gets no credit for the market rising.
- Per strategy: trades, share that won, average gain beyond the ordinary return, monthly t and yearly Sharpe ratio; for level 5, the probability of each branch.
- Verdict per strategy on all data by research/DECISIONS.md, plus a luck check across the 150 (10% false-discovery rate).
- Population questions: does search performance predict hold-out performance? Does adding conditions help, level by level?
- These instruments' recent years have been seen before for other ideas (trend, month-end), not for these. Counted as 150 tries.
