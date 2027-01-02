# Coverage loop: what has been attempted and what hasn't (2 Jan 2027)

Code: `coverage_loop.py`. Per-entry output: `coverage_entries.csv`. Power check: `power_cz.csv`.

## What was looped
**861 catalogued strategies and signals**, each mapped to one of 88 mechanism concepts, then checked against our 49 studies, the FX loop and the rates/commodities loop:

| Source | Entries | Type |
|---|---|---|
| Chen & Zimmermann, Open Source Asset Pricing | 331 | stock signals, with the original paper's t and sample |
| Hou, Xue & Zhang anomalies (Jensen-Kelly-Pedersen file) | 255 | stock anomalies |
| Kakushadze & Serur, *151 Trading Strategies* (contents) | 175 | all asset classes. Springer retracted the English edition in 2018; used only as a list of ideas |
| Quantpedia, free list | 82 | practitioner; the 900+ premium list is paywalled |
| Goyal & Welch (2008) predictors | 18 | index timing. The 29 newer Goyal-Welch-Zafirov variables are not included |

Matching was refined over five passes. Unmatched entries fell from 20 to 0, and the misfile rate in random checks fell from 17% (12 of 70) to about 3% (3–4 of 120). Remaining misfiles sit between neighbouring concepts that share a status.

## Coverage
| Status | Entries | Share |
|---|---|---|
| Tested, strong (survivorship-free data, a real hold-out) | 306 | 36% |
| Tested, weak (survivors-only or S&P 500 only, short windows, t ≥ 1.5 screens) | 273 | 32% |
| Untested, data already in hand | 20 | 2% |
| Untested, free public data | 108 | 13% |
| Untested, paid data | 65 | 8% |
| Out of scope (option payoff shapes, allocation constructions, distressed-debt workouts, tax arbitrage, items that are not investing) | 89 | 10% |

**Caveat: this is coverage by concept, not by variant.**
- "Strong" mostly means the *canonical* version was tested on French factor data after publication (study 37). For example, 40 investment variants count as covered because the investment factor was tested.
- We ran about 296 named equity tests (batteries 03/04/06/09 and study 37) against 586 academic signals.
- "Weak" results are not rejections: under DECISIONS.md they are UNDETERMINED at best.

## Power check (rule 4)
- 186 Chen-Zimmermann predictors report a t-statistic and sample length. Paper Sharpe ≈ t ÷ √years; median 0.76.
- After post-publication decay:
  - McLean-Pontiff (−58%): median 0.32;
  - our study 37 (−74%): median 0.20.
- Years needed for t = 3 on a standalone long-short: median 89 (McLean-Pontiff) or 233 (our decay).
- Only 18% (or 4%) need 35 years or fewer.

**Consequence:** single published anomalies mostly cannot be confirmed or rejected with any dataset that exists, CRSP included. The only concepts with a median under about 50 years are:
- earnings-announcement effects, about 10;
- short-term reversal, about 18 (already REJECT at costs);
- composites, about 34;
- lead-lag, about 40;
- analyst signals, about 44.

Breadth (combining signals) is the only way to raise the Sharpe into a testable range.

## Untested, and passing both access and power
1. **Treasury curve: carry, roll-down, steepeners and flatteners, butterflies** (10 entries).
   - Daily Treasury yields are public.
   - Published carry Sharpe within each asset class is 0.5–0.9 (Koijen, Moskowitz, Pedersen & Vrugt 2018; fixed income 0.47–0.82 in their slides). That is for global bonds across countries; a US-only curve version is narrower.
   - 35 years of yields give t ≈ 3 at Sharpe 0.5.
   - No fixed-income curve strategy has been tested in this project, despite the treasury focus.
2. **Volatility risk premium and the VIX futures term structure** (12 entries).
   - CBOE publishes VIX and VIX-futures settlements from 2004, about 22 years.
   - Needs a skew-aware evaluation, because Sharpe hides crash risk.
   - A well-known insurance premium, not an inefficiency.
3. **Earnings-announcement premium with a survivor-vs-survivor design** (7 entries).
   - The event dates are in hand (8-K item 2.02).
   - Survivorship bias mostly cancels when announcers are compared with non-announcers among the same surviving firms over the same few days.
   - The highest-power stock concept (about 10 years).
4. **Pre-FOMC drift.**
   - Data in hand.
   - With 8 meetings a year it can only rule out large effects.
5. **FX carry.**
   - Needs short-rate differentials: the FRED key, or OECD rates.

**Free but failing the power check:** industry momentum (about 78 post-publication years), distress scores (about 90), 13F holdings (about 65), other firm traits (over 400).

**Paid:** analyst data (34 entries), option-implied signals (10), credit and swap relative value (12), commodity curves (4).

## Ours, not in any catalogue
Treasury and flow studies:
- rand coupon and dividend flows (15–18);
- auction dealer share and balance-sheet scarcity (21, 22);
- refinancing wall (27–30);
- customer payables stretch into suppliers (40–42);
- CFO writing style (44);
- distress cascades (46);
- filing aggregates (48, 49);
- human drives (43).

None produced a tradeable edge.

## Library corrections made
The statuses of F15, F16, F17, F18, C01, M01, H01 and H03 in `research/library/catalogue.csv` were stale:
- F15, F16 and F18 were tested in batteries but listed as "not tested";
- C01, M01, H01 and H03 are now re-graded per the 30 Dec amendment.
