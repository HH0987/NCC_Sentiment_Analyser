# Pre-registration 8: two single hypotheses on 2023-2026 (written 4 Dec 2026, before running)

From the fundamentals screens, two macro-switched ideas were positive in both screens in both the raw and sector-adjusted forms, without clearing the promotion bar. Each is tested once on 2023-26, which has been used for one fundamentals strategy only (T17).

- H1 (TM6): free cash flow yield, long the top fifth and short the bottom fifth within sectors, held only while the 10-year yield is above its level 126 trading days earlier.
- H2 (TM4): share of pre-tax profit earned abroad, ranked within sectors; long high-foreign-share when the dollar index is below its level 63 days earlier, reversed when above.

Form: sector-adjusted (PREREG7 definitions), unchanged. Pass, each: net alpha t >= 2.0 and positive in at least 3 of 4 years.
Two tries, so about a 5% chance that one passes by luck. A fail closes the idea.
Run: `python research/battery_fund.py --use-cache --sector-neutral --confirm-only TM6,TM4`
