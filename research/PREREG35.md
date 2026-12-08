# Pre-registration 35: the headline tests on smaller companies (written 8 Dec 2026, before running)

## Why
PREREG33-34 found that, for S&P 500 members, news presence, news type, treasury content and tone are all in the price by the close. The case for text rests on "investors have not noticed", which is most plausible where few people are watching. This repeats the same tests on companies outside the index.

## Companies
Every ticker in the FNSPID headline file with at least 50 headlines in 2010-2019 and prices on Yahoo. A company-day counts only if the company is not an S&P 500 member that day, its price was at least $2 the day before, and its median daily trading over the previous 60 days was at least $500,000.
Known bias, stated now: Yahoo lacks most companies that have since delisted, so failures are under-represented. For 5- and 20-day event returns this matters less than for long holds, but it flatters "buy" signals and hurts "sell" signals.

## Tests (rules exactly as PREREG33 and PREREG34; same keyword rules in research/headline_types.py)
A. News presence (PREREG33 test A): continuation after sharp moves, with news minus without. Pass: positive, t at or above 2.0, positive in both 2010-14 and 2015-19.
B. Types (PREREG34 test A): luck check across 13 types.
C. Treasury hypotheses (PREREG34 test B): six signed hypotheses, same pass rule.
D. Tone (PREREG34 test C): t at or above 2.0.
Portfolios for anything that passes, and for the four PREREG33/34 portfolios for comparison, after 30 bps each way (smaller companies cost more to trade), also shown at 10 bps. Judged by research/DECISIONS.md.

## Placebo
News flags shuffled in time within each company, for test A.

21 tries.

## Amendment 1 (8 Dec 2026): first run incomplete, rerun with the same rules
The first run obtained prices for only 670 of 5,356 tickers (13%). The log shows 43 rate-limit refusals from Yahoo, so most were lost to the data source refusing requests, not to delisting, and the 670 are not a fair sample. Its results are kept in the history but not used. The price download now goes in small batches with pauses and two slower retry passes. Nothing else changes. The rerun is the test.
Amendment 1b: the slowed download was on course to exceed the job's time limit (about 3.5 hours estimated), so it was cancelled before producing any output. It now retries only tickers that Yahoo refused for rate limiting, and stops fetching after 100 minutes. Rules unchanged.
