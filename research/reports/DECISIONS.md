# Decision standard (adopted 7 Dec 2026)

## Why
Until now a test either cleared a pass mark or "failed". That treats "we showed it does not work" and "we could not tell" as the same thing. Wrongly rejecting a good strategy costs time, income and compute, so the two must be separated.

## The standard
For one pre-registered hypothesis with a mechanism (not for batteries of many strategies):
- S = the strategy's yearly Sharpe ratio after costs, estimated as t divided by the square root of the years covered.
- The 90% range for S is (t - 1.645) to (t + 1.645), each divided by the square root of the years.
- Worthwhile = a Sharpe ratio of 0.5 or more.

| Verdict | Rule | Meaning |
|---|---|---|
| CONTINUE | S >= 0.5 and the whole range is above zero | Evidence it works; test on fresh data |
| REJECT | The top of the range is below 0.5 | Evidence it is not worthwhile, even allowing for luck |
| UNDETERMINED | Anything else | Not enough data to say; get more before deciding |

- UNDETERMINED is resolved with more data: open the next locked period and judge on the combined sample. Because that is a second look, CONTINUE then needs t >= 2.5 on the combined sample.
- CONTINUE means keep investigating. Trading still needs a fresh-data confirmation and a paper-trading period.
- A short test cannot reject: with 5 years of data even t = 0 is UNDETERMINED (range up to 0.74). Rejection needs roughly 11 years of flat results, or fewer years of clearly negative ones.

## Past results under this standard

| Test | t | Years | Sharpe | 90% range | Verdict |
|---|---|---|---|---|---|
| Month-end stock/bond flow, fresh 2018-26 | 0.84 | 9 | +0.28 | -0.27 to +0.83 | UNDETERMINED |
| Month-end flow, both periods pooled | 2.38 | 22 | +0.51 | +0.16 to +0.86 | CONTINUE |
| Index-addition reversal 2009-17 | 0.53 | 8 | +0.18 | -0.39 to +0.75 | UNDETERMINED |
| ML trees, 108 features 2015-19 | 1.40 | 5 | +0.63 | -0.11 to +1.36 | UNDETERMINED |
| Twelve-theme trees 2015-19 | -1.30 | 5 | -0.58 | -1.32 to +0.15 | REJECT |
| Profit backed by cash, fresh 2023-26 | 0.75 | 4 | +0.38 | -0.45 to +1.21 | UNDETERMINED |
| Trend following, own return 2003-17 | 2.12 | 15 | +0.55 | +0.12 to +0.98 | CONTINUE |
| Trend following, extra over holding 2003-17 | 0.83 | 15 | +0.22 | -0.21 to +0.64 | UNDETERMINED |
| Rand coupon dates 2004-17 | -0.37 | 14 | -0.10 | -0.54 to +0.34 | REJECT |
| Dividend run-up before costs 2010-17 | -0.73 | 8 | -0.26 | -0.84 to +0.32 | REJECT |
| Treasury auction cycle 2003-17 | 1.81 | 15 | +0.47 | +0.04 to +0.89 | UNDETERMINED |
| Auction rebound, high dealer share 2008-17 | 1.11 | 9 | +0.37 | -0.18 to +0.91 | UNDETERMINED |

Reading: three ideas are properly rejected. Most of what was called a fail is undetermined. The pooled month-end figure mixes a strong early period with a weak recent one, so its CONTINUE is weaker than it looks.
Locked periods still unopened for undetermined ideas: ML trees 2020-22 and 2023-26; trend 2018-26; index additions 2018-26. (The auction cycle's fresh period was opened by PREREG22 on 7 Dec 2026: -16 bps per auction week; closed.)

| Scarcity model, screen 2005-17 | 2.37 | 13 | +0.66 | +0.20 to +1.12 | CONTINUE |
| Scarcity model, fresh 2018-26 | -0.18 | 9 | -0.06 | -0.61 to +0.49 | REJECT |

| One-week reversal at 3 bps, fresh 2011-17 and 2023-26 | -1.03 | 11 | -0.32 | -0.82 to +0.19 | REJECT |

## Last locked periods opened (PREREG24, 7 Dec 2026)

| Test | t | Years | Sharpe | 90% range | Verdict |
|---|---|---|---|---|---|
| ML trees, new data 2020-26 | -0.54 | 7 | -0.21 | -0.83 to +0.42 | REJECT |
| ML trees, all data 2015-26 | 0.49 | 12 | +0.14 | -0.33 to +0.62 | UNDETERMINED |
| Trend, own return, new data 2018-26 | 0.49 | 9 | +0.16 | -0.39 to +0.72 | UNDETERMINED |
| Trend, own return, all data | 1.98 | 24 | +0.41 | +0.07 to +0.74 | UNDETERMINED |
| Trend, extra over holding, new data 2018-26 | 0.23 | 9 | +0.08 | -0.47 to +0.63 | UNDETERMINED |
| Trend, extra over holding, all data | 0.80 | 24 | +0.16 | -0.17 to +0.50 | UNDETERMINED |
| Index-addition reversal, new data 2018-26 | 0.12 | 9 | +0.04 | -0.51 to +0.59 | UNDETERMINED |
| Index-addition reversal, all data | 0.45 | 17 | +0.11 | -0.29 to +0.51 | UNDETERMINED |
| (info) Index-addition run-up before the date, before costs, all data | 2.61 | 17 | +0.63 | +0.23 to +1.03 | CONTINUE |

UNDETERMINED with no data left is recorded as "not shown to work" and set aside. No locked periods remain.

## Five-step strategies (PREREG27)

| Test | t | Years | Sharpe | 90% range | Verdict |
|---|---|---|---|---|---|
| Refinancing wall, when yields rising | -1.01 | 15 | -0.26 | -0.69 to +0.16 | REJECT |
| Hidden assets (research capital) | 0.42 | 15 | +0.11 | -0.32 to +0.53 | UNDETERMINED |
| Owner earnings | 0.24 | 15 | +0.06 | -0.36 to +0.49 | REJECT |
| Borrowing with the direction of yields | -1.64 | 15 | -0.42 | -0.85 to +0.00 | REJECT |

| Dislocation: fade no-news moves, 10 bps | -5.14 | 10 | -1.63 | -2.15 to -1.11 | REJECT |
| Dislocation: follow news moves, 10 bps | -5.72 | 10 | -1.81 | -2.33 to -1.29 | REJECT |

## Headline tests, smaller companies (PREREG35)

| Test | t | Years | Sharpe | 90% range | Verdict |
|---|---|---|---|---|---|
| Payout raised, buy, 5-day hold, 30 bps | -6.36 | 10 | -2.01 | -2.53 to -1.49 | REJECT |
| Payout raised, buy, 5-day hold, 10 bps | 0.47 | 10 | +0.15 | -0.37 to +0.67 | UNDETERMINED |
| Follow tone, 5-day hold, 30 bps | -33.98 | 10 | -10.75 | -11.27 to -10.23 | REJECT |

| Payout raised, smaller companies, 20-day book, 2020-23, 30 bps | -2.11 | 4 | -1.00 | -1.79 to -0.22 | REJECT |

- 2026-12-10, PREREG37: the crowding clock MATTERS. A strategy's first publication year is a required component in the strategy library, and any candidate already published is presumed to have lost most of its edge unless shown otherwise on post-publication data.
- 2026-12-10, PREREG38: a calendar of scheduled events does NOT explain factor or trend P&L. Explaining P&L needs an unscheduled information diary (news, filings, macro surprises) and/or market state; the calendar diary is kept as a control layer.
- 2026-12-10, PREREG39: market-wide information does not explain long-short or trend P&L, because those strategies' exposures move with their holdings. P&L attribution must be done at the level of holdings: tag the events hitting each position, then sum.
- 2026-12-11, PREREG40: REJECT the customer-payables-stretch → short-supplier strategy. There is no business link in reported numbers, and no price effect. The sample is small (132 priced events), and delisted suppliers are missing, which biases against the strategy.
- 2026-12-11, PREREG41: the pre-registered OLS business link fails. An exploratory median view shows roughly proportional revenue pass-through. A price test of the 11-day window when the customer files first would be the fundamentals version of Cohen & Frazzini (2008): published, so the crowding clock applies.
- 2026-12-11, PREREG42: the primary short book is UNDETERMINED on the hold-out and REJECT on the screen. The long-short is CONTINUE under the standard on 13 hold-out positions, which is not credible on its own. All historical years have now been used. The only clean test left is forward: log new events from 2027 as they happen (paper trade), with the rules unchanged.
- 2026-12-15, PREREG43: no human-drive strategy beats a Sharpe of 1.3 or adds ≥ 0.10 to an S&P 500 ISA proxy. H01 and H03 are CONTINUE standalone, at about the ISA's own Sharpe. H12 is REJECT. The rest are UNDETERMINED. H09 is untested (FRED blocked).
- 2026-12-16, PREREG44: CFO style is real but small, about 5-15% of the wording; distinctive phrases travel with the CFO (t 4.7). Concern language is mostly about the firm. No pre-registered leak: departures from a CFO's own norm add ≤ 0.004 AUC. A longer-than-usual sentence length is a stable but weak warning sign. Not worth a trading test on its own; usable as a control in text strategies.
- 2026-12-21, PREREG45: 10,000 generated strategies give no edge. Back-test winners do not persist (top 1% → −0.09 hold-out Sharpe). The few CONTINUE results are long/flat equity timing that mostly carries the equity premium. Nothing approaches 1.3.
- 2026-12-22, PREREG46: corporate event cascades exist (likelihood gain on held-out years) but are short-lived and confined to the firm. No measurable contagion through industry peers or disclosed customers and suppliers. The cascade state does not improve year-ahead distress forecasts over simple counts. A price test needs delisted prices.
- 2026-12-22, PREREG47: no credible cross-domain edge. The only survivors are long-penny-stock rules, explained by survivorship in a current-listings price set. Cross-domain combinations without a price-under-$5 leg did not survive the hold-out. Binding constraint: survivorship-free prices.
- 2026-12-30, PREREG48: BIN. Industry and market aggregates of survivorship-free filing signals do not predict ETF returns out of sample. The payment-behaviour signal that the literature finds requires private payment-timeliness data; reported payables days do not substitute for it.
- 2026-12-30, PREREG49: BIN. 50,000 automated, steered hypotheses over all our public filing features find nothing beyond chance against survivorship-free industry and factor returns: validation 5.6% vs null twins 9.8%. Calibration shows the engine would have found an edge of about IR 1.5 or more on MD&A/10-K features. So this data contains no large industry-level edge, and smaller ones need longer or different data. Run 1 voided by a P&L/factor alignment bug, caught because null twins passed far too often.

## Amendment, 30 Dec 2026: the t-statistics are miscalibrated in two known cases; re-grading
**Evidence.**
- Engine null twins (PREREG49) with sign fixed: t spread 1.04–1.06 on 10–16 contiguous years, but 1.08–1.42 on the 5-year validation window. The spread grows with the holding period. With 12-month holds, null "t ≥ 2" ran at 11% against 2.3% nominal.
- `research/studies/t_calibration.py` simulates the two causes:

| Case | t spread under no edge | False "t ≥ 2" (nominal 2.3%) |
|---|---|---|
| 60 months, 12-month overlapping holds, even pure noise | 1.27–1.36 | 5–8% |
| 60 months, 1-month holds | 1.02–1.18 | 2–5% |
| Persistent positions (autocorrelation 0.98) on an asset with a Sharpe-0.5 premium, raw return, 60 or 180 months | 1.33–1.52 | 7–10% |
| Same, after regressing on the traded asset, 180 months | 1.03–1.11 | 2–4% |

- Causes:
  - Newey-West's small-sample bias when holds overlap;
  - slow-moving positions × a risk premium give long-memory P&L that a few lags cannot absorb.

**New rules.**
1. **Raw-return timing is not evidence.** Any timing or allocation rule is judged on alpha over static exposure to what it trades, never on its own Sharpe.
2. **Own null.** Every verdict on a window under 10 years, or with holds over 1 month, uses the test's own null: its positions shifted in time, at least 500 shifts. Nominal t is reported but not used.
3. **Second look.** The t ≥ 2.5 rule on pooled samples is enforced. It was not, below.
4. **Power before running.** Each pre-registration states the minimum Sharpe it can detect (t 3 needs Sharpe ≈ 3/√years) and why the plausible edge is at least that large. If not, the test is not run.

**Re-grading of every past CONTINUE on P&L**
| Test | Was | Now | Why |
|---|---|---|---|
| Month-end flow, both periods pooled (t 2.38, 22 years) | CONTINUE | UNDETERMINED | Pooled second look needs t ≥ 2.5; fresh data alone t 0.84 |
| Trend following, own return 2003-17 (t 2.12) | CONTINUE | UNDETERMINED | Raw persistent timing (rule 1). Extra over holding t 0.83; new data t 0.49 |
| Scarcity model, screen 2005-17 | CONTINUE | REJECT (unchanged) | Fresh data already REJECT |
| H01 CAPE and H03 HMM regime, standalone (PREREG43) | CONTINUE | No evidence of edge | Raw allocation Sharpe is mostly the equity premium; gains over the ISA proxy +0.05 and +0.06 |
| Study 45: 41 long/flat timing survivors | CONTINUE | No evidence of edge | Same mechanism (rule 1) |
| PREREG42 long-short 2019- (t 1.89, 13 positions) | CONTINUE | UNDETERMINED | Short, lumpy sample; with a t spread of 1.1–1.3 the lower bound falls below 0 |
| Study 47: 19 penny-stock survivors | CONTINUE | No evidence of edge | Survivorship (already noted) |
| Index-addition run-up, before costs (info) | CONTINUE | Info only (unchanged) | Before costs; t 2.61 is at the 2.5 bar |

**Net position after 49 studies:** no test of a trading edge stands at CONTINUE.
