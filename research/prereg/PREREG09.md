# Pre-registration 9: banks and smaller companies (written 4 Dec 2026, before any of this data was read)

## Data
- Filings: every company in the SEC bulk file (companyfacts.zip) that has a ticker in the SEC list and a US-GAAP balance sheet. Point-in-time by filing date, as PREREG6.
- Prices: Yahoo, for those tickers.
- Serious limit: only companies still listed today are included. Failed and acquired companies are missing (for banks that includes the 2023 failures). Smaller companies disappear far more often than large ones, so this hole is much bigger than in the S&P 500 tests. Effects: strategies that buy weak or cheap companies are flattered; strategies that short fragile ones are understated.
- Because of that, a pass here is provisional until repeated on data that includes delisted companies. A fail is a fail.

## Set B: banks (25 strategies, `battery_broad.py`)
Bank = deposits at least half of assets (median over time). Universe: price >= $2, $0.5M+ traded a day, 250+ days history.
Signals: share of non-interest deposits, cost of deposits and its change, wholesale funding, loans to deposits, capital, unrealised bond losses (AOCI / equity), held-to-maturity share, deposit growth, time-deposit share, net interest margin and change, provisions, return on assets, cost-to-income, cash, deposit funding share, a five-part fragile-funding composite (alone, only while rates rise, only in stressed markets), low deposit cost while rates rise, tangible book to price, earnings yield, cheap-and-soundly-funded, momentum.

## Set S: smaller companies (the 119 PREREG6 strategies, unchanged)
Universe: banks excluded, price >= $2, $1M to $20M traded a day, 250+ days history. No sector adjustment.

## Common
Monthly, top fifth long and bottom fifth short, one-day skip. Costs 30 bps each way and 2% a year borrow (three times the large-company assumption).
Screens 2012-16 and 2017-22; promoted at net alpha t >= 1.5 in both; confirm 2023-26 automatically for promoted only, pass at t >= 2.0 and 3 of 4 years positive.
Luck: about 2 of 25 and 8 of 119 clear one screen; about 0.1 and 0.5 clear both.
Items the filings do not carry for enough companies return zero and are reported as no data.
