# PREREG47 — Cross-domain conjunction engine: about 9,000 never-combined stock rules

Written 2026-12-22, before the panel is built or any return is computed. A probe found that FNSPID carries daily prices for about 7,700 US tickers to 2023, some ending in 2020.

## Idea
Earlier searches varied one kind of signal. This one combines conditions from **different domains** that nobody would naturally put together:
- price behaviour;
- filed corporate events;
- annual-report language and the CFO's own writing habits;
- point-in-time accounts;
- supply-chain and industry contagion;
- the macro regime.

All of these come from tables we built ourselves (studies 40-46).

## Panel
- Month-ends from 2009-01 to 2023-11. Firms are FNSPID price tickers mapped to SEC CIKs (FinzData and Tallyfold maps).
- **Outcome:** the next month's return minus the equal-weight universe return that month (market-neutral), clipped to [−90%, +300%].
- **Rule for conditions:** each condition uses only information public by the month-end.
  - Annual-report language for filing year y applies from January y+1 to December y+1.
  - Accounts apply for 120 days after acceptance.
  - Events count by filing date.

## 45 conditions in 6 domains
- **Price (9):**
  - 12-1 month momentum, top decile and bottom decile;
  - 1-month return, top and bottom decile;
  - 60-day volatility, top decile;
  - within 5% of the 52-week low; within 5% of the 52-week high;
  - volume over the last 21 days ≥ 2 × the prior year's average;
  - price under $5.
- **Events (10), 8-K in the last 90 days:**
  - any adverse event;
  - restatement or auditor change;
  - debt acceleration or delisting notice;
  - impairment or restructuring;
  - CFO departure;
  - new debt obligation (2.03);
  - material agreement entered (1.01);
  - results (2.02) in the last 30 days;
  - the first adverse event in 2 years (onset);
  - 2 or more adverse events within 34 days (cascade active).
- **Language (8), MD&A, industry-year adjusted:**
  - concern index in the top fifth;
  - concern index change, top fifth; bottom fifth (improving);
  - sentence length above the CFO's own norm, top fifth;
  - new CFO name this year;
  - uncertainty words, top fifth;
  - first-person words, top fifth;
  - MD&A length growth, top fifth.
- **Accounts (7), excess year-on-year changes as in study 40:**
  - ΔDPO top decile; ΔDPO bottom decile;
  - ΔDSO top decile;
  - revenue growth top decile; bottom decile;
  - cost growth bottom decile (cutting purchases);
  - revenue growth and ΔDSO both in the top third (possible channel stuffing).
- **Network (5):**
  - a disclosed customer had an adverse event in the last 90 days;
  - a customer reported a bottom-decile cost cut in the last 120 days;
  - a disclosed supplier had an adverse event in the last 90 days;
  - the industry's (SIC2) adverse-event rate over the last 90 days is in its top decile of months;
  - an industry peer filed a restatement or bankruptcy in the last 30 days.
- **Macro and calendar (6):**
  - VIX > 25;
  - S&P 500 12-month return < 0;
  - yield curve inverted (10-year below 3-month);
  - January;
  - the next month is results season (Jan, Apr, Jul, Oct);
  - HYG 3-month return < −3%.

## Rules
- Every single condition, every pair from two different domains, and every triple from three different domains: 45 + 835 + 8,175 = 9,055 rules.
- **Rule return:** the equal-weight mean outcome of firms meeting all its conditions that month, when there are at least 5; otherwise flat.
- **Direction:** set by the sign of the screen mean, then fixed.
- **Costs:** 30 bps each way × turnover. Shorts pay 3% a year borrow.
- **Eligibility:** at least 36 active months in the screen and 24 in the hold-out.

## Luck control and decision
- Screen: 2010-2016. Hold-out: 2017-2023, opened once.
- **Screen survivors** must pass:
  - Benjamini-Hochberg at a 10% false discovery rate, on two-sided Newey-West (3 lags) p-values of the net monthly series;
  - and |t| ≥ 3.
- **Empirical null:** rerun the whole engine once with outcomes shuffled across firms within each month. Report the number of "survivors" it produces.
- **Hold-out:** each survivor must keep its sign. Scored with the DECISIONS.md standard (Sharpe = t / √years).
- **Persistence:** rank correlation of screen and hold-out signed returns; hold-out means of the top 1% and top 10% of the screen.
- **Bars:**
  - "Novel edge": a survivor that is CONTINUE on the hold-out, and that is not just a single published price condition.
  - "Beats the ISA": a hold-out 90% lower bound above 1.3.

## Known bias
Tickers are mapped with current SEC maps and the price set is partly survivor-only. This favours long rules that look good by luck. Survivors that are long-only, or tilted to low prices, are treated with suspicion.
