# Pre-registration 16: month-end coupon dates against other month ends (written before running)

## Source of the idea
A split looked at after the PREREG15 screen (2004-2017): into month-end coupon dates the rand weakened 36 bps; into month ends with no coupon it strengthened 39 bps. One of three splits, so it may be chance. This test checks it once on data not yet seen.

## Test
- Data: Yahoo USD/ZAR daily closes, 1 Jan 2018 to the run date. Nothing else from this period is computed or printed.
- Coupon month ends: January, February, March, July, August, September. Control month ends: April, May, June, October, November, December.
- Measure: USD/ZAR return from the close three trading days before the month-end day to its close (same window as PREREG15).

## Pass marks
- Primary: coupon month ends minus control month ends is positive with t >= 1.5 (Welch).
- Tradable version (reported): long dollars into coupon month ends and short dollars into control month ends, 15 bps a trade; pass needs a positive net mean with t >= 1.5.
- A fail closes the rand coupon idea. A pass is one confirmation of a post-hoc split, worth a paper-trading period, not capital.
- 1 try.
