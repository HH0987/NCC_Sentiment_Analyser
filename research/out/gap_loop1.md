# PREREG48 — Gap loop iteration 1

- 8-K signals: 246 months; filers with SIC mapped to an ETF: 14,184
- Account signals: 192 months
- Language signals: 246 months

Tests: 101 (16 cross-sectional across 16 industry ETFs, 85 time-series). Screen 2007-2015; hold-out 2016-mid 2025.

## Survivors (10% FDR and |t| ≥ 2.5): 1

| Kind | Signal | Target | Screen t | Hold-out t (same sign) | Trading Sharpe screen → hold-out (90% range) | Verdict |
|---|---|---|---|---|---|---|
| cross-section | payables days (excess) | industry ETFs (relative) | -3.81 | 0.07 | 1.69 → 0.01 (-0.52 to 0.55) | UNDETERMINED |

## Strongest 15 on the screen (for the loop, survivors or not)

| Kind | Signal | Target | Screen t | Hold-out t (same sign) | Hold-out trading Sharpe |
|---|---|---|---|---|---|
| cross-section | payables days (excess) | industry ETFs (relative) | -3.81 | 0.07 | 0.01 |
| cross-section | revenue growth (excess) | industry ETFs (relative) | +2.72 | 0.37 | -0.06 |
| time series | new CFO share | SPY excess | +2.22 | -1.03 | 0.69 |
| time series | new CFO share | IWM excess | +2.12 | -0.31 | 0.36 |
| time series | severe | SPY excess | -1.96 | -0.32 | -0.38 |
| time series | restatement/auditor | TLT excess | -1.95 | -1.27 | -0.20 |
| time series | new debt | IWM - SPY | +1.92 | 0.41 | 0.05 |
| time series | restatement/auditor | SPY excess | +1.71 | 0.98 | -0.18 |
| time series | CFO left | SPY excess | -1.70 | 0.36 | 0.20 |
| time series | restatement/auditor | HYG - IEF | +1.66 | -0.49 | -0.18 |
| time series | CFO left | HYG - IEF | -1.62 | 1.19 | -0.05 |
| time series | CFO left | IWM excess | -1.59 | 0.51 | 0.27 |
| time series | all 8-Ks | SPY excess | -1.58 | -1.37 | -0.55 |
| time series | severe | IWM excess | -1.57 | -0.09 | -0.11 |
| time series | receivables days (excess) | TLT excess | -1.57 | -1.03 | 0.04 |

## Hold-out only, all tests: how many keep the screen sign with hold-out t ≥ 2

- 4 of 101 (≈ 2.3 expected by chance)