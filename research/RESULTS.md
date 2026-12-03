# Real-data test results (3 Dec 2026)

Data: public GitHub mirrors. S&P 500 members 2013-02 to 2018-02 (477 stocks), DJIA 2006-2017 (31 stocks), VIX daily.
Run: `python research/real_data_tests.py <sp500_csv> <djia_csv> <vix_csv>`. Pass marks were fixed before running.

| Test | Result | Verdict |
|---|---|---|
| T1 Snap-back return rises with VIX, S&P 2013-18 | slope t = -0.57 | FAIL |
| T1 Snap-back return rises with VIX, DJIA 2006-17 | slope t = 1.84 after data fixes (was 2.20); 7.7 bps/day when VIX >= 20, almost all from 2008-09 | FAIL (narrowly; right direction, not robust) |
| T2 Fading 3-sigma moves, next-open entry | No fade. Large moves kept going: DJIA drops fell a further 14 bps next day (t = -2.2) | FAIL |
| T2 Fade stronger on stressed days | Not significant in either panel | FAIL |
| T3 Direction model vs majority baseline (120 stocks, unseen days) | lift -0.57 pts | FAIL |
| T4 Placebo: same model on time-shuffled prices | lift +0.06 pts, t = 0.63 | PASS (harness does not invent edge) |
| T5 Dislocation module's reversion classifier vs base rate | lift -0.57 pts, 38% of stocks positive | FAIL |
| T6 Spread estimator on large caps | 79 bps before fix, 17 bps after; true is a few bps | FAIL (fixed ordering bug; still an upper bound) |

Not tested (no data reachable): cash-need fade, repo signals, small caps, delisted companies, borrow costs.
Limits: large caps, survivors only, no news filter.

## Review of the tests themselves (same day)

Bugs found and fixed:
- Price files are not adjusted for splits and spin-offs (DISCA 2-for-1, EBAY/PayPal, NiSource, Baxter). Mask tightened from 40% to 20% daily moves.
- DJIA file has 149 open prices outside the day's high-low range. Masked.
- Effect: the single T1 pass dropped below its pass mark. Other verdicts unchanged.

Weaknesses not yet fixed:
- T3 used one train/test split. Across three splits the lift was +0.73, +0.24 and -0.57 points: unstable, no reliable edge.
- T2 and T5 have no placebo run. T5 flags use whole-sample fitting (look-ahead) and tiny per-stock test sets.
- T2 reports 18 cells per dataset; a few |t| > 2 are expected by chance. "Moves continue" holds only for Dow calm days.
- T6 pass mark assumes true large-cap spreads of a few bps; not checked against quote data.
- The earlier synthetic spread test allowed 0.4x-2.5x error and only tested wide spreads, which is why the estimator bug got through.
- Survivors only in both datasets.

# Small-cap forced-move tests, explore set 2005-2010 (3 Dec 2026)

Rules fixed in PREREG.md before running. Data: 5,741 US stocks (survivors only), ~1,400 in the small-cap universe per day.
Returns are hedged, per 5-day trade, before ~100 bps round-trip cost.

| Hypothesis | Result | Verdict |
|---|---|---|
| H2a Buy intraday 3-sigma drops on stressed days | -29 bps, t = -0.60; median +118 but a fat left tail | FAIL |
| H2b Stress makes drop-buying better | stressed -29 vs calm -60 bps | FAIL |
| H2c Intraday drops beat gap drops | -29 vs -56 bps | PASS (both negative) |
| H3 Short intraday 3-sigma jumps | +35 bps, t = 2.31, positive in 80% of years; +11 entering a day late | FAIL (real but far below cost) |
| H1 Daily snap-back portfolio rises with VIX | +21 bps/day stressed vs +6 calm, slope t = 2.66 | PASS (info only; ~3x daily turnover makes it untradable) |
| X1 (exploratory) Weekly snap-back, buy worst 10% on stressed days | +53 bps per trade, t = 2.11, positive every year, +41 a day late | Below cost |

Nothing met its pass mark, so nothing was promoted to the validate set. Validate (2011-14) and vault (2015-17) remain unopened.

# Cost check by liquidity band, explore set 2005-2010 (3 Dec 2026, exploratory)

Weekly snap-back: buy the worst tenth by prior 5-day move on stressed days (VIX >= 25), enter next open, hold 5 days, hedged within band. bps per trade.

| Daily $ volume | Spread estimate | Gross | t | One day late | Calm days |
|---|---|---|---|---|---|
| $0.5-2M | 109 | +71 | 2.82 | +52 | +16 |
| $2-5M | 67 | +28 | 1.05 | +20 | -6 |
| $5-20M | 23 | +35 | 1.28 | +28 | +4 |
| $20-100M | below estimator resolution | +83 | 2.89 | +62 | -9 |
| $100M+ | 8 | +116 | 3.39 | +88 | -6 |

Liquid names ($20M+ a day) combined: +94 bps, t = 3.13. By year: 2007 +142, 2008 +151, 2009 +61, 2010 +44. Excluding 2008: +66, t = 2.60.
Individual trades: 52% win rate, median +32 bps, worst 1% of trades -24%.

Caveats: survivors-only data. If 1.2% of these trades were really companies that died (-80%) and are missing, the edge is zero; 2008 makes that plausible.
Exploratory, not a result. Validate and vault unopened.

# Kill-tests on the liquid snap-back, explore set 2005-2010 (3 Dec 2026, exploratory)

Rule: stocks trading $20M+ a day; buy the worst tenth by prior 5-day hedged move when VIX >= 25; next open in, close out after 5 days; hedged vs the universe. Code: `liquid_snapback.py`, `liquid_gradient.py`.

| Test | Result | Reading |
|---|---|---|
| Base (reproduced) | +95 bps, t = 3.13, 390 days; one day late +68 | as before |
| K1 Random names, same days | 0 bps, 95% range -8 to +7 | selection matters, not just the days |
| K2 Stress calendar shifted in time | null +18 bps, 95% range -6 to +52; real beats all 2,000 shifts | stress timing matters |
| K3 Planted +50 bps | recovered +56 | harness measures correctly |
| K4 Market-rebound check | losers carry 0.40 extra beta; +223 bps when the market rose over the hold, -70 when it fell | partly a geared bet on the rebound |
| K5 Survivorship | zero edge if 1.2% of trades were missing companies that lost 80% | unresolved |
| K6 One number per week | +86 bps, t = 3.57, 69% of 105 weeks positive | not a clustering artefact |
| VIX gradient | <20: ~0; 20-25: -29 (t = -2.4); 25-30: +62; 30-40: +78; 40+: +152 | switches on only above 25 |
| Beta-matched hedge, VIX >= 25 | +65 bps, t = 2.67; by year 2007 +115, 2008 +144, 2009 +24, 2010 -5 | after a proper hedge the edge is 2007-08 only |

Power of the unseen sets (VIX calendar only, no returns read): validate has 101 stressed days, 96 of them in 2011, and can detect about 120 bps at t = 2. Vault has 27 days.
The beta-matched edge outside 2007-08 is 0-25 bps. Validate cannot confirm or kill an effect that size, so it was NOT run. Validate and vault remain unopened.

Verdict: real in the 2007-08 crisis, largely market rebound after that. Not a strategy yet.

# Fresh-data tests, 2018 to Dec 2026 (3 Dec 2026, pre-registered in PREREG2.md, run once on GitHub Actions)

591 of 708 past and present S&P 500 members downloaded; 117 unavailable (survivorship hole, flatters buying losers). Full table: `out/funding_results.md`.

| Hypothesis | Result | Verdict |
|---|---|---|
| L1 Liquid snap-back on VIX >= 25 days, properly hedged | +46 bps, t = 1.68 (needed 2.0); one day late +33; 2020 +72, 2021 +15, 2022 +12, 2025 +64, 2026 +159 | FAIL (on significance) |
| F1a Funding stress as a trigger when VIX < 25 | +1 bps, t = 0.07 | FAIL |
| F1b Funding stress adds to VIX stress | only 18 such days (needed 20) | FAIL (untestable) |
| F2 Quarter-end window (info) | +26 vs +12 bps on other days, t = 1.21 | nothing |

Reading: the snap-back has the right sign in every year with enough stressed days, on data it had never seen, but it did not clear the bar set in advance, and the missing 117 tickers bias it upward. Per PREREG2 it is closed as a stand-alone strategy.
The funding-stress trigger, as defined, carries no information for this trade.
The first run failed before fetching data (FRED unreachable from the runner); Amendment 1 changed sources only.
