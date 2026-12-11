# PREREG41 — How much business do suppliers lose when a major customer cuts back?

Written 2026-12-11, before this measurement is run. This is not a trading test, and no returns are used.

## Question
When a disclosed major customer buys less, how much of the supplier's revenue goes with it? If the disclosed share is right, a customer cutting purchases by 10% should cut the supplier's revenue by about share × 10%, so the coefficient should be about 1. Does the customer report first, leaving a window before the supplier's own figures come out?

## Data
- Links from study 40 (research/data/supplier/links.csv.gz, after amendment 1).
- Point-in-time quarterly revenue and cost of revenue (fund_q.csv.gz).

## Measures
- **Customer purchases proxy:** year-on-year growth in the customer's cost of revenue. The secondary proxy is revenue growth. Inventory change is not in the saved table.
- **Normalisation:** as in study 40. Growth minus the median of the company's 2-digit SIC industry in the same calendar quarter, winsorised 1-99% each quarter.
- **Pairs:** supplier × customer quarter, with the link known before the customer's filing and the supplier's quarter end within ±45 days.
- **Regression:** supplier excess revenue growth on (customer excess cost growth × share), with calendar-quarter fixed effects and errors clustered by supplier. Run 2010-2018 and 2019-, plus the raw (unnormalised) version.
- **Business lost in dollars:** the implied supplier revenue change from the customer = coefficient × share × customer growth × supplier revenue. Reported for the worst decile of customer cuts.
- **Window:** the share of pairs where the customer's filing is public before the supplier's, and the median lead in days.
- **Lost customers:** a link present in year y and absent in y + 1, while the supplier still filed a 10-K. Report the supplier's excess revenue growth over the next four quarters against suppliers that kept the customer. Extraction misses make this noisy, and that is stated.

## Reading
- A link "holds" if the coefficient is > 0 with t ≥ 2 in both periods.
- "Proportional" if 1 lies inside the 95% interval.
- If it holds and the customer usually reports first, the next step is a pre-registered price test of the window. That test would be the fundamentals version of Cohen & Frazzini (2008), which is published, so the crowding clock applies.
