# Pre-registration 20: Treasury auction cycle (written 7 Dec 2026, before running)

## Idea
Dealers must absorb each new Treasury issue, so they sell or hedge beforehand and the pressure eases once the auction clears. Yields should rise (prices fall) into an auction and fall back after it. Dated, forced and one-directional. Published; the question is whether it still pays in ETFs.

## Data
- Auction dates: US Treasury Fiscal Data, auctions_query. Nominal 10-year and 30-year auctions including reopenings (original term 10-Year or 30-Year; inflation-linked and floating-rate left out).
- Prices: Yahoo adjusted closes. IEF for 10-year auctions, TLT for 30-year.
- Screen: auctions 2003 to 2017 (prices cut at 31 Dec 2017 first). Confirm: 2018 to the run date, opened only on a screen pass.

## Rule (one specification)
For each auction on day D: short the ETF from the close five trading days before D to the close of the day before D; then hold it long from the close of D for five trading days.
Equal days long and short, so the bond market's general drift cancels. One result per auction: before-leg plus after-leg.
Auctions in the same calendar week (10-year and 30-year usually are) are averaged into one observation.
Costs: 2 bps each way per trade (8 bps an auction) and 0.5% a year on the short.

## Controls and information
- Placebo: the same pair of trades moved ten trading days earlier.
- Each leg alone, and each maturity alone, before costs.

## Pass marks
- Screen: net mean per auction week positive with t >= 2.0, positive in at least 60% of years, placebo t < 1.0.
- Confirm: net mean positive with t >= 1.5.
- 3 tries.
