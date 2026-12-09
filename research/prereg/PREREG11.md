# Pre-registration 11: index-addition flow (written 6 Dec 2026, before running)

## Idea
Funds tracking the S&P 500 must buy a stock being added by the close before it joins. That buying is forced, dated and one-directional, so the price should be pushed up into the date and fall back after it.

## Data
- Events: additions from the point-in-time membership file (research/spx_membership.csv.gz). D = first trading day the stock is a member; index funds buy at the close of D-1.
- Screen: additions Jun 2009 to Sep 2017, Kaggle prices (166 of 190 have prices). Run locally.
- Confirm: additions Jan 2018 to the run date, Yahoo adjusted prices. Run on GitHub Actions. Not seen for this idea.
- Only effective dates are known, not announcement dates, so nothing that needs the announcement date is tested as a trade.

## Rule (one specification)
- H1 (primary): at the close of D (one day after the forced buying), short the added stock and buy SPY in equal size. Exit at the close of D+10.
  Costs: 10 bps each way on the stock, 1 bp each way on SPY, borrow 0.5% a year: about 24 bps a trade.
- H1e (information): the same trade entered at the close of D-1, the buying close itself. Known in advance in real life, but the file's dates may be a day out.
- Run-up (information): stock minus SPY from the close of D-6 to the close of D-1.
- Deletions (information only): the mirror trade. Fewer than half of deleted stocks have prices (they were acquired or failed), so the result is biased and cannot pass.
- Placebo: H1 started at D+60.

## Measurement
Trades are averaged within each calendar month of entry, so clustered additions count once. t-statistic on the monthly series.

## Pass marks
- Screen: mean net return positive, t >= 2.0, positive in at least 60% of years, placebo t < 1.0.
- Confirm: positive with t >= 1.5. Opened only if the screen passes.
- The index effect is published and reported to have shrunk; a pass shows it survives, not that it is new.
