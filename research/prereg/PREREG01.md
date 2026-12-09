# Pre-registration: small-cap forced-move tests

Written and committed on 3 Dec 2026 **before** any of these tests were run.

## Data
Kaggle "Huge Stock Market Dataset" (GitHub mirror): 5,741 US stocks, daily OHLCV, split/dividend adjusted,
mid-2004 to Nov 2017. VIX daily. No filings, no news, no borrow costs.

**Known bias:** every stock in the file was still listed in Nov 2017. Companies that died earlier are missing.
This flatters "buy the drop" results, most in the early years and least near 2017.

## Three-way split
- Explore: 2005-01-01 to 2010-12-31. Anything may be tried here; nothing here counts as a result.
- Validate: 2011-01-01 to 2014-12-31. One run of the primary rule below. No changes after seeing it.
- Vault: 2015-01-01 to 2017-11-10. Not opened until one strategy has passed validation.

## Universe (decided each day from past data only)
Close >= $2; median dollar volume over the prior 60 days between $0.5M and $20M; at least 250 days of history.

## Definitions
- Adjusted return: stock return minus the equal-weight universe return that day.
- Usual size: standard deviation of adjusted return over the prior 60 days.
- Drop: adjusted return <= -3 x usual size and raw return <= -5%. Jump: the mirror image.
- Intraday move (stand-in for "no overnight news"): the overnight gap is less than 30% of the day's move.
- Stressed day: VIX close >= 25.
- Trade: enter at the next day's open, exit at the close 5 trading days after the event,
  measured against the universe return over the same window (i.e. hedged).
- Cost budget for these names: 100 bps round trip. Borrow cost on shorts is extra and unknown.

## Hypotheses and pass marks (gross returns)
- **H2a** Buying intraday drops on stressed days earns >= 150 bps, t >= 2.5 (one observation per event day,
  Newey-West), and is positive in at least 60% of years that have >= 20 events.
- **H2b** Stress matters: H2a's mean beats the same trade on calm days by >= 75 bps.
- **H2c** The no-news stand-in matters: intraday drops beat gap drops on stressed days.
- **H3** Shorting intraday jumps (all days) earns >= 150 bps, t >= 2.5, positive in >= 60% of years.
- **H1** (information only) Daily small-cap snap-back portfolio: return rises with the VIX, slope t > 2.

## Robustness, run on the explore set only
Neighbour settings (size 2.5/3/3.5, hold 3/5/10 days, VIX 20/25/30), entering one day late,
dropping the best year, and the smallest effect the test could have detected.

## Log
Every run is appended to `research/attempts.csv`.
