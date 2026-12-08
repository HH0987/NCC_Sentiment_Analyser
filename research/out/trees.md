## 150 decision-tree strategies: data 2003-01-02 to 2026-12-08

All returns are beyond the instrument's ordinary return over the same days, after costs.

| Measure | Value |
|---|---|
| Verdicts on all data | 1 continue, 26 undetermined, 123 reject |
| Continue expected by luck | 1.1 |
| Surviving the luck check across 150 | 0 |
| Does search-period t predict hold-out t? (rank correlation) | +0.06 |
| Best 15 in the search: average t then / in the hold-out | +1.63 / -0.42 |
| Best 15 in the search: positive in the hold-out | 5 of 15 |

### Does complexity help?

| Level | What it adds | Trades per strategy (all data) | Average yearly gain, search | Hold-out | Average t, search | Hold-out | Positive in hold-out |
|---|---|---|---|---|---|---|---|
| 1 | event only | 207 | +0.15% | -0.80% | -0.10 | -0.29 | 15 of 30 |
| 2 | + trend | 127 | -0.59% | -0.33% | -0.40 | -0.27 | 12 of 30 |
| 3 | + volatility state | 81 | -0.24% | -0.36% | -0.24 | -0.26 | 10 of 30 |
| 4 | + second market | 41 | +0.01% | -0.25% | -0.06 | -0.36 | 9 of 30 |
| 5 | + target, stop and switch | 47 | -0.18% | +0.00% | +0.13 | +0.01 | 13 of 30 |

### By idea

| Idea | Average yearly gain, search | Hold-out | Average t, search | Hold-out |
|---|---|---|---|---|
| Breakdown to a 50-day low | -0.26% | +0.06% | -0.04 | -0.14 |
| Breakout to a 50-day high | -1.62% | -1.25% | -1.19 | -0.81 |
| Fade a sharp rise | +0.41% | +1.09% | +0.19 | +0.35 |
| Four falls in a row | +0.28% | +0.01% | +0.28 | -0.07 |
| Rebound after a sharp fall | +0.34% | -1.63% | +0.10 | -0.50 |

### Strongest on all data

| Strategy | Trades | Won | Gain per trade | Yearly gain | t search | t hold-out | t all | Sharpe (90% range) | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| A5 TLT: Rebound after a sharp fall, level 5 | 37 | 68% | +109 bps | +1.68% | 1.90 | 2.02 | 2.77 | +0.57 (+0.23 to +0.90) | CONTINUE |
| D5 EEM: Breakdown to a 50-day low, level 5 | 9 | 78% | +234 bps | +0.89% | 2.08 | 0.50 | 2.11 | +0.43 (+0.10 to +0.77) | UNDETERMINED |
| B1 EEM: Fade a sharp rise, level 1 | 294 | 50% | +38 bps | +4.75% | 2.17 | 0.34 | 1.96 | +0.40 (+0.07 to +0.74) | UNDETERMINED |
| B1 QQQ: Fade a sharp rise, level 1 | 310 | 43% | +27 bps | +3.45% | 0.30 | 2.22 | 1.78 | +0.36 (+0.03 to +0.70) | UNDETERMINED |
| D4 EEM: Breakdown to a 50-day low, level 4 | 10 | 70% | +292 bps | +1.23% | 1.81 | -0.22 | 1.75 | +0.36 (+0.02 to +0.70) | UNDETERMINED |
| B5 TLT: Fade a sharp rise, level 5 | 23 | 52% | +64 bps | +0.62% | -0.69 | 2.24 | 1.54 | +0.32 (-0.02 to +0.65) | UNDETERMINED |
| A3 TLT: Rebound after a sharp fall, level 3 | 73 | 63% | +37 bps | +1.12% | 1.06 | 1.02 | 1.47 | +0.30 (-0.04 to +0.64) | UNDETERMINED |
| D3 EEM: Breakdown to a 50-day low, level 3 | 14 | 57% | +179 bps | +1.06% | 1.60 | -0.39 | 1.44 | +0.30 (-0.04 to +0.63) | UNDETERMINED |
| E1 SPY: Four falls in a row, level 1 | 120 | 62% | +32 bps | +1.61% | 1.18 | 0.78 | 1.41 | +0.29 (-0.05 to +0.62) | UNDETERMINED |
| E1 TLT: Four falls in a row, level 1 | 138 | 57% | +21 bps | +1.21% | 0.78 | 1.23 | 1.39 | +0.28 (-0.05 to +0.62) | UNDETERMINED |
| A4 TLT: Rebound after a sharp fall, level 4 | 33 | 67% | +42 bps | +0.58% | -0.07 | 2.12 | 1.34 | +0.27 (-0.06 to +0.61) | UNDETERMINED |
| E5 EEM: Four falls in a row, level 5 | 9 | 78% | +95 bps | +0.36% | 1.00 | 1.15 | 1.29 | +0.26 (-0.07 to +0.60) | UNDETERMINED |

### Level-5 trees: branch probabilities, search then hold-out

| Strategy | Trades | P(target) | P(stopped) | P(timed out) | Switch leg won | Yearly gain search / hold-out |
|---|---|---|---|---|---|---|
| A5 TLT: Rebound after a sharp fall | 26/11 | 52% / 56% | 13% / 22% | 35% / 22% | 67% / 100% | +1.62% / +1.67% |
| D5 EEM: Breakdown to a 50-day low | 5/4 | 80% / 67% | 0% / 33% | 20% / 0% | nan% / 0% | +1.41% / +0.19% |
| B5 TLT: Fade a sharp rise | 12/11 | 14% / 55% | 71% / 0% | 14% / 45% | 60% / nan% | -0.26% / +1.75% |
| E5 EEM: Four falls in a row | 5/4 | 50% / 25% | 25% / 0% | 25% / 75% | 100% / nan% | +0.45% / +0.26% |
| D5 EFA: Breakdown to a 50-day low | 3/0 | 33% / nan% | 0% / nan% | 67% / nan% | nan% / nan% | +0.29% / +0.00% |
| E5 IWM: Four falls in a row | 6/6 | 60% / 20% | 20% / 20% | 20% / 60% | 100% / 100% | +0.25% / +0.49% |
| E5 SPY: Four falls in a row | 3/12 | 33% / 33% | 0% / 33% | 67% / 33% | nan% / 67% | +0.14% / +0.33% |
| A5 QQQ: Rebound after a sharp fall | 22/38 | 61% / 61% | 22% / 36% | 17% / 4% | 25% / 40% | -0.26% / +2.29% |
| E5 TLT: Four falls in a row | 8/6 | 50% / 25% | 33% / 50% | 17% / 25% | 100% / 50% | +0.59% / -0.15% |
| E5 QQQ: Four falls in a row | 7/8 | 33% / 43% | 17% / 14% | 50% / 43% | 100% / 0% | +0.41% / -0.09% |
