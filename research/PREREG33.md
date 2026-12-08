# Pre-registration 33: the dislocation test with a real news archive (written 8 Dec 2026, before running)

## Chain (the README's dislocation detector)
1. If a share moves sharply against the market, something happened: either information arrived or someone needed to trade.
2. If there is a news item for that company that day, it was probably information; if there is none, it was probably a trade that needed liquidity.
3. Information is absorbed slowly, so a move with news tends to continue; a liquidity move is temporary, so a move without news tends to reverse.
4. Then: follow sharp moves that have news, fade sharp moves that have none, for five trading days.
5. Unwind after five days either way.

## Data (none of it seen before)
- News: FNSPID headline file, 2010-2019. A timed item counts for the trading day whose close (16:00 New York) it precedes; a date-only item counts for its date. Weekend items count for the next trading day.
- Prices: Yahoo, past and present S&P 500 members, price at least $5, member at the time.
- A company counts only while it is covered: at least 20 news days in the previous 250 trading days, so that "no news" means something.

## Definitions
- Sharp move: the day's return beyond the average member is at least 2.5 times its own usual daily size (60 days, lagged).
- With news: at least one item for that company counted for that day. Without: none.
- Position opened at the next day's open, closed at the fifth day's close, measured beyond the average member.

## Tests
A. Does the text add information? Continuation (the next five days' return in the direction of the move) for moves with news minus moves without. Pass: positive with t at or above 2.0 over 2010-2019 (averaged by day, allowing for overlap) and positive in both 2010-14 and 2015-19.
B. Is it profitable? Two portfolios held day by day, each position at most 20% of capital: fade no-news moves; follow news moves. After 10 bps each way. Judged by research/DECISIONS.md. Shown also at 3 bps.
C. Placebo: news flags shuffled in time within each company. The difference in A should vanish.

## Information only
By direction of the move; timed against date-only items; one-day horizon; thresholds of 2 and 3; events per day.

## Notes
- The archive draws on a few news sites, so "no news" is imperfect; that should shrink any true difference.
- The basic effect is published. This is the baseline for the text work, not the edge.
- 2 tries (A and B).
