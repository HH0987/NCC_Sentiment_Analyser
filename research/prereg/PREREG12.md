# Pre-registration 12: machine-learning combination of the fundamentals (written 6 Dec 2026, before running)

## Question
Do the fields we already hold predict next month's return jointly, when no single one does? This is the baseline any later model (text, people, settlement) has to beat.

## Data
The lab store (112 fields, S&P 500 point-in-time members, month ends Jan 2010 to Nov 2026).

## Features (mechanical, no selection)
- Scale-free fields as they are: dso, dio, dpo, ccc, filing_delay, mom, mom6, r1m, r1w, vol, beta, hi52.
- Every dollar field divided by total assets, and its change from a year ago (field/assets minus the year-ago value).
- Valuation: ni, eq, fcf, rev, ebitda, div+buyb over market value; log market value; log dollar volume.
- Each feature is ranked within its sector each month and centred; missing = 0 (the middle).

## Target
Return over the following month, starting two trading days after the month end, ranked within sector.

## Models (fixed settings, no tuning)
- Benchmark: ridge regression, alpha 100.
- Test: gradient-boosted trees (scikit-learn HistGradientBoostingRegressor: depth 3, learning rate 0.05, 300 rounds, 100 samples a leaf, L2 1.0, seed 0).
- Refit each December on every month whose target was fully known by then. First fit Dec 2014; predictions from Jan 2015.

## Portfolio
Rank predictions within sector; long the top fifth, short the bottom fifth, monthly, traded with the lab's one-day skip. 10 bps each way, 0.5% a year borrow.

## Periods and pass marks
- Explore 2015-2019: trees must show net alpha with t >= 2.0 and beat the ridge benchmark's alpha.
- Check 2020-2022 (opened only on an explore pass): t >= 1.5.
- Final 2023-2026 (opened once, only on a check pass): positive with t >= 1.5.
- Counted as 2 tries (two models). The idea is published; large companies are where it is reported weakest.
- Which features the trees lean on is reported for the explore period only, for understanding.

## Amendment 1 (6 Dec 2026, before running): like-for-like single rule
Run "profit backed by cash", ocf / pos(ni + da), through the same harness as the models: sector-ranked, top fifth minus bottom fifth, same costs, scored on 2015-2019 only.
Purpose: a fair comparison with the ML baseline (+2.9%, t 1.40). Information only; it opens no locked period and promotes nothing. Counted as 1 try.
Also reported: the same rule without the sector adjustment, as it was first tested.
