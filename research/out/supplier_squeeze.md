# PREREG40 — Customers stretching payables: short dependent suppliers


## Gate 2 — does the customer's stretch reach the supplier's receivables?

Supplier-customer quarter pairs: 6,390. The supplier reports after the customer in 52% of pairs; median gap 0 days.

| Period | Coefficient (days of supplier DSO per day of customer DPO × share) | t (clustered by supplier) | Pairs | Suppliers |
|---|---|---|---|---|
| 2010-2018 | 0.005 | 1.41 | 4,571 | 465 |
| 2019- | -0.003 | -0.54 | 1,819 | 270 |

Gate 2: FAIL.

## Gate 3 — price

Events (supplier × customer filing): all {'faster': 292, 'stretch': 278}; with supplier prices {'faster': 135, 'stretch': 132}. Suppliers already shorted from an earlier event are not shorted again until that position closes.

Net of 30 bps each way, 4 bps hedge, 3%/yr borrow. Calendar-time, equal weight, factor-hedged (French 5 + momentum + industry + customer's own return). Abnormal returns exclude the estimated intercept.

| Book | Period | Positions | Annual return (net) | NW t | Sharpe (90% range) | Verdict |
|---|---|---|---|---|---|---|
| Stretch (the strategy) | 2010-2018 | 76 | -3.5% | -0.28 | -0.09 (-0.63 to 0.45) | REJECT |
| Stretch (the strategy) | 2019- | 35 | -35.5% | -2.15 | -0.93 (-1.64 to -0.22) | REJECT |
| Placebo: customers paying faster | 2010-2018 | 73 | +16.7% | 1.30 | 0.44 (-0.12 to 0.99) | UNDETERMINED |
| Placebo: customers paying faster | 2019- | 51 | -13.2% | -0.70 | -0.31 (-1.03 to 0.41) | REJECT |
| Placebo: same suppliers, 126 days later | 2010-2018 | 74 | -1.6% | -0.13 | -0.04 (-0.60 to 0.51) | UNDETERMINED |
| Placebo: same suppliers, 126 days later | 2019- | 39 | -13.1% | -0.68 | -0.28 (-0.96 to 0.40) | REJECT |

Stretch minus placebo (same suppliers, 126 days later), on common days:

- 2010-2018: -1.9% a year, NW t -0.12
- 2019-: -23.1% a year, NW t -0.84

## Supplier abnormal return per event, explained (stretch events)

| Period | Mean CAR | t | Coef on excess ΔDPO (per day) | t | Coef customer prior 21d | t | Coef supplier prior 21d | t | Events |
|---|---|---|---|---|---|---|---|---|---|
| 2010-2018 | +1.39% | 0.31 | -0.6 bps | -1.99 | +0.232 | 0.66 | +0.111 | 0.38 | 43 |

## Decision

- Screen (2010-2018): t = -0.28 — fail
- Hold-out (2019-): REJECT (Sharpe -0.93, range -1.64 to -0.22)
- Business link (gate 2): not supported