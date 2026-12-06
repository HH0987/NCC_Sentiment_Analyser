## Confirm (Yahoo, adjusted): 2017-12 to 2026-11

Return per month on the capital at risk, after costs. Position size averages 58% of full.

| Test | Months | Mean bps | t | Months won | A year | Years positive | Worst month | Verdict |
|---|---|---|---|---|---|---|---|---|
| H1 stocks minus bonds, last 3 days | 108 | +9.2 | 0.84 | 55% | +1.10% | 7/10 | -4.5% | FAIL |
| Placebo: same rule mid-month | 108 | -18.1 | -1.26 | 39% | -2.17% | 3/10 | -11.8% | should be ~0 |
| H1b stocks only | 108 | -1.0 | -0.09 | 49% | -0.12% | 4/10 | -3.9% | info |
| H2 snap-back, first 3 days of next month | 108 | -9.3 | -0.70 | 49% | -1.12% | 6/10 | -6.2% | FAIL |
| H3 dollar, last 3 days | 108 | -3.1 | -0.68 | 46% | -0.37% | 4/10 | -1.8% | FAIL |
| Placebo: dollar rule mid-month | 108 | -1.8 | -0.44 | 48% | -0.21% | 4/10 | -1.8% | should be ~0 |

Scaling check (return in the predicted direction, before costs, bps per month): small gap +40.7 (t 1.87); medium gap -8.4 (t -0.29); large gap +30.4 (t 0.99)
H1 by year (% of capital): 2017:+0.1  2018:+4.8  2019:-2.4  2020:-6.8  2021:+4.4  2022:+4.6  2023:+0.8  2024:+3.4  2025:-0.1  2026:+1.2

confirm verdicts: {'H1': False, 'H3': False}  (opened for: ['H1', 'H3'])
