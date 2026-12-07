# Pre-registration 23: one-week reversal at realistic costs (written 7 Dec 2026, before running)

## Why
The re-score (research/RESCORE.md) showed the reversal family earned 10-15% a year before costs in both 2005-10 and 2018-22 and was rejected only by the 10 bps-a-trade cost assumption. Break-even is about 6.5 bps. That assumption was set conservatively and never checked.

## Strategy (unchanged from battery strategy B03)
Each day rank shares by their past five days' return beyond the market. Long the worst fifth, short the best fifth, each position held five days, with the usual one-day delay between signal and trade. Universe as before: price above $5, median daily trading above $20M, a year of history.

## Costs
Daily bars cannot measure spreads of a few basis points, so costs are a stated grid: 1, 2, 3, 5 and 10 bps each way, plus 0.5% a year to borrow shorts.
Primary: 3 bps each way (my estimate for trading the most liquid shares at the closing auction, commission included). This is an assumption until checked by paper trading.

## Data
- 2005-2010 and 2018-2022: seen before at 10 bps; recomputed at the cost grid.
- 2011-2017 (Kaggle, run locally) and 2023 to the run date (Yahoo, GitHub Actions): not seen for this strategy. These are the fresh test.
- Known bias: the 2005-2017 data holds only shares still listed in late 2017, and the Yahoo data lacks delisted shares. A strategy that buys losers is flattered by that. Reported alongside: the same strategy restricted to S&P 500 members at the time, where the bias is smaller.

## Decision (research/DECISIONS.md, on return beyond the market after 3 bps costs)
- Fresh periods together (2011-17 and 2023 on): CONTINUE, UNDETERMINED or REJECT.
- All four periods together shown for information.
- CONTINUE leads to paper trading to measure real costs, not to capital.
- Practical note recorded now: this strategy holds about 200 shares and trades dozens a day. It does not meet the aim of one to five trades a day; a concentrated version would be a separate test.
- 2 tries (all shares; index members only).
