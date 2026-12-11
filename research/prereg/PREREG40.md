# PREREG40 — Customers stretching payables: short their dependent suppliers

Written 2026-12-11. No supplier or customer returns have been looked at. Only the data schemas have been checked (research/out/probe_supplier_data*.md).

## Idea
A treasury under pressure pays its suppliers later. This shows up as a rise in its days payable outstanding (DPO) in its 10-Q or 10-K. Suppliers that depend on that customer feel it as higher receivables and weaker cash, but only report this in their own later filing. Investors read the customer's filing and may not trace it through to the supplier.

## Data (all public)
- **Customer–supplier links:** supplier 10-K text (PleIAs/SEC, 1993-2024; used here for 2009-2024). These are the major-customer disclosures, e.g. "Sales to X accounted for 22% of net sales". Customer names are matched to SEC filer names (ZipLime filings table).
  - The link is known from the supplier's 10-K filing date (ZipLime) and lasts until the next 10-K, or at most 15 months.
- **Fundamentals:** ZipLime/company-fundamentals, as first reported (point in time), 2009 to 2026. Uses quarterly revenue, cost of revenue, accounts payable and accounts receivable, filing dates and times, and SIC codes.
- **Prices:** Yahoo daily. Tickers come from FinzData and Tallyfold, current listings only, so suppliers that have since been delisted are lost. That loses the biggest short winners, so it is a bias against the strategy. The count lost is reported.
- **Factors:** Ken French daily 5 factors plus momentum, and the daily 12-industry portfolios with their SIC definitions.

## Definitions
- DPO = accounts payable ÷ quarterly cost of revenue × 91. If cost of revenue is missing, use revenue minus gross profit.
- DSO = accounts receivable ÷ quarterly revenue × 91.
- Values are as first filed for each company and quarter.
- **Normalising for economic factors.** For each company-quarter:
  - take the year-on-year change in DPO (or DSO), to remove seasonality;
  - subtract the median year-on-year change of all companies in the same 2-digit SIC industry with a quarter end in the same calendar quarter. This removes the economy-wide cycle, rate cycles, COVID, and industry-wide shifts. If an industry has fewer than 5 companies that quarter, use 1-digit SIC; failing that, all companies.
  - The result is the *excess* stretch. It is winsorised at the 1st and 99th percentile each quarter.
- **Stretch event:** a customer filing whose excess ΔDPO is in the top decile of all companies filing that calendar quarter and at least +5 days. The customer must be named, at ≥ 10% of revenue, in a dependent supplier's latest 10-K filed before the customer's filing.
- **Placebo events:** customers in the bottom decile and at most −5 days (paying faster).

## Gate 1 — links
Report:
- the number of supplier-customer links, suppliers, customers and events;
- the median disclosed share;
- the share of links with a ticker for the supplier.
Gate 1 fails if there are fewer than 200 stretch events with priced suppliers.

## Gate 2 — business link (does the customer's stretch reach the supplier's receivables?)
- Unit: supplier × customer pair, matched on the calendar quarter (the supplier's quarter end within ±45 days of the customer's).
- y = the supplier's excess ΔDSO.
- x = the customer's excess ΔDPO × disclosed share.
- Controls:
  - the supplier's excess year-on-year revenue growth;
  - the supplier's excess ΔDSO one quarter earlier;
  - calendar-quarter fixed effects.
- Standard errors clustered by supplier.
- **Pass:** coefficient on x > 0 with t ≥ 2 on 2010-2018, and the same sign on 2019 onward.
- Also report how often the supplier files after the customer, and the median gap in days.

## Gate 3 — price (held-out years decide)
- **Entry:** close of the first trading day after the customer's filing becomes public. A filing accepted after 16:00 New York time counts from the next trading day. This is a one-day skip.
- **Exit:** close of the trading day after the supplier's first filing following entry, capped at 63 trading days.
- **Abnormal return:** supplier daily return minus a fitted model. The model regresses on Mkt-RF, SMB, HML, RMW, CMA, Mom, the supplier's French 12-industry return minus the risk-free rate, and the customer's own daily return. It is estimated on trading days −280 to −30 before entry, with at least 120 days.
  - Controlling for the customer's own return removes the published customer-momentum channel.
  - The position is a short in the supplier, hedged with the fitted factor exposure.
- **Calendar-time portfolio:** equal weight across open positions each day.
  - Costs: 30 bps each way on the stock, 4 bps round trip on the hedge, and borrow at 3% a year.
- Also, across events: a regression of cumulative abnormal return on the excess ΔDPO, the customer's return over the prior 21 days, and the supplier's return over the prior 21 days. This separates the stretch signal from momentum.
- **Placebos:**
  - the bottom-decile (paying faster) customers;
  - the same stretch suppliers with entry moved 126 trading days later.
  Neither should earn.

### Periods and decision
- Screen: events with entry dates in 2010-2018. Hold-out: 2019 to latest. The hold-out is opened once.
- On the hold-out, the decision standard in DECISIONS.md applies: Sharpe = Newey-West t / √years of the calendar-time net daily returns. This gives CONTINUE, UNDETERMINED or REJECT.
- A screen t below 2 is reported as a fail, but the hold-out is still reported. This keeps the false-rejection cost low.
- If gate 2 fails, the price test is still reported, labelled as having no business-link support.

## Not allowed
No client data of any kind. Only public filings and prices.

## Amendment 1 (2026-12-11, after reading gate 1's sample of extracted links, before any fundamentals or returns were analysed)
A hand check of 25 random links found about a third wrong. Most came from generic company names ("Service Corp International" matching "Service provider revenue…", "City Holding", the former name "New York & Co") or from non-customer sentences (acquisitions, revenue-sharing agreements, segment notes, "top ten customers"). The extractor now:
- blocks generic words, US states, cities and countries as one-word names;
- requires a reporting verb ("accounted for", "represented", …) between the customer name and the percentage;
- skips sentences about acquisitions, subsidiaries, segments, royalties or top-N customer groups;
- ignores "less than X%";
- matches ".com" names (Amazon).
The gate 1 check is repeated on a fresh random sample of 25. No other rule changes.

Gate 1 recheck (2026-12-11): a fresh random sample of 25 links has 21 correct customer–supplier pairs (84%). The shares are wrong in about 5 of them, mostly where a group total was attributed to one named customer. This is accepted as is, with no further tuning.
