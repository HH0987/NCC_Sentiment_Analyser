# PREREG45 — 10,000 generated strategies

- Portfolio source: 15,940 days, 82 series. ETF source: 8,531 days, 41 ETFs.
- Grid sizes: F1 time-series momentum 17,712, F2 moving-average cross 4,674, F3 mean reversion 7,872, F4 breakout 1,968, F5 cross-sectional 1,800, F6 calendar 4,428, F7 lead-lag 74,538, F8 pairs 49,692, F9 volatility-managed 738, F10 regime filter 2,460, F11 overnight / intraday 246, F12 volume shock 492
- Strategies drawn: 10,000
- 1,000 evaluated
- 2,000 evaluated
- 4,000 evaluated
- 5,000 evaluated
- 6,000 evaluated
- 7,000 evaluated
- 8,000 evaluated
- 9,000 evaluated
- 10,000 evaluated

Evaluated: 9,900 strategies with ≥ 5 years in both periods. Costs included. Screen: 1963-2004 (portfolios), to 2014 (ETFs); hold-out: 2005- / 2015-.

## Luck control

- Screen t ≥ 1.645 (one-sided 5%): 3,065 (31.0%; about 5% expected by chance if nothing worked)
- Pass the 10% false-discovery control: 2,504; also screen t ≥ 3: **1,258 survivors**

## Do screen winners persist?

- Rank correlation of screen and hold-out Sharpe, all strategies: 0.37; among strategies with screen Sharpe > 0 (removes the persistent drag of costs; descriptive, not pre-registered): 0.09
- Mean hold-out Sharpe: top 1% by screen -0.09; top 10% 0.05; middle 0.06; bottom 10% -0.44
- Survivors: mean screen Sharpe 0.95 → hold-out 0.06; hold-out verdicts {'REJECT': 709, 'UNDETERMINED': 508, 'CONTINUE': 41}

## By family

| Family | Tested | Screen t ≥ 1.645 | Survivors | Mean screen Sharpe | Mean hold-out Sharpe | Survivors' hold-out Sharpe | Best survivor hold-out |
|---|---|---|---|---|---|---|---|
| F1 time-series momentum | 1,860 | 41% | 279 | 0.31 | 0.10 | 0.14 | 0.76 |
| F10 regime filter | 833 | 25% | 45 | 0.24 | 0.20 | 0.22 | 0.66 |
| F11 overnight / intraday | 246 | 3% | 3 | -0.95 | -1.27 | -0.39 | -0.21 |
| F12 volume shock | 492 | 6% | 1 | -0.13 | -0.12 | 0.05 | 0.05 |
| F2 moving-average cross | 833 | 51% | 180 | 0.40 | 0.16 | 0.20 | 0.61 |
| F3 mean reversion | 733 | 4% | 5 | -0.66 | -0.04 | -0.16 | 0.19 |
| F4 breakout | 833 | 45% | 255 | 0.41 | -0.02 | -0.02 | 0.41 |
| F5 cross-sectional | 833 | 18% | 72 | -0.18 | -0.16 | -0.03 | 0.28 |
| F6 calendar | 833 | 36% | 126 | 0.14 | 0.01 | 0.17 | 0.46 |
| F7 lead-lag | 833 | 36% | 181 | 0.23 | -0.13 | -0.26 | 0.32 |
| F8 pairs | 833 | 3% | 3 | -0.36 | -0.06 | -0.14 | 0.28 |
| F9 volatility-managed | 738 | 62% | 108 | 0.42 | 0.32 | 0.30 | 0.75 |

## Survivors that are CONTINUE on the hold-out

| Family | Source | Parameters | Screen Sharpe (t) | Hold-out Sharpe (90% range) |
|---|---|---|---|---|
| F1 time-series momentum | ff | `('ind_Mach', 42, 0, 'lf', 5)` | 0.77 (4.4) | 0.79 (0.44 to 1.14) |
| F9 volatility-managed | ff | `('ind_Smoke', 63, 1)` | 0.51 (3.1) | 0.75 (0.40 to 1.10) |
| F9 volatility-managed | ff | `('ind_Smoke', 63, 2)` | 0.51 (3.0) | 0.74 (0.39 to 1.10) |
| F9 volatility-managed | ff | `('ind_Smoke', 21, 1)` | 0.55 (3.3) | 0.74 (0.39 to 1.09) |
| F9 volatility-managed | ff | `('ind_Smoke', 21, 2)` | 0.54 (3.2) | 0.74 (0.38 to 1.09) |
| F10 regime filter | ff | `('sbm_SMALL HiBM', 'own', 80, 'below')` | 1.10 (4.9) | 0.63 (0.28 to 0.98) |
| F1 time-series momentum | ff | `('ind_Fun', 21, 0, 'lf', 5)` | 0.84 (5.1) | 0.64 (0.29 to 0.99) |
| F10 regime filter | ff | `('sbm_ME4 BM5', 'own', 70, 'below')` | 0.62 (3.4) | 0.64 (0.29 to 0.99) |
| F2 moving-average cross | ff | `('sbm_SMALL HiBM', 10, 250, 'lf')` | 1.34 (6.2) | 0.61 (0.26 to 0.96) |
| F2 moving-average cross | ff | `('sbm_SMALL HiBM', 5, 250, 'lf')` | 1.38 (6.3) | 0.60 (0.25 to 0.95) |
| F2 moving-average cross | ff | `('ind_BusSv', 5, 100, 'lf')` | 0.69 (3.6) | 0.63 (0.28 to 0.98) |
| F1 time-series momentum | ff | `('sbm_ME4 BM4', 21, 0, 'lf', 21)` | 0.79 (4.3) | 0.64 (0.29 to 0.99) |
| F1 time-series momentum | ff | `('sbm_ME1 BM3', 10, 0, 'lf', 21)` | 1.08 (5.2) | 0.66 (0.30 to 1.01) |
| F1 time-series momentum | ff | `('ind_Smoke', 21, 5, 'lf', 5)` | 0.48 (3.0) | 0.61 (0.26 to 0.96) |
| F2 moving-average cross | ff | `('sbm_ME5 BM4', 50, 100, 'lf')` | 0.48 (3.0) | 0.61 (0.25 to 0.96) |
| F2 moving-average cross | ff | `('ind_Fun', 10, 100, 'lf')` | 0.65 (3.9) | 0.55 (0.20 to 0.90) |
| F2 moving-average cross | ff | `('ind_Fun', 5, 150, 'lf')` | 0.51 (3.0) | 0.53 (0.18 to 0.88) |
| F2 moving-average cross | ff | `('sbm_ME4 BM5', 20, 100, 'lf')` | 0.67 (3.6) | 0.57 (0.21 to 0.92) |
| F9 volatility-managed | ff | `('Mom', 126, 2)` | 1.50 (7.1) | 0.54 (0.19 to 0.90) |
| F9 volatility-managed | ff | `('Mom', 21, 2)` | 1.56 (7.4) | 0.53 (0.17 to 0.88) |
| F1 time-series momentum | ff | `('sbm_SMALL HiBM', 63, 5, 'lf', 5)` | 1.40 (6.5) | 0.54 (0.19 to 0.89) |
| F1 time-series momentum | ff | `('ind_Aero', 126, 5, 'lf', 5)` | 0.53 (3.1) | 0.55 (0.20 to 0.90) |
| F1 time-series momentum | ff | `('ind_Aero', 126, 0, 'lf', 1)` | 0.68 (3.9) | 0.54 (0.18 to 0.89) |
| F1 time-series momentum | ff | `('sbm_SMALL HiBM', 252, 5, 'lf', 1)` | 1.17 (5.5) | 0.54 (0.19 to 0.89) |
| F2 moving-average cross | ff | `('sbm_ME5 BM4', 50, 150, 'lf')` | 0.49 (3.1) | 0.54 (0.18 to 0.89) |
| F9 volatility-managed | ff | `('Mom', 63, 2)` | 1.53 (7.3) | 0.52 (0.17 to 0.88) |
| F9 volatility-managed | ff | `('ind_Fin', 21, 2)` | 0.60 (3.1) | 0.54 (0.19 to 0.89) |
| F2 moving-average cross | ff | `('sbm_ME3 BM4', 20, 100, 'lf')` | 0.85 (4.4) | 0.53 (0.18 to 0.88) |
| F2 moving-average cross | ff | `('sbm_SMALL HiBM', 5, 50, 'lf')` | 2.38 (11.0) | 0.54 (0.19 to 0.89) |
| F2 moving-average cross | ff | `('ind_Chips', 5, 50, 'lf')` | 0.64 (3.7) | 0.53 (0.18 to 0.89) |
| F1 time-series momentum | ff | `('ind_Fun', 63, 5, 'lf', 5)` | 0.59 (3.5) | 0.51 (0.15 to 0.86) |
| F2 moving-average cross | ff | `('ind_Mines', 5, 100, 'lf')` | 0.56 (3.2) | 0.52 (0.16 to 0.87) |
| F1 time-series momentum | ff | `('sbm_SMALL HiBM', 189, 5, 'lf', 21)` | 0.96 (4.5) | 0.51 (0.16 to 0.87) |
| F2 moving-average cross | ff | `('sbm_ME4 BM5', 50, 200, 'lf')` | 0.55 (3.0) | 0.51 (0.16 to 0.86) |
| F2 moving-average cross | ff | `('ind_Fin', 10, 150, 'lf')` | 0.58 (3.3) | 0.52 (0.17 to 0.88) |
| F1 time-series momentum | ff | `('sbm_SMALL HiBM', 252, 0, 'lf', 1)` | 1.21 (5.6) | 0.51 (0.15 to 0.86) |
| F2 moving-average cross | ff | `('ind_Meals', 5, 250, 'lf')` | 0.66 (3.7) | 0.53 (0.17 to 0.88) |
| F2 moving-average cross | etf | `('SPY', 20, 200, 'lf')` | 0.61 (3.0) | 0.55 (0.07 to 1.02) |
| F1 time-series momentum | ff | `('sbm_ME4 BM4', 21, 0, 'lf', 1)` | 1.21 (6.6) | 0.52 (0.16 to 0.87) |
| F2 moving-average cross | ff | `('sbm_ME4 BM2', 5, 100, 'lf')` | 0.66 (3.6) | 0.50 (0.15 to 0.85) |

## The 1.3 bar

- Strategies whose hold-out 90% lower bound exceeds 1.3: 0 (survivors: 0)
- Highest hold-out lower bound of any strategy (not a survivor test; pure hindsight): 0.59 (F10 regime filter, `('sbm_BIG LoBM', 'own', 80, 'below')`)