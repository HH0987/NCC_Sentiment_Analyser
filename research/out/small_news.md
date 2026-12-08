## Headline tests on companies outside the S&P 500, 2010-2019

Tickers with at least 50 headlines: 120; with Yahoo prices: 120 (100%).
Eligible company-days a year: about 31,296 (typical day: 120 companies; median dollar trading of those: $34.3m).
1,000 headlines for these tickers. Share of eligible company-days with any headline: 25%.

### A. News presence: sharp moves with and without news

4,822 sharp moves; 26% had news that day.

| Group | Moves | Continuation over 5 days, bps | t |
|---|---|---|---|
| With news | 1,267 | +31 | 2.18 |
| Without news | 3,555 | +1 | 0.14 |
| With minus without | 752 days | +34 | 1.57 |

2010-14: +25 bps (t 0.83); 2015-19: +42 bps (t 1.41). Placebo: +1 bps (t 0.03). Test A: FAIL.

### B. Under-reaction by type

Share matched by each rule: earnings 0.1%, guidance 0.1%, analyst rating 0.1%, deal 0.1%, legal or regulatory 0.1%, management change 0.1%, payout raised 0.1%, payout cut 0.1%, debt raised 0.1%, shares issued 0.1%, rating cut 0.1%, rating raised 0.1%, finance chief leaving 0.1%.

| Type | Events | News-day move, average size | Next 5 days | t | Next 20 days | t |
|---|---|---|---|---|---|---|
| earnings | 1,491 | 160 | -8 | -0.59 | -37 | -1.68 |
| guidance | 1,491 | 156 | -18 | -1.48 | -37 | -1.55 |
| analyst rating | 1,512 | 166 | +4 | 0.33 | +6 | 0.29 |
| deal | 1,509 | 160 | -8 | -0.68 | -8 | -0.31 |
| legal or regulatory | 1,510 | 159 | -7 | -0.57 | +6 | 0.26 |
| management change | 1,504 | 159 | +4 | 0.38 | +24 | 0.92 |
| payout raised | 2,974 | 157 | -5 | -0.50 | -13 | -0.73 |
| payout cut | 1,505 | 157 | +6 | 0.49 | +10 | 0.44 |
| debt raised | 1,523 | 166 | +3 | 0.22 | -3 | -0.11 |
| shares issued | 1,458 | 154 | +7 | 0.60 | +2 | 0.07 |
| rating cut | 1,538 | 161 | -1 | -0.08 | +49 | 1.97 |
| rating raised | 1,590 | 159 | -6 | -0.49 | +3 | 0.11 |
| finance chief leaving | 1,497 | 163 | -12 | -1.01 | -17 | -0.76 |

Surviving the luck check across types: none.

### C. Treasury hypotheses (direction set by the content)

Return in the predicted direction, bps.

| Hypothesis | Predicted | Events | News day | Next 5 days | t | Next 20 days | t | 2010-14 / 2015-19 (20 days) |
|---|---|---|---|---|---|---|---|---|
| payout cut | down | 1,505 | +5 | +27 | 2.23 | +9 | 0.36 | -3 / +9 |
| shares issued | down | 1,458 | +3 | -14 | -1.08 | +25 | 1.04 | +36 / +35 |
| rating cut | down | 1,538 | +3 | -2 | -0.18 | -5 | -0.20 | -31 / +5 |
| finance chief leaving | down | 1,497 | +4 | +9 | 0.75 | +51 | 2.09 | +37 / +50 |
| payout raised | up | 2,974 | -1 | +201 | 22.91 | +214 | 12.04 | +222 / +203 |
| rating raised | up | 1,590 | +2 | -14 | -1.16 | -20 | -0.80 | -90 / +27 |

Passing (t at or above 2.0, same sign in both halves, survives the luck check): finance chief leaving, payout raised.

### D. Tone (VADER)

20,581 company-days with clearly positive or negative headlines. On the day: -0 bps in the direction of the tone. Next five days: +0 bps (t 0.12). FAIL.

### Portfolios (each position at most 20% of capital)

| Portfolio | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |
|---|---|---|---|---|---|---|
| Fade moves without news | 30 bps | -35.2% | -9.64 | -3.05 (-3.57 to -2.53) | -98% | REJECT |
| Fade moves without news | 10 bps | -11.3% | -3.10 | -0.98 (-1.50 to -0.46) | -76% | REJECT |
| Follow moves with news | 30 bps | -8.0% | -2.55 | -0.81 (-1.33 to -0.29) | -63% | REJECT |
| Follow moves with news | 10 bps | +1.8% | 0.57 | +0.18 (-0.34 to +0.70) | -24% | UNDETERMINED |
| Follow tone | 30 bps | -35.1% | -22.07 | -6.98 (-7.50 to -6.46) | -97% | REJECT |
| Follow tone | 10 bps | -11.7% | -7.38 | -2.33 (-2.85 to -1.81) | -71% | REJECT |
| payout cut (sell) | 30 bps | -12.1% | -3.72 | -1.18 (-1.70 to -0.66) | -74% | REJECT |
| payout cut (sell) | 10 bps | -0.2% | -0.06 | -0.02 (-0.54 to +0.50) | -34% | UNDETERMINED |
| shares issued (sell) | 30 bps | -21.3% | -6.61 | -2.09 (-2.61 to -1.57) | -90% | REJECT |
| shares issued (sell) | 10 bps | -9.9% | -3.09 | -0.98 (-1.50 to -0.46) | -67% | REJECT |
| rating cut (sell) | 30 bps | -19.1% | -6.16 | -1.95 (-2.47 to -1.43) | -87% | REJECT |
| rating cut (sell) | 10 bps | -7.0% | -2.25 | -0.71 (-1.23 to -0.19) | -55% | REJECT |
| finance chief leaving (sell) | 30 bps | -15.7% | -4.96 | -1.57 (-2.09 to -1.05) | -83% | REJECT |
| finance chief leaving (sell) | 10 bps | -4.0% | -1.26 | -0.40 (-0.92 to +0.12) | -47% | REJECT |
| payout raised (buy) | 30 bps | +56.9% | 15.48 | +4.90 (+4.38 to +5.42) | -8% | CONTINUE |
| payout raised (buy) | 10 bps | +78.9% | 21.43 | +6.78 (+6.26 to +7.30) | -6% | CONTINUE |
| rating raised (buy) | 30 bps | -23.0% | -7.06 | -2.23 (-2.75 to -1.71) | -92% | REJECT |
| rating raised (buy) | 10 bps | -10.4% | -3.23 | -1.02 (-1.54 to -0.50) | -72% | REJECT |

Run time 0 minutes.
