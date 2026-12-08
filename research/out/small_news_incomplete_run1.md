## Headline tests on companies outside the S&P 500, 2010-2019

Tickers with at least 50 headlines: 5,356; with Yahoo prices: 670 (13%).
Eligible company-days a year: about 92,365 (typical day: 392 companies; median dollar trading of those: $6.1m).
456,546 headlines for these tickers. Share of eligible company-days with any headline: 17%.

### A. News presence: sharp moves with and without news

16,358 sharp moves; 52% had news that day.

| Group | Moves | Continuation over 5 days, bps | t |
|---|---|---|---|
| With news | 8,487 | -2 | -0.22 |
| Without news | 7,871 | -5 | -0.62 |
| With minus without | 1,809 days | +4 | 0.32 |

2010-14: -10 bps (t -0.52); 2015-19: +13 bps (t 0.83). Placebo: -4 bps (t -0.28). Test A: FAIL.

### B. Under-reaction by type

Share matched by each rule: earnings 21.1%, guidance 2.7%, analyst rating 7.1%, deal 2.3%, legal or regulatory 0.5%, management change 0.1%, payout raised 0.7%, payout cut 0.0%, debt raised 0.2%, shares issued 0.4%, rating cut 0.1%, rating raised 0.1%, finance chief leaving 0.0%.

| Type | Events | News-day move, average size | Next 5 days | t | Next 20 days | t |
|---|---|---|---|---|---|---|
| earnings | 17,174 | 208 | -7 | -1.14 | -11 | -0.96 |
| guidance | 4,899 | 281 | -1 | -0.14 | +17 | 0.95 |
| analyst rating | 10,100 | 244 | +3 | 0.52 | +6 | 0.52 |
| deal | 4,001 | 203 | +9 | 1.05 | +22 | 1.28 |
| legal or regulatory | 1,001 | 216 | -16 | -0.93 | -54 | -2.04 |
| management change | 162 | 221 | -94 | -3.06 | -190 | -3.36 |
| payout raised | 1,299 | 173 | -23 | -1.88 | -43 | -1.69 |
| payout cut | 57 | too few | | | | |
| debt raised | 486 | 150 | +8 | 0.41 | -64 | -1.88 |
| shares issued | 680 | 228 | -31 | -1.28 | -99 | -1.89 |
| rating cut | 188 | 272 | -39 | -0.97 | -59 | -0.64 |
| rating raised | 112 | 173 | -31 | -0.70 | +24 | 0.37 |
| finance chief leaving | 114 | 197 | +50 | 1.11 | +80 | 1.03 |

Surviving the luck check across types: management change.

### C. Treasury hypotheses (direction set by the content)

Return in the predicted direction, bps.

| Hypothesis | Predicted | Events | News day | Next 5 days | t | Next 20 days | t | 2010-14 / 2015-19 (20 days) |
|---|---|---|---|---|---|---|---|---|
| payout cut | down | 57 | too few to test | | | | | |
| shares issued | down | 680 | +49 | -35 | -1.28 | -107 | -2.08 | -27 / -96 |
| rating cut | down | 188 | +73 | -65 | -2.10 | -39 | -0.56 | +26 / -162 |
| finance chief leaving | down | 114 | +79 | +53 | 1.38 | +92 | 1.16 | +5 / +137 |
| payout raised | up | 1,299 | +50 | +18 | 1.39 | +47 | 2.03 | +8 / +68 |
| rating raised | up | 112 | +37 | +4 | 0.10 | +30 | 0.47 | -31 / +172 |

Passing (t at or above 2.0, same sign in both halves, survives the luck check): none.

### D. Tone (VADER)

24,679 company-days with clearly positive or negative headlines. On the day: +21 bps in the direction of the tone. Next five days: +5 bps (t 1.36). FAIL.

### Portfolios (each position at most 20% of capital)

| Portfolio | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |
|---|---|---|---|---|---|---|
| Fade moves without news | 30 bps | -35.4% | -10.31 | -3.26 (-3.78 to -2.74) | -97% | REJECT |
| Fade moves without news | 10 bps | -10.8% | -3.18 | -1.01 (-1.53 to -0.49) | -71% | REJECT |
| Follow moves with news | 30 bps | -33.4% | -8.40 | -2.66 (-3.18 to -2.14) | -97% | REJECT |
| Follow moves with news | 10 bps | -8.9% | -2.26 | -0.72 (-1.24 to -0.20) | -64% | REJECT |
| Follow tone | 30 bps | -33.0% | -18.81 | -5.95 (-6.47 to -5.43) | -96% | REJECT |
| Follow tone | 10 bps | -9.3% | -5.28 | -1.67 (-2.19 to -1.15) | -61% | REJECT |
| shares issued (sell) | 30 bps | -13.1% | -4.22 | -1.34 (-1.86 to -0.82) | -75% | REJECT |
| shares issued (sell) | 10 bps | -7.6% | -2.48 | -0.78 (-1.30 to -0.26) | -57% | REJECT |
| rating cut (sell) | 30 bps | -4.6% | -3.42 | -1.08 (-1.60 to -0.56) | -38% | REJECT |
| rating cut (sell) | 10 bps | -3.2% | -2.35 | -0.74 (-1.27 to -0.22) | -29% | REJECT |
| finance chief leaving (sell) | 30 bps | -0.6% | -0.50 | -0.16 (-0.68 to +0.36) | -16% | REJECT |
| finance chief leaving (sell) | 10 bps | +0.4% | 0.32 | +0.10 (-0.42 to +0.62) | -12% | UNDETERMINED |
| payout raised (buy) | 30 bps | -11.5% | -3.91 | -1.24 (-1.76 to -0.72) | -71% | REJECT |
| payout raised (buy) | 10 bps | -1.3% | -0.44 | -0.14 (-0.66 to +0.38) | -31% | REJECT |
| rating raised (buy) | 30 bps | -1.4% | -1.53 | -0.48 (-1.00 to +0.04) | -14% | REJECT |
| rating raised (buy) | 10 bps | -0.5% | -0.52 | -0.17 (-0.69 to +0.36) | -8% | REJECT |

Run time 4 minutes.
