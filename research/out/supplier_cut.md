# PREREG42 — Short suppliers between a major customer's reported cut and their own report

Events (supplier × customer filing) by kind and whether a window exists: {('cut', False): 111, ('cut', True): 84, ('growth', False): 112, ('growth', True): 97}. With supplier prices: {('cut', False): 49, ('cut', True): 36, ('growth', False): 76, ('growth', True): 37}.

Net of 30 bps each way, 4 bps hedge, 3%/yr borrow on shorts. Factor-hedged (French 5 + momentum + industry + customer's own return), intercept excluded. Calendar time, equal weight.

| Book | Period | Positions | Annual return (net) | NW t | Sharpe (90% range) | Verdict |
|---|---|---|---|---|---|---|
| Short: customer cut (primary) | 2010-2018 | 27 | -4.1% | -0.45 | -0.16 (-0.75 to 0.43) | REJECT |
| Short: customer cut (primary) | 2019- | 6 | +5.4% | 1.53 | 0.68 (-0.05 to 1.41) | UNDETERMINED |
| Long: customer growth | 2010-2018 | 25 | +0.0% | 0.00 | 0.00 (-0.55 to 0.55) | UNDETERMINED |
| Long: customer growth | 2019- | 7 | +9.2% | 1.31 | 0.61 (-0.16 to 1.37) | UNDETERMINED |
| Placebo: cut, 126 days later | 2010-2018 | 27 | -5.2% | -0.41 | -0.14 (-0.71 to 0.43) | REJECT |
| Placebo: cut, 126 days later | 2019- | 6 | -4.6% | -1.10 | -0.46 (-1.16 to 0.23) | REJECT |
| Placebo: cut, supplier already reported | 2010-2018 | 22 | -2.0% | -0.69 | -0.23 (-0.78 to 0.32) | REJECT |
| Placebo: cut, supplier already reported | 2019- | 19 | -7.2% | -1.32 | -0.57 (-1.27 to 0.14) | REJECT |
| Long-short (both) | 2010-2018 | – | -1.8% | -0.32 | -0.11 (-0.66 to 0.45) | REJECT |
| Long-short (both) | 2019- | – | +6.9% | 1.89 | 0.84 (0.11 to 1.57) | CONTINUE |

## Supplier abnormal return over the window (before costs; positive = supplier rose)

| Book | Period | Events | Mean CAR | t (clustered by month) | Median days held |
|---|---|---|---|---|---|
| Short: customer cut (primary) | 2010-2018 | 27 | +1.00% | 0.33 | 8 |
| Long: customer growth | 2010-2018 | 25 | +1.28% | 0.38 | 9 |
| Placebo: cut, 126 days later | 2010-2018 | 27 | +1.39% | 0.37 | 8 |
| Placebo: cut, supplier already reported | 2010-2018 | 22 | +0.07% | 0.03 | 10 |
| Placebo: cut, supplier already reported | 2019- | 19 | +0.25% | 0.11 | 10 |

## Decision

- Hold-out short book: UNDETERMINED