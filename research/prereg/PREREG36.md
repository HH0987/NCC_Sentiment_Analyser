# Pre-registration 36: payout raised in smaller companies, 20-day hold, on unseen years (written 8 Dec 2026, before running)

## Source of the idea
PREREG35 (2010-2019): after a headline that a company outside the S&P 500 raised its dividend or announced a buyback, the share drifted +28 bps over 5 days (t 3.50) and +44 bps over 20 days (t 2.71), positive in both halves of the decade. The 5-day portfolio broke even only at about 11 bps a trade. A 20-day hold trades a quarter as often. The 20-day choice was made after seeing those results, so it is tested only on data not yet used.

## Data (not used for this idea before)
- Headlines dated 1 January 2020 onward from both FNSPID news files (the headline file, which runs to mid-2020, and the larger file, which runs to late 2023), combined; the same ticker, day and headline counted once.
- Prices: Yahoo, same download method as PREREG35.

## Rule
- Event: a headline matching the "payout raised" rule in research/headline_types.py (unchanged), for a company with no such headline in the previous five trading days. Timing as before: a timed item before the 16:00 New York close counts for that day, after it for the next; date-only items count for their date.
- Eligible: not an S&P 500 member that day, price at least $2 the day before, median daily trading over the previous 60 days at least $500,000.
- Buy at the next day's open; sell at the close 20 trading days after the event.

## Tests
1. Statistical: average return beyond the equal-weighted eligible average, open of day 1 to close of day 20. Pass: positive with t at or above 1.5 (events averaged by day, allowing for the 20-day overlap).
2. Profit: a book holding every open position in equal weight, each at most 10% of capital, measured beyond the eligible average, after 30 bps each way (primary) and 10 bps. Judged by research/DECISIONS.md. Break-even cost reported. Also shown: return against the Russell 2000 ETF (IWM), which is what a real hedge would use.

## Reading
- Both pass: the effect holds on fresh data and survives costs; next is a forward log.
- 1 passes, 2 does not: real but not tradable at our costs; the idea stops.
- 1 fails: the 2010-2019 result does not carry forward; the idea stops.
- Survivors-only bias is smaller in recent years but still flatters a buy signal.
- 1 try.

## Power, stated before running
A synthetic check with a planted +76 bps drift and about 660 events recovered +63 bps at t 1.46, so with the likely 1,000-2,000 real events, a true effect the size of 2010-2019's (+44 bps) could easily miss t 1.5. So the statistical result is also reported with its 90% range: if it misses t 1.5 but the range still includes +44 bps, it is recorded as UNDETERMINED (not enough data), not as a rejection, in line with research/DECISIONS.md. It is rejected only if the range excludes +44 bps.

## Amendment 1 (before any returns were computed)
The first run failed at the price download: a timer variable in the shared download function had the same name as the download's start date, so every request was sent with the current time as its start. The news reading had finished (4,468 payout-raised headlines, 2020 to December 2023); no prices or returns were computed. Variable renamed; rerun with rules unchanged.
