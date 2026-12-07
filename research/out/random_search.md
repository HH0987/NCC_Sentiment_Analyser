## Random feature search: 400 random two-feature strategies

Search 2012-2019; hold-out 2020 to 2026-12-03 (6.9 years).

| Measure | Value |
|---|---|
| All 400: average search t / hold-out t | -0.82 / -0.48 |
| Does search t predict hold-out t? (rank correlation) | +0.10 |
| Best 20 in the search: average search t / Sharpe | +1.92 / +0.54 |
| The same 20 in the hold-out: average t / Sharpe / return beyond market | -0.28 / -0.08 / -0.7% |
| The same 20: positive in the hold-out | 8 of 20 |
| CONTINUE in the search | 11 |
| Of those, CONTINUE again in the hold-out | 0 (hold-out CONTINUE rate among all 400: 1%) |

### The best 20 found by searching

| Rule | Search t | Search return | Hold-out t | Hold-out return |
|---|---|---|---|---|
| +sga/at -opi/at | 3.78 | +5.1% | -1.83 | -3.5% |
| -d_opi +d_lt | 2.87 | +3.9% | -0.88 | -2.0% |
| -log_mcap -d_eq | 2.35 | +3.6% | 0.69 | +2.2% |
| +d_lt +d_revolver | 2.35 | +3.0% | -0.01 | -0.0% |
| +cl/at -opi/at | 2.10 | +2.9% | 0.77 | +1.8% |
| +d_lt +revolver/at | 2.10 | +2.6% | 0.25 | +0.5% |
| -log_mcap -d_ni | 2.04 | +3.4% | -1.00 | -3.3% |
| -pretax_f/at +cl/at | 2.03 | +3.2% | 1.58 | +3.6% |
| +ap/at +netdebt/at | 1.97 | +2.7% | 0.24 | +0.6% |
| -d_tax -ebitda/at | 1.80 | +2.6% | 0.02 | +0.1% |
| -isseq/at -log_dvol | 1.70 | +2.5% | -0.19 | -0.6% |
| +cogs/at -log_dvol | 1.59 | +2.5% | -0.19 | -0.6% |
| +intexp/at +d_intexp | 1.55 | +2.0% | -0.27 | -0.6% |
| +cl/at -eq/mcap | 1.55 | +3.5% | 0.33 | +1.1% |
| -eq/at +d_opi_q | 1.49 | +2.2% | 0.18 | +0.4% |
| +taxpaid/at -d_ni | 1.45 | +2.3% | -0.85 | -2.1% |
| +gw/at +d_intexp | 1.45 | +2.1% | -1.76 | -3.9% |
| -d_fcf +d_defrev | 1.45 | +2.1% | -0.93 | -1.9% |
| -revolver/at -d_ocf | 1.38 | +1.9% | -1.07 | -2.4% |
| +sga/at -vol | 1.37 | +3.7% | -0.68 | -3.5% |

reading: a good back-test from random search is luck on this data (correlation +0.10; best-20 hold-out Sharpe -0.08)
