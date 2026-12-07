# Pre-registration 26: every filing figure against the next month's return (written before running)

## Question
Which figures in company filings, if any, are correlated with what the share price does next? Every tagged figure, not just the 112 fields used so far.

## Data
- All US-GAAP figures in annual reports (10-K) for the lab's S&P 500 members, from the SEC file: one value per company, figure and year, dated by when it was first filed.
- A figure is included if at least 150 companies report it since 2012.
- Two features per figure: its size against total assets, and its change from the year before against last year's assets.
- Known from the day after filing; dropped when more than 550 days old.

## Measure
Each month: rank companies on the feature within their sector, and correlate that with next month's return ranked within sector (starting two trading days after the month end). Average the monthly correlations; t-statistic allowing for the fact that annual figures barely change month to month.
At least 100 companies in a month for it to count, and at least 48 months in each period.

## Periods
Search 2012-2019. Hold-out 2020 to the end of the data.

## Reading (same logic as PREREG25)
1. How many features are significant in the search period after allowing for the number tested (10% false-discovery rate)?
2. Do those survive in the hold-out with the same sign?
3. Across all features, does the search-period t predict the hold-out t?
- These are correlations before any costs. A feature that passes is a lead for one written-down strategy test, not a strategy.
- Counted as one population-level look at the hold-out.

## Amendment 1 (after the first run, before reading results as findings)
The first run ranked "liabilities and equity over assets" top with t above 15. That ratio is exactly 1 for 99.9% of companies, so every company in a sector tied, and the tie value depends only on sector size, which the return ranking shares. A mechanical artefact, not a correlation. Fix: a feature is left out if fewer than half its values in a typical month are distinct. Nothing else changed.
