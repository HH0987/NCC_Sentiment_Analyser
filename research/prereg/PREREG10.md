# Pre-registration 10: month-end rebalancing flow (written 6 Dec 2026, before running)

## Idea
Funds that hold a fixed stock/bond mix must sell whichever did better and buy the other to get back to target, and many do it at month end.
So the month's stock-minus-bond gap predicts the direction of forced trading in the last days of the month, and its size should scale the effect.

## Data
- Screen: Kaggle ETF files, Feb 2005 to Nov 2017: SPY (stocks), AGG (bonds), UUP (dollar, from 2007). Run locally.
- Confirm: Yahoo adjusted prices for the same three, Jan 2018 to the run date. Run on GitHub Actions. Not seen for this idea.
- Note: the Kaggle bond series may include ex-dividend drops on the first trading day of a month. That cannot affect the last three days of a month, so H1 and H3 are unaffected; H2 is information only on that data.

## Rule (one specification, no tuning)
- gap = SPY return minus AGG return from the previous month-end close to the close four trading days before month end.
- H1 (primary): at that close, take position w = -gap / 5%, capped at +/-1, in SPY minus AGG. Hold for the last three trading days. Exit at the month-end close.
  A positive gap (stocks ahead) means short stocks, long bonds. Cost: 2 bps per leg each way, so 8 bps round trip at full size.
- H1b (information): the same w in SPY alone.
- H2 (information on the screen, tested on the confirm data): the opposite position over the first three trading days of the next month (the snap-back).
- H3: dollar leg. w = -(SPY month-to-date return) / 5%, capped, in UUP over the last three days (foreign holders of US stocks sell dollars to re-hedge after gains). Cost 4 bps round trip.
- Placebo: H1 applied mid-month (gap to the close of trading day 8, held over days 9 to 11). It should show nothing.
- Scaling check: the directional return by size of |gap| (thirds). The flow story predicts bigger gaps give bigger effects.

## Pass marks
- Screen, H1: mean return per month positive with t >= 2.0, positive in at least 60% of calendar years, and placebo t < 1.0.
- Confirm, H1: positive with t >= 1.5.
- H3 uses the same marks.
- A fail on the screen ends the test for that hypothesis; the confirm period is then not opened for it.
- This idea is published (month-end rebalancing effects are documented), so a pass shows it survives, not that it is new.
