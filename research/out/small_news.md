## Headline tests on companies outside the S&P 500, 2010-2019

Tickers with at least 50 headlines: 5,356; with Yahoo prices: 2,616 (49%). Download: found, refusals and no-data counts, tickers left unfetched: [2616, {'rate limited': 0, 'no data': 2740}, 0]. Of these tickers, past or present S&P members found: 433 of 600 (a check on how much is missing for reasons other than delisting).
Eligible company-days a year: about 369,649 (typical day: 1560 companies; median dollar trading of those: $6.5m).
1,781,530 headlines for these tickers. Share of eligible company-days with any headline: 17%.

### A. News presence: sharp moves with and without news

62,110 sharp moves; 51% had news that day.

| Group | Moves | Continuation over 5 days, bps | t |
|---|---|---|---|
| With news | 31,464 | -7 | -1.47 |
| Without news | 30,646 | -12 | -2.61 |
| With minus without | 2,360 days | +7 | 1.07 |

2010-14: +3 bps (t 0.29); 2015-19: +11 bps (t 1.20). Placebo: +9 bps (t 1.18). Test A: FAIL.

### B. Under-reaction by type

Share matched by each rule: earnings 19.4%, guidance 2.7%, analyst rating 6.5%, deal 1.9%, legal or regulatory 0.5%, management change 0.1%, payout raised 0.6%, payout cut 0.0%, debt raised 0.2%, shares issued 0.3%, rating cut 0.1%, rating raised 0.1%, finance chief leaving 0.0%.

| Type | Events | News-day move, average size | Next 5 days | t | Next 20 days | t |
|---|---|---|---|---|---|---|
| earnings | 64,209 | 199 | +4 | 0.97 | +10 | 1.70 |
| guidance | 19,541 | 262 | -5 | -0.94 | +5 | 0.48 |
| analyst rating | 35,321 | 257 | +1 | 0.22 | -1 | -0.18 |
| deal | 13,094 | 213 | -6 | -1.14 | -15 | -1.40 |
| legal or regulatory | 3,642 | 205 | -8 | -0.67 | -38 | -1.83 |
| management change | 579 | 240 | -43 | -1.93 | -171 | -3.87 |
| payout raised | 4,589 | 168 | -9 | -1.21 | -14 | -1.08 |
| payout cut | 264 | 232 | -89 | -1.89 | -128 | -0.98 |
| debt raised | 1,626 | 150 | -1 | -0.07 | -63 | -2.57 |
| shares issued | 2,184 | 260 | -2 | -0.09 | -5 | -0.17 |
| rating cut | 667 | 222 | -34 | -1.64 | -87 | -1.79 |
| rating raised | 418 | 163 | +8 | 0.37 | +34 | 0.97 |
| finance chief leaving | 384 | 228 | +1 | 0.03 | -63 | -1.04 |

Surviving the luck check across types: none.

### C. Treasury hypotheses (direction set by the content)

Return in the predicted direction, bps.

| Hypothesis | Predicted | Events | News day | Next 5 days | t | Next 20 days | t | 2010-14 / 2015-19 (20 days) |
|---|---|---|---|---|---|---|---|---|
| payout cut | down | 264 | +87 | -26 | -0.50 | -52 | -0.36 | +508 / -86 |
| shares issued | down | 2,184 | +64 | +8 | 0.48 | +36 | 1.01 | +15 / +54 |
| rating cut | down | 667 | +20 | -17 | -0.84 | -87 | -2.23 | -17 / -170 |
| finance chief leaving | down | 384 | +47 | +31 | 1.20 | +29 | 0.57 | -137 / +87 |
| payout raised | up | 4,589 | +51 | +28 | 3.50 | +44 | 2.71 | +53 / +45 |
| rating raised | up | 418 | +18 | +33 | 1.52 | +96 | 2.54 | +77 / -44 |

Passing (t at or above 2.0, same sign in both halves, survives the luck check): payout raised.

### D. Tone (VADER)

96,649 company-days with clearly positive or negative headlines. On the day: +19 bps in the direction of the tone. Next five days: +7 bps (t 3.48). PASS.

### Portfolios (each position at most 20% of capital)

| Portfolio | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |
|---|---|---|---|---|---|---|
| Fade moves without news | 30 bps | -34.8% | -13.70 | -4.34 (-4.86 to -3.81) | -97% | REJECT |
| Fade moves without news | 10 bps | -9.1% | -3.60 | -1.14 (-1.66 to -0.62) | -66% | REJECT |
| Follow moves with news | 30 bps | -38.7% | -15.18 | -4.80 (-5.32 to -4.28) | -98% | REJECT |
| Follow moves with news | 10 bps | -13.7% | -5.40 | -1.71 (-2.23 to -1.19) | -77% | REJECT |
| Follow tone | 30 bps | -31.1% | -33.98 | -10.75 (-11.27 to -10.23) | -96% | REJECT |
| Follow tone | 10 bps | -8.5% | -9.36 | -2.96 (-3.48 to -2.44) | -58% | REJECT |
| payout cut (sell) | 30 bps | -4.3% | -2.44 | -0.77 (-1.29 to -0.25) | -44% | REJECT |
| payout cut (sell) | 10 bps | -2.5% | -1.47 | -0.46 (-0.98 to +0.06) | -37% | REJECT |
| shares issued (sell) | 30 bps | -22.1% | -4.22 | -1.33 (-1.86 to -0.81) | -90% | REJECT |
| shares issued (sell) | 10 bps | -5.8% | -1.12 | -0.36 (-0.88 to +0.17) | -58% | REJECT |
| rating cut (sell) | 30 bps | -8.6% | -3.57 | -1.13 (-1.65 to -0.61) | -63% | REJECT |
| rating cut (sell) | 10 bps | -3.6% | -1.50 | -0.47 (-0.99 to +0.05) | -43% | REJECT |
| finance chief leaving (sell) | 30 bps | -2.1% | -1.10 | -0.35 (-0.87 to +0.17) | -34% | REJECT |
| finance chief leaving (sell) | 10 bps | +0.9% | 0.45 | +0.14 (-0.38 to +0.66) | -23% | UNDETERMINED |
| payout raised (buy) | 30 bps | -21.0% | -6.36 | -2.01 (-2.53 to -1.49) | -89% | REJECT |
| payout raised (buy) | 10 bps | +1.5% | 0.47 | +0.15 (-0.37 to +0.67) | -29% | UNDETERMINED |
| rating raised (buy) | 30 bps | -4.3% | -2.65 | -0.84 (-1.36 to -0.32) | -41% | REJECT |
| rating raised (buy) | 10 bps | -1.1% | -0.67 | -0.21 (-0.73 to +0.31) | -28% | REJECT |

Run time 18 minutes.
