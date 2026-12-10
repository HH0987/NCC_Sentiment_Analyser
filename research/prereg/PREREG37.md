# PREREG37 — Do published strategies stop working after publication?

Written 2026-12-10, before any data for this test is downloaded or looked at.

## Question
For well-known strategies, how much lower are returns after the first academic publication than before it? Is the fall larger than the drift already under way before publication? Which published strategies still pass our decision standard on post-publication data alone?

## Why
Every strategy in docs/STRATEGY_LIBRARY.md has a "crowding clock" (year first published). This test decides whether that clock deserves weight when we choose and tune strategies. Reference point: McLean & Pontiff (2016) found returns 58% lower after publication.

## Strategies and split years
Monthly long-short returns from the Ken French data library:

| Strategy | Series | Direction | Split year |
|---|---|---|---|
| Size | SMB | as given | 1981 |
| Value | HML | as given | 1985 |
| Earnings yield | E/P sorts | top 20% minus bottom 20% | 1977 |
| Cash-flow yield | CF/P sorts | top minus bottom | 1994 |
| Momentum | Mom | as given | 1993 |
| Short-term reversal | ST_Rev | as given | 1990 |
| Long-term reversal | LT_Rev | as given | 1985 |
| Profitability | RMW | as given | 2013 |
| Investment | CMA | as given | 2004 |
| Accruals | AC sorts | bottom minus top | 1996 |
| Net issuance | NI sorts | bottom minus top | 2008 |
| Low volatility | VAR sorts | bottom minus top | 2006 |
| Low residual volatility | RESVAR sorts | bottom minus top | 2006 |
| Low beta | BETA sorts | bottom minus top | 1972 |

Calendar effects, from S&P 500 daily index returns (Yahoo, 1950 on). Each is a series of the gap between effect days and other days:

| Strategy | Series | Split year |
|---|---|---|
| Turn of month | per month: mean return on last day plus first 3 days, minus mean on other days | 1987 |
| Weekend | per month: mean on other days minus mean on Mondays | 1980 |
| Pre-holiday | per month with one: mean on the day before a weekday market closure, minus mean on other days | 1990 |
| Halloween | per year: mean monthly return Nov-Apr minus May-Oct | 2002 |
| January (small) | per year: SMB in January minus mean SMB Feb-Dec | 1976 |

Our own saved series: the auction rebound trades (research/out/scarcity_all_trades.csv, kind "auction rebound", split 2011) and trend net daily returns (trend_screen.csv and trend_confirm.csv, split 2012).

Publication years are standard citations taken from memory and are not re-checked online. The split is at 1 January of the year given. The data starts wherever each file starts.

## Measures
For each strategy:
- mean return before and after the split;
- decline = 1 − post mean / pre mean (only defined when the pre mean is above 0);
- Welch t of the difference;
- post-publication t and Sharpe range under DECISIONS.md. These are gross returns, before costs.

Pooled: mean and median decline across strategies whose pre-publication t ≥ 2.

Placebo: the same calculation using only pre-publication data, split at the publication year minus 10. It needs at least 60 months (or 5 years for the annual series) each side, otherwise the strategy is left out. This measures how much returns were already falling before publication.

Robustness: pooled decline with every split moved 3 years earlier and 3 years later.

## Decision
- Publication effect = pooled mean decline at publication minus pooled mean decline at the placebo split.
- "Crowding clock matters" if the publication effect is ≥ 20 percentage points and the pooled decline at publication stays ≥ 30% under both ±3-year shifts.
- Otherwise the clock is recorded as background only.
- Per strategy, post-publication CONTINUE, UNDETERMINED or REJECT under DECISIONS.md. Gross returns, so CONTINUE here does not mean tradable.

## What this is not
This is not a trading strategy test, and no locked period is opened. It describes known published series.
