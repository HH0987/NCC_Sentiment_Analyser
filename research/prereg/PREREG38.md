# PREREG38 — Does a dated event diary explain strategy P&L?

Written 2026-12-10, before the diary or any strategy returns for this test are downloaded.

## Question
How much of each strategy's daily P&L happens on days in a calendar of known events? Which event types are responsible?

## Diary
Scheduled layer (dates known in advance):

| Tag | Source |
|---|---|
| FOMC decision day (and unscheduled moves, kept separate) | Federal Reserve historical and current calendar pages |
| CPI release | BLS release archive (file names carry the date) |
| Payrolls release | BLS release archive; if unreachable, first Friday of the month, flagged |
| 10- and 30-year Treasury auctions | fiscaldata.treasury.gov |
| Month end: last 2 and first trading day | rule |
| Quarter end: the month-end days in Mar, Jun, Sep, Dec | rule |
| Option expiry: third Friday | rule |
| Index rebalance: third Friday of Mar, Jun, Sep, Dec; Russell reconstitution on the last Friday of June | rule |
| Peak earnings days: top 20% of trading days in each year by number of results 8-Ks (item 2.02) | our 8-K table |
| Day before a market holiday | rule |

Shock layer, reported separately because it is partly read from the market itself: an unscheduled FOMC action, or a VIX close more than 20% above the day before.

## Strategies
Daily Ken French factors (Mkt-RF, SMB, HML, RMW, CMA, Mom, ST_Rev, LT_Rev) and our trend series, net of costs. Period: 2005 to the latest data, so that the earnings tag exists throughout.
- Describe on 2005-2015.
- Check on 2016 to latest.

## Measures (per strategy, per half)
- Day share: share of trading days tagged.
- Variance share: tagged days' share of the sum of squared daily returns.
- Concentration: variance share ÷ day share.
- Worst-day share: share of the worst 5% of days that are tagged.
- P&L share: tagged days' share of total P&L, with the mean on tagged and untagged days and the Welch t of the gap.
- For each tag: day share, variance ratio against untagged days, mean in bps and t.

## Decision (on the 2016-latest check half, scheduled layer only)
The diary LARGELY EXPLAINS a strategy's P&L movements if all three hold:
- variance share ≥ 50%;
- concentration ≥ 1.25;
- worst-day share ≥ 50%.

PARTLY if two of the three hold. Otherwise NO. The same is reported with the shock layer added, labelled as such.

A tag is a "driver" of a strategy if its variance ratio is ≥ 1.5 in both halves, or its mean has the same sign with t ≥ 2 in both halves.

## Notes
- Tags overlap, so a day can carry several tags. Per-tag figures overlap; union figures do not.
- This explains when P&L moves. It is not a trading test, and no locked period is opened.
