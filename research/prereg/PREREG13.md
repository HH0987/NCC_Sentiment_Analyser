# Pre-registration 13: ten-theme model (written 6 Dec 2026, before running)

## Question
Does a small set of reasoned themes beat the 108 mechanical features (benchmark: boosted trees, +2.9% a year, t 1.40 on 2015-2019)?

## Themes (fixed; each is the average of its parts' within-sector ranks, signed so that higher = expected better)
1. Value: ni/mcap, eq/mcap, fcf/mcap, ebitda/ev, rev/mcap
2. Profitability: gp/at, opi/at, ocf/at
3. Cash quality: ocf/pos(ni+da) [the single cash rule], -(ni-ocf)/at, fcf/pos(ni)
4. Low investment: -(at/at_l - 1), -capex/at, -((gw+intan) - (gw_l+intan_l))/at
5. Returning capital: (div+buyb-isseq)/mcap, -(debt-debt_l)/at, -(shares/shares_l - 1)
6. Working capital improving: -(ccc-ccc_l), -(dso-dso_l), -(dio-dio_l), -(nwc/at - nwc_l/at_l)
7. Momentum: mom, mom6, hi52
8. Low risk: -vol, -beta
9. Balance-sheet strength: -netdebt/at, opi/pos(intexp), cash/at
10. Small and less traded: -log(mcap), -log(dollar_volume)
11. Short-term reversal: -r1m, -r1w
12. Reporting quality: -filing_delay, taxpaid/pos(tax)
(Twelve, not ten: reversal and balance-sheet strength did not fit elsewhere.)

## Models
Same target, refit schedule, portfolio and costs as PREREG12.
- Primary: boosted trees on the twelve themes (same settings as PREREG12).
- Also: ridge (alpha 100), and a plain equal-weight average of the twelve themes (no fitting at all).
- Information: each theme alone, to see where the return comes from.

## Pass marks
- Explore 2015-2019: primary must reach t >= 2.0 and beat +2.9% a year.
- Check 2020-2022 opened only on a pass: t >= 1.5. Final 2023-2026 only on a check pass.
- Counted as 15 tries (3 models, 12 single themes). The explore years have already been seen for the related 108-feature model, so an explore pass alone is weak evidence; 2020-2022 is the real judge.
