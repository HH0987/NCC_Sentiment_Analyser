# Pre-registration 15: rand flows from government coupons and dual-listed dividends (written 7 Dec 2026, before running)

## Idea
A known amount of rand changes hands on a known date. Foreign holders of South African government bonds receive coupons in rand and some sell them, which should weaken the rand into the payment date. A dual-listed company paying its South African holders in rand must buy rand when it fixes the rate, which should strengthen it. Same mechanism, opposite signs.

## Arm 1 (primary): government coupon dates
Coupon days of the main fixed-rate bonds, from National Treasury schedules and bond terms:
- 15 Jan and 15 Jul (R206, R207): Jul 2005 to Jan 2020
- 31 Jan and 31 Jul (R2030, R2037, R2040, R2044): from Jan 2013
- 28 Feb and 31 Aug (R153, R213, R214, R2023, R2035, R2048): whole sample
- 15 Mar and 15 Sep (R157, R203): to Sep 2017
- 31 Mar and 30 Sep (R208, R209, R2032, R2053): from Sep 2006
- 21 Jun and 21 Dec (R186, R201, R204): whole sample
D = the coupon day, moved to the next weekday if it falls on a weekend. Amounts are not used: every date counts once.

Rule: buy dollars against rand at the close three trading days before D, sell at the close of D. (A holder who wants dollars on D sells rand spot two days earlier; one who converts on receipt sells on D.)
Cost: 15 bps a trade (spread plus the interest given up by being short rand for three days).

Control: the same trade on the 15th, the 21st and the month end of every month where no coupon was live. This removes ordinary month-end and mid-month effects and the rand's general drift.

Data: Yahoo USD/ZAR daily closes (ZAR=X). Daily moves above 12% are treated as data errors and set to zero.
- Screen: 2004 to 2017. Confirm: 2018 to the run date, opened only on a screen pass.

Pass marks:
- Screen: net mean positive with t >= 2.0; positive in at least 60% of years; coupon dates beat control dates with t >= 1.5.
- Confirm: net mean positive with t >= 1.5 and above the control. (About 80 events, so only an effect of roughly 30 bps or more can pass.)

Information only: the three days after D; bond redemption dates.

## Arm 2 (information only): BAT dividend fixing
BAT publishes the date of each South African finalisation announcement in advance and strikes the pound-rand rate two business days before it. 27 fixing dates collected, Dec 2017 to Jun 2026.
Rule: buy rand against sterling at the close two trading days before the fixing day, sell at the close of the fixing day. Yahoo GBP/ZAR (GBPZAR=X). Reported for both periods together.
27 events cannot pass or fail anything; this arm only shows whether the sign agrees.

Tries: 4 (primary, after-window, redemptions, BAT).
