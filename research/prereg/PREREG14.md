# Pre-registration 14: trend following across asset classes (written 6 Dec 2026, before running)

## Idea
Prices adjust slowly to news, so an asset that has risen over the past year tends to keep rising and one that has fallen tends to keep falling. One rule, applied to every asset class. Published and widely traded; the question is whether it still pays after costs in instruments we can use.

## Data
Yahoo adjusted closes (dividends included) for ten ETFs, fixed in advance:
SPY, EFA, EEM (shares); IEF, TLT, LQD (bonds); GLD, DBC (commodities); UUP (dollar); VNQ (property).
Cash rate: the 13-week Treasury bill yield (^IRX).
- Screen: to 31 Dec 2017. The script cuts the data at that date before computing anything.
- Confirm: 1 Jan 2018 to the run date. Opened only if the screen passes.

## Rule (one specification)
- At each month-end close, for each ETF with a year of history: direction = sign of its past 12-month return minus the cash return.
- Size: each position scaled to 10% yearly volatility using the past 60 days, divided equally across the live ETFs, capped at 2/N each.
- Trade at the next day's close; returns count from the day after (the usual one-day skip).
- Long and short. Returns are measured over cash. Costs: 2 bps each way, 0.5% a year on shorts.

## Control
A passive basket: the same sizing, always long. Most of these assets rose in the screen years, so trend must beat simply holding them.

## Pass marks
- Screen: return over cash positive with t >= 2.0, positive in at least 60% of years, and alpha against the passive basket positive with t >= 1.5.
- Confirm: return over cash positive with t >= 1.5 and alpha against the passive basket positive.

## Information only (counted as tries)
Long-or-cash version; 1, 3 and 6 month lookbacks. Total 5 tries.
