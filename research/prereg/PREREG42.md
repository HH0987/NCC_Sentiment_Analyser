# PREREG42 — Trade the window: a major customer reports a big cut before its supplier reports

Written 2026-12-11. No returns have been looked at for this test. Study 41 used the same fundamentals and years for the business link only.

## Idea
When a disclosed major customer reports a big fall in its cost of revenue (a proxy for purchases), its dependent suppliers lose roughly their share of that fall (study 41, exploratory). If the customer reports first, the supplier's figures come out a median 11 days later. Short the supplier for that window.

This is the fundamentals version of customer momentum (Cohen & Frazzini 2008, published). The crowding clock applies.

## Events
- **Customer cut:** a customer quarterly filing (as first reported) whose excess year-on-year cost growth is in the bottom decile of all companies that calendar quarter, and at most −5%.
  - Excess = growth minus the median for its 2-digit SIC industry and quarter, winsorised (as in study 41).
- **Customer growth (secondary, long side):** top decile and at least +5%.
- **Link:** the supplier names the customer at ≥ 10% of revenue in a 10-K known before the customer's filing (study 40 links, amendment 1).
- **Window:** the supplier has a quarter ending within ±45 days of the customer's quarter end, and that quarter's figures were not yet public when the customer's became public. There must be at least 2 trading days between entry and the supplier's report.

## Positions
- **Entry:** close of the first trading day after the customer's filing becomes public. A filing after 16:00 New York time counts from the next trading day.
- **Exit:** close of the trading day after the supplier's figures for the matching quarter become public, capped at 63 trading days.
- **Abnormal return and hedge:** as in PREREG40. Factors: French 5, momentum, the supplier's 12-industry return, and the customer's own return. Estimated over days −280 to −30. The intercept is excluded.
- **Costs:** 30 bps each way, a 4 bps hedge, and 3% a year borrow on shorts.
- A supplier already in a position is not entered again until it exits.
- **Books** (calendar time, equal weight):
  - Short book (primary): customer cuts.
  - Long book: customer growth.
  - Long-short: the two combined, each side equally weighted.

## Placebos
- The same cut events with entry moved 126 trading days later and the same holding length.
- Cut events where the supplier had already reported first. Here the window is the 10 trading days after the customer's filing; the supplier's news is already out, so this book should earn nothing.

## Periods and decision
- Screen: entries 2010-2018. Hold-out: 2019 to latest, opened once.
- The hold-out verdict on the short book uses the DECISIONS.md standard: CONTINUE, UNDETERMINED or REJECT.
- The long-short book is reported alongside it, with its own verdict.
- Event-level: the mean cumulative abnormal return of suppliers through the window, with the t clustered by entry month.
