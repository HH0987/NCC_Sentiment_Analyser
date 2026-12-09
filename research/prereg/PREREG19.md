# Pre-registration 19: dividend dates in single stocks (written 7 Dec 2026, before running)

## Idea
A dividend is a dated cash flow per stock. Funds that want the payment buy before the ex-dividend date; reinvestment follows. The flow is small against the market but can be large against one stock's daily trading, so price pressure should show in the days before the ex-date and reverse after.

## Data
Yahoo prices and dividends for past and present S&P 500 members (point-in-time membership, from mid-2009). A stock counts while it is a member and above $5. Single payments yielding over 5% are left out as specials.
- Screen: 2010 to 2017 (data cut at 31 Dec 2017 before anything is computed). Confirm: 2018 to the run date, opened only on a screen pass.
- The ex-date is announced weeks ahead, so entering six days before it is realistic for regular dividends; the test uses actual ex-dates.

## Rule (one specification)
- H1 (primary): buy at the close six trading days before the ex-date, sell at the close of the last day before it (five days held, no dividend received). Equal weight across all stocks in their window, hedged with the equal-weight member average. Days with fewer than five stocks in a window are flat.
- Costs: 10 bps each way on every stock trade.

## Controls and information
- Placebo: the same five-day trade 30 trading days earlier, when no dividend is due.
- After the date (information): short from the ex-date for five days.
- Size check (information): run-up by dividend yield (thirds). The flow story predicts a bigger run-up for bigger dividends.

## Pass marks
- Screen: net daily return positive with t >= 2.0, positive in at least 60% of years, placebo t < 1.0.
- Confirm: net positive with t >= 1.5.
- The run-up before ex-dates is published. With about 20 bps of costs per five-day trade, the gross effect must be large to pass; the gross figure is reported either way.
- 4 tries.
