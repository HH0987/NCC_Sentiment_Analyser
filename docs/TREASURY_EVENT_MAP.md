# Treasury event map

What a treasury team and CFO do, in order, as a company's cash position tightens. Each step is something they do, a signal that shows in news first, and an entry that shows in filings later. The steps are the observable moves of a hidden Markov chain: the true state is liquidity health, and the steps are what we see.

The research question: given the previous filings and the news so far, which step comes next, and when?

## The playbook

| # | Step | Usually because | Seen first in news | Seen later in filings | Common next steps |
|---|---|---|---|---|---|
| 1 | Results miss, guidance cut | Cash generation falls short | "cuts outlook", "misses" | 8-K item 2.02; lower operating cash flow | 2, 3 |
| 2 | Squeeze working capital | Protect cash without borrowing | "extends payment terms", supplier complaints | Supplier-finance and factoring language; payables days up | 4, 5 |
| 3 | Cut costs | Protect margin and covenants | "job cuts", "restructuring" | 8-K item 2.05; restructuring charges | 4, 6 |
| 4 | Build the cash buffer | Ensure liquidity before it is needed | "draws on credit facility", "new term loan" | 8-K items 1.01, 2.03; revolver-draw language | 5, 6 |
| 5 | Amend or waive covenants | Headroom running out | "amends credit agreement", "in talks with lenders" | 8-K item 1.01; covenant-waiver language | 6, 7, 8 |
| 6 | Cut payouts | Keep cash, satisfy lenders | "suspends dividend", "halts buyback" | 8-K item 8.01; dividend-cut language | 7, 8 |
| 7 | Sell assets | Raise cash without new debt | "explores sale of unit" | 8-K items 1.01, 2.01 | 8 |
| 8 | Raise equity or convertibles | Repair the balance sheet | "share offering", "convertible notes" | 8-K item 3.02; prospectus filings | 9 |
| 9 | Downgrade | Agencies follow the numbers | "Moody's cuts", "S&P lowers" | Rating-downgrade language | 10, 11 |
| 10 | Strain in the finance function | Pressure, disagreement, errors | "CFO to step down", "delays filing" | 8-K items 5.02, 4.01, 4.02; late filing; material weakness | 11 |
| 11 | Distress | Obligations cannot be met | "hires restructuring advisers", "misses coupon" | Going-concern language; 8-K items 2.04, 3.01, 1.03 | Recovery or failure |

The order is typical, not fixed; recovery can come at any step.

## Tests, in order (each written down before it is run)

1. **Does the playbook order hold?** From the 8-K table, estimate how often each step follows each other step within 12 months. This is the transition table; no prices are used.
2. **Do previous filings predict the next step?** Use the last annual report's language (counts and changes from the year before) plus its numbers to predict each step in the following 12 months. The test is whether language adds to numbers alone, judged on years held out.
3. **Does news lead the filings?** Match headlines to companies and measure how long before the 8-K each step first appears in news. 8-Ks are due within four business days, so any lead must come from early signs ("in talks with lenders", "hires advisers", "explores sale").
4. **Only then, prices:** whether the market under-reacts to steps the model predicted.

## Data

| Need | Source | Status |
|---|---|---|
| 8-K items by company and date | SEC filings archive on Hugging Face | Being built (`research/data/events_8k.csv.gz`) |
| Annual-report language, 1993-2020 | Annual-report archive on Hugging Face | Being built (`research/data/tenk_language.csv.gz`) |
| Account numbers, filing dates, supplier finance | SEC company facts (bulk file) | In hand |
| Headlines, 2009-2023 | FNSPID news archive | In hand |
| Annual-report language after 2020 | Same SEC filings archive | Not yet built |
