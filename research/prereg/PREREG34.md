# Pre-registration 34: what the headlines say (written 8 Dec 2026, before running)

## Why
PREREG33 showed that whether a sharp move has news tells nothing about what follows. This tests the content of the news.

## Data
Same as PREREG33: FNSPID headlines, past and present S&P 500 members, 2010-2019, Yahoo prices. An event is a company-day with a headline of the given type and none of that type in the previous five trading days. Outcome: return beyond the average member from the next open, over 5 and 20 trading days.

## Headline types (keyword rules fixed in research/headline_types.py before running)
General: earnings, guidance, analyst rating, deal, legal or regulatory, management change.
Treasury and financing: payout raised (dividend increase or buyback), payout cut, debt raised or refinanced, shares or convertibles issued, credit rating cut, credit rating raised, finance chief leaving.
Tone: the original design's VADER score of the day's headlines, used when clearly positive or negative (average beyond +/-0.3).

## Tests
A. Under-reaction by type: for each type, does the share keep moving over the next five days in the direction it moved on the news day? Luck check across types (10% false-discovery rate).
B. Treasury hypotheses, direction set by content, not by the price: payout cut (down), shares issued (down), rating cut (down), finance chief leaving (down), payout raised (up), rating raised (up). Pass for a hypothesis: drift in the predicted direction with t at or above 2.0 at 5 or 20 days, the same sign in 2010-14 and 2015-19, and surviving a luck check across the six.
C. Tone: drift over five days in the direction of the tone, t at or above 2.0.
Any pass is then run as a day-by-day portfolio after 10 bps costs and judged by research/DECISIONS.md.

## Limits stated now
- Keyword rules on 60-character headlines are crude: some headlines will be mis-typed, which weakens any true effect.
- Date-only items may be assigned a day late or early.
- 20 tries (13 types, 6 signed hypotheses, tone).
