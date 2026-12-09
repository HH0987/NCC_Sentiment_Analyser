# Findings

Status at 9 December 2026: 36 pre-registered studies, about 2,000 strategy and feature tests, no confirmed tradable edge. Detail for each study is in [research/README.md](../research/README.md); the dated log is [research/reports/RESULTS.md](../research/reports/RESULTS.md).

## What joins up

Five threads run through the results. Each is supported by several independent studies.

| Thread | Evidence (study numbers) | What it means |
|---|---|---|
| **1. Public, computable information is priced by the close** in large companies | Accounting rules, ML and random search (06-09, 12, 13, 25, 26); five-step chains (27, 28); news presence, type and tone (33, 34) | Anything a model can compute from filings or headlines is already in the price. The profitable step, "investors have not noticed", was false every time it was tested directly. |
| **2. Business consequences are predictable; prices already expect them** | Refinancing exposure predicts the rise in interest cost a year ahead (t 18); share pay predicts later buybacks (t 7.5) (27, 29) | Predicting what the accounts will show is not the same as predicting a surprise. |
| **3. Forced flows are real but small and fading** | Month-end rebalancing, index additions, Treasury auctions, rand flows, dividend dates (10, 11, 15-21) | Right sign, too small after costs, mostly gone since about 2018. |
| **4. Providing liquidity pays only in stress, and carries crash risk** | Snap-back and reversal (01, 02, 23), scarcity model (22); trend following is the mirror image (14) | Returns concentrate in 2008-10 and 2020; outside those years there is little, and March 2020 was a large loss. |
| **5. Under-reaction appears only where fewer people watch** | Payout-rise drift and headline tone in smaller companies (35) | Real in 2010-19 at the statistical level, but smaller than trading costs and absent in 2020-23 (36). |

## What does not join up

Isolated results with no mechanism linking them to the threads above. Each was tested further or set aside.

| Result | Status |
|---|---|
| Month-end dollar pattern (Jan-Mar, Jul-Sep) across emerging-market currencies (17, 18) | Present in several periods, no mechanism, inconclusive before 2004. Set aside. |
| Low interest rate paid on debt predicts lagging returns in large companies (29) | Found after the fact, not explained by recent borrowing, did not repeat in smaller companies (30). Unconfirmed. |
| US long-bond ETF rebound after sharp falls (31, 32) | Absent in futures and in three other countries' bonds. Closed. |
| Late annual-report filers react worse (28) | One of 23 tests in a narrow window. Chance level. |
| Run-up before S&P 500 additions (11, 24) | Held its size in both periods (t 2.6 combined) but needs announcement dates to be tradable. Open lead. |

## Gaps in understanding

1. **States, not transitions.** Every study tested a state ("a company is highly indebted") or an event ("a payout was raised"). None estimated how likely a company or market is to move from one state to the next, which is what a position actually depends on.
2. **No measure of expectations.** Without analyst forecasts or option prices, surprise was inferred from price reactions only.
3. **Regime was bolted on, not modelled.** Threads 3 and 4 depend on market stress, but stress entered only as a filter (VIX above its median), never as a state with its own dynamics.
4. **Before the announcement.** Studies measured reactions from the day of the news onward. The one lead that survived (index run-up) lives before the public date.

## Next steps

Ordered by how directly they address the gaps.

1. **A market-regime Markov chain.** Define three states from public data (calm, stressed, crisis: VIX, funding spreads, dealer-bank drawdown), estimate monthly transition probabilities on 1990-2012, and test on 2013-2026 whether the liquidity and flow trades (threads 3 and 4) pay only when the chance of moving from stressed to calm is high, and exit when the chance of moving to crisis rises. Free data; uses trade series already produced.
2. **A company treasury-state Markov chain.** Build yearly states from filings (comfortable, stretched, refinancing, stressed, distressed), estimate transition probabilities from about 600 large and 4,500 smaller companies, and test whether returns differ by the probability of deteriorating, not by the current ratio. This is where treasury knowledge defines the states.
3. **Index announcement dates.** Collect about 400 S&P announcement dates and test the run-up once.

Each would be pre-registered as before. A Markov chain is a way of organising the decision ("if in state A, the next state is B with probability p, so hold, hedge or exit"); it is not an edge by itself. The edge question stays the same: does the market price those transition probabilities correctly?
