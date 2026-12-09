# Pre-registration 7: sector-adjusted fundamentals (written 4 Dec 2026, before any PREREG6 result was seen)

## Why
PREREG6 ranks companies against the whole index, so a signal such as cash / assets partly just separates technology from utilities.
This repeats the same 119 strategies with every signal ranked inside its own sector. Written while the first PREREG6 run was still computing; no fundamental result had been seen.

## What changes
- Each month, every signal (and every ingredient of a composite) is turned into a rank within the company's GICS sector. Long the top fifth of those ranks, short the bottom fifth.
- Sectors: public datasets/s-and-p-500-companies list (current members, about 500 tickers). Companies not on that list are ranked together as one "Other" group, so no company is dropped.
- A sector needs 5+ companies with data that month, otherwise it is skipped for that signal.
Everything else is PREREG6: data, universe, costs, one-day skip, screens (2012-16, 2017-22), promotion at t >= 1.5 in both, automatic confirm on 2023-26 with t >= 2.0 and 3 of 4 years positive.

## Counting
This is a second set of 119 tries on the same periods. Across both sets about 16 clear one screen by luck and about 1 clears both. A strategy that passes confirm in both the raw and the sector-adjusted form is the strongest outcome; one that passes in only one form is reported as such.

## Known limit
Sector labels are today's, applied to the past, and former index members share one mixed group. This is a weaker adjustment for the early years.
Run: `python research/battery_fund.py --use-cache --sector-neutral`
