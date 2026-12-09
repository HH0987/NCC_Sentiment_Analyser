# Pre-registration 22: balance-sheet scarcity model (written 7 Dec 2026, before running)

## Idea
Every flow test came out right-signed and weak, and strongest in 2008-2011. One explanation covers all of them: a forced flow only moves prices when the dealers who absorb it are short of risk capacity. So the state of the dealers should predict when providing liquidity to a flow pays. Pooling the flow trades through one state variable also gives the sample size no single trade has.

## Scarcity index (fixed, built only from what was known the day before)
Average of three standardised measures (each against its own previous 500 trading days):
- interest-rate volatility (MOVE index);
- share-market volatility (VIX);
- how far a basket of dealer-bank shares (GS, MS, JPM, C, BAC) sits below its one-year high.
"Scarce" = the index is in the top third of its own history up to that day.

## Trades pooled (rules exactly as pre-registered before)
- Auction rebound: long IEF/TLT for five days after a 10-year/30-year auction, minus normal drift, 4 bps costs (PREREG21 definition), one observation per auction week.
- Month-end rebalancing: PREREG10 rule H1, after costs, one observation per month.

## Tests, screen 2005 to 2017
- Mechanism: across all trades, does the return rise with the index? Slope of standardised trade return on the index, trade-type intercepts, errors grouped by month.
- Economics: the pooled trades taken only when scarce, after costs, judged by research/DECISIONS.md (CONTINUE / REJECT / UNDETERMINED on the yearly Sharpe ratio).
- Also shown: the same trades when not scarce, and each trade type alone.

## What happens next
- CONTINUE: confirm once on 2018 onwards.
- UNDETERMINED: open 2018 onwards and judge on the combined sample at t >= 2.5.
- REJECT: stop.
- 2 tries.

## Amendment 1 (7 Dec 2026, after the screen, before opening 2018 onwards)
Screen result: trades when scarce +41.0 bps, t 2.37, Sharpe 0.66 (range 0.20 to 1.12): CONTINUE.
The confirm mark was not spelled out above. It is: the same standard applied to the scarce trades in the fresh period alone (2018 to the run date).
- CONTINUE on fresh data: confirmed; next step is paper trading.
- UNDETERMINED: judged on both periods together, where CONTINUE needs t >= 2.5.
- REJECT: stop.
The fresh period is opened once. The month-end part of it has been seen before without the scarcity condition (+9 bps, t 0.84); the auction part has not been seen.
