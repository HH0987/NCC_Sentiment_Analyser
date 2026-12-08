## Is the surviving tree luck?

### The original on TLT (for reference)

| Version | Trades | Won | Gain per trade bps | Yearly gain | t | |
|---|---|---|---|---|---|---|
| Original, entry at next open | 37 | 68% | +108 | +1.64% | 2.76 |  |
| Same, entry at next close | 38 | 68% | +108 | +1.68% | 2.06 |  |

### Test 1: rebuilt 30-year bond, before the ETF existed

Check of the rebuilt series against TLT, 2002-07-31 on: daily correlation 0.94.

| Period | Trades | Won | Gain per trade bps | Yearly gain | t | |
|---|---|---|---|---|---|---|
| 1977-1989, share volatility in place of the VIX | 31 | 55% | +36 | +0.89% | 1.21 |  |
| 1990 to mid-2002, exact rule | 44 | 57% | -11 | -0.38% | -0.71 |  |
| 1977 to mid-2002 together (the test) | 75 | 56% | +8 | +0.25% | 0.30 | FAIL |
| 2003 on, rebuilt series (comparison with TLT) | 39 | 54% | +24 | +0.39% | 0.62 |  |

### Test 2: random days in place of the sharp falls

41 sharp-fall days among 863 days that met the other conditions. Real total gain +40.0%; random versions average +1.7% (middle 90%: -23.1% to +25.2%).
The real result beats 100% of random versions: PASS.

### Test 3: neighbouring settings on TLT (yearly gain, t)

| Fall threshold | Exit at 0.75 | Exit at 1.0 | Exit at 1.25 |
|---|---|---|---|
| 1.0  | +2.33% (t 2.86, 78 trades) | +2.25% (t 2.73, 70 trades) | +2.40% (t 2.30, 66 trades) |
| 1.25  | +1.60% (t 2.47, 57 trades) | +1.25% (t 1.86, 52 trades) | +1.04% (t 1.35, 50 trades) |
| 1.5  | +1.75% (t 3.02, 40 trades) | +1.64% (t 2.76, 37 trades) | +1.42% (t 2.01, 37 trades) |
| 1.75  | +1.21% (t 2.17, 32 trades) | +1.47% (t 2.65, 28 trades) | +1.25% (t 1.90, 29 trades) |
| 2.0  | +0.81% (t 1.71, 24 trades) | +1.04% (t 2.06, 21 trades) | +0.98% (t 1.58, 21 trades) |

15 of 15 positive; original t 2.76, median of the other fourteen 2.12: PASS.

## Verdict: LUCK (not all three pass)  [history fail, random days pass, neighbours pass]
