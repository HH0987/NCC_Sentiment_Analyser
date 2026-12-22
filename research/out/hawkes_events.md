# PREREG46 — Corporate distress as a self-exciting cascade

- Adverse events from 2005: 146,817 at 19,208 firms; firms with any 8-K: 29,215; customer-supplier links: 1,750
- Training sample: 77,940 events, 22,708 firms
- Fitted P: training log-likelihood -589,032 over 77,940 events
- Fitted S: training log-likelihood -586,874 over 77,940 events
- Fitted N: training log-likelihood -586,874 over 77,940 events
- Network term for severe events is identically zero in training (fitted peer and link rates into severe types are 0); dropped from (iv)

## Fitted structure (training 2005-2013)

- Self-only model: half-life 34 days; branching ratio (leading eigenvalue of A) 0.28
- Network model, peer rate by child type: agreement ended 0.00000, bankruptcy 0.00000, debt acceleration 0.00000, restructuring 0.00000, impairment 0.00000, delisting notice 0.00000, auditor change 0.00000, restatement 0.00000, CFO left 0.00000
- Network model: half-life 34 days; branching ratio 0.28; expected severe-type children per peer event (shared across the industry) 0.0000, all types 0.0000; per customer event to its supplier 0.000; per supplier event to its customer 0.000

Triggering matrix A (network model): expected events of the column type triggered by one event of the row type.

| Parent \ child | agreement ended | bankruptcy | debt acceleration | restructuring | impairment | delisting notice | auditor change | restatement | CFO left |
|---|---|---|---|---|---|---|---|---|---|
| agreement ended | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bankruptcy | 0.077 | 0.270 | 0.000 | 0.023 | 0.000 | 0.023 | 0.030 | 0.000 | 0.000 |
| debt acceleration | 0.061 | 0.039 | 0.197 | 0.000 | 0.000 | 0.058 | 0.000 | 0.000 | 0.011 |
| restructuring | 0.003 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 | 0.000 | 0.002 |
| impairment | 0.010 | 0.000 | 0.000 | 0.005 | 0.040 | 0.000 | 0.000 | 0.000 | 0.000 |
| delisting notice | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.279 | 0.002 | 0.000 | 0.019 |
| auditor change | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.028 | 0.000 | 0.000 |
| restatement | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.062 | 0.022 | 0.000 | 0.000 |
| CFO left | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.011 |

## Test 1 — log-likelihood per event on 2015-2024 (parameters fixed from training)

- Poisson (background only): -9.2564 nats per event (33,967 events)
- Self-excitation: -8.9925 nats per event (33,967 events)
- Self + network: -8.9925 nats per event (33,967 events)
- Gain S over P: +0.2639 (pass ≥ 0.01: YES); gain N over S: +0.0000 (pass ≥ 0.005: no)

## Test 2 — forecasting a severe event (bankruptcy, debt acceleration, delisting notice) within a year

Train quarter-ends 2006-2012: 347,001 firm-quarters, event rate 7.6%; test 2015-2023: 293,017, rate 10.5%.

| Predictors | Out-of-sample AUC | Brier skill |
|---|---|---|
| (i) event counts | 0.722 | +0.090 |
| (ii) model alone | 0.647 | +0.004 |
| (iii) counts + self-excitation | 0.696 | +0.030 |
| (iv) + network | 0.696 | +0.030 |

Coefficients in (iv), standardised (train | test refit): log_E_Nself +1.960 (t 154.3) | +0.461 (t 58.5)
- Gain from self-excitation over counts: -0.026 AUC (pass ≥ 0.01: no)
- Gain from network: -0.000 AUC (pass ≥ 0.005 and stable sign with |t| ≥ 2 on test: no)

## Test 3 — is cascade risk priced? (long low-risk fifth, short high-risk fifth; current listings only)

- 126 months from 2015: mean -40.4% a year net of costs; NW t -1.59; Sharpe -0.49 (90% range -1.00 to 0.02) → REJECT
- Alpha against French 5 factors + momentum: -36.6% a year (t -1.71); market beta -1.08