# Pre-registration 21: auction rebound conditioned on dealer share (written 7 Dec 2026, before running)

## Idea
Flow plus information. PREREG20 found bonds recover in the five days after an auction (narrow fail overall). If dealers are left holding an unusually large share, they have more to sell on, so the dip should be deeper and the recovery bigger. The share is published minutes after the auction, before the close we trade at.

## Data
Same auctions and ETFs as PREREG20 (10-year with IEF, 30-year with TLT), plus from the same Treasury data: amounts accepted from primary dealers, direct bidders and indirect bidders.
Dealer share = primary dealers / (primary dealers + direct + indirect). Auctions without these figures are left out.

## Rule (one condition, fixed)
- High-share auction: dealer share above the median of the previous 12 auctions of the same maturity (needs at least 6).
- Trade: long the ETF from the close of auction day for five trading days.
- Measured against normal drift: minus the ETF's average five-day return over the previous 250 trading days. Costs 4 bps a trade.
- Auctions of the same group in the same week are averaged.

## Pass marks
- Screen (to 2017): (a) high-share auctions earn a positive drift-adjusted net return with t >= 2.0, and (b) high-share beats low-share with t >= 1.5.
- Confirm (2018 on, opened only on a screen pass, once): (a) with t >= 1.5 and (b) high above low.
- Information: unconditional drift-adjusted rebound; 30-year alone.
- 2 tries. This adds one condition after a near miss; no further conditions will be added to this idea.
