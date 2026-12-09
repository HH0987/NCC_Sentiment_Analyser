# Pre-registration 17: is the month-end coupon gap specific to the rand? (written before running)

## Question
PREREG16 found the rand weakens into month-end coupon dates and not into other month ends. A general seasonal in emerging-market currencies or the dollar would look the same. Other currencies have no South African coupons, so they separate the two.

## Test
- Same dates, same window (close D-3 to close D), same coupon/other labels as PREREG15-16, month-end dates only.
- Basket, fixed in advance: Mexican peso, Brazilian real, Turkish lira, Polish zloty, Hungarian forint, Indian rupee, each against the dollar (Yahoo). Equal-weight average of those available on each date.
- Rand-specific move = rand return minus the basket return over the same window.
- Periods reported: 2004-2017, 2018 on, and both together.

## Reading the result (both periods together)
- Coupon story survives: the rand-specific gap (coupon minus other month ends) is positive with t >= 1.5, and the basket's own gap has t < 1.5.
- Coupon story fails: the basket's own gap has t >= 1.5, or the rand-specific gap has t < 1.0.
- Anything else: inconclusive.
- Known weakness: Brazil pays its own bond coupons at the start of January and July, so the real is an imperfect placebo. Results are also shown without it.
- 1 try.
