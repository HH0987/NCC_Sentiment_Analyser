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

# Battery of 18 published strategies, explore 2005-2010 (3 Dec 2026, PREREG3.md)

Liquid stocks ($20M+ a day). % a year; alpha is net of costs with market exposure removed. Gate: t >= 2.0 and 4 of 6 years positive.

```
STAGE explore 2005-01-01..2010-12-31  universe 716/day

strategy                              gross    net  alpha     t  beta Sh.net  yrs+  maxDD turn/d  gate  net % by year
S1 momentum 12-1                       -5.3   -6.9   -4.5 -0.48 -0.26  -0.29  3/6     -71   0.05  fail  05:+8 06:-13 07:+35 08:-16 09:-60 10:+4
S2 momentum 12-7                       +1.2   -0.8   -0.5 -0.08 -0.03  -0.05  3/6     -51   0.06  fail  05:+7 06:-10 07:+14 08:-5 09:-27 10:+17
S3 momentum, constant risk             +5.3   +3.9   +4.0  0.69 -0.01   0.29  3/6     -31   0.04  fail  05:+12 06:-10 07:+36 08:-4 09:-15 10:+4
S4 reversal 1 month                    -0.0   -4.0   -5.9 -0.82 +0.21  -0.19  3/6     -53   0.14  fail  05:+1 06:-2 07:-36 08:-3 09:+12 10:+5
S5 reversal 1 week                    +14.9   -0.4   -1.5 -0.27 +0.12  -0.02  3/6     -32   0.59  fail  05:-4 06:-8 07:-7 08:+10 09:+6 10:+2
S6 low volatility                     -15.1  -16.0   -8.3 -1.59 -0.85  -0.59  1/6     -70   0.02  fail  05:-17 06:-8 07:-17 08:+15 09:-49 10:-21
S7 betting against beta                -6.4   -7.4   -8.9 -1.26 +0.17  -0.37  1/6     -64   0.03  fail  05:-1 06:+24 07:-14 08:-45 09:-7 10:-1
S8 low specific volatility             -6.6   -9.1   -3.2 -0.70 -0.65  -0.43  1/6     -60   0.08  fail  05:+0 06:-9 07:-6 08:+12 09:-38 10:-14
S9 avoid lottery stocks (MAX)          -9.8  -12.9   -6.3 -1.34 -0.72  -0.55  1/6     -62   0.11  fail  05:-10 06:-7 07:-11 08:+2 09:-39 10:-13
S10 near 52-week high                  -9.5  -11.7   -5.7 -0.82 -0.65  -0.48  2/6     -76   0.07  fail  05:+5 06:-6 07:+33 08:-4 09:-78 10:-20
S11 high-volume premium                -1.1  -13.4  -14.2 -3.91 +0.09  -1.36  1/6     -57   0.47  fail  05:-9 06:-22 07:-16 08:+7 09:-22 10:-19
S12 drift after news-like days         +7.7   -0.6   -0.9 -0.16 +0.04  -0.04  5/6     -34   0.31  fail  05:+1 06:+0 07:+5 08:-31 09:+19 10:+3
S13 overnight winners overnight       +34.0  -60.0  -60.0 -18.74 -0.01  -8.00  0/6     -97   3.73  fail  05:-34 06:-66 07:-69 08:-51 09:-61 10:-79
S14 fade opening gap (optimistic)     +37.7  +24.6  +25.2  2.80 -0.07   1.44  3/6     -21   0.52  fail  05:+0 06:-14 07:+70 08:+89 09:-5 10:+6
M1 market overnight only               +6.7   +2.0   -0.6 -0.15 +0.28   0.15  5/6     -34   2.00  fail  05:+6 06:+7 07:+11 08:-25 09:+5 10:+7
M2 turn of the month                   +3.7   +3.4   +1.8  0.48 +0.17   0.30  5/6     -25   0.10  fail  05:+3 06:+4 07:+0 08:-16 09:+11 10:+18
M3 200-day trend filter                +4.3   +4.2   +1.8  0.37 +0.26   0.30  4/6     -32   0.04  fail  05:+8 06:+5 07:-10 08:-6 09:+25 10:+3
M4 volatility-managed market           +6.4   +6.3   +4.6  1.65 +0.19   0.69  4/6     -17   0.03  fail  05:+0 06:+13 07:+5 08:-9 09:+8 10:+22
```

0 of 18 cleared the gate. Nearest: S14 gap fade (t = 2.80 but all of it in 2007-08, and it assumes trading at the opening print) and M4 volatility-managed market (t = 1.65). Validate not opened.

# Battery, second screen on fresh data 2018-2022 (3 Dec 2026, PREREG3 amendment 1, run on GitHub Actions)

591 of 708 past and present S&P 500 members. Gate: net alpha t >= 2.0 and 3 of 5 years positive.

```
STAGE fresh_screen 2018-01-01..2022-12-31  universe 538/day

strategy                              gross    net  alpha     t  beta Sh.net  yrs+  maxDD turn/d  gate  net % by year
S1 momentum 12-1                       +3.8   +2.2   +6.5  0.67 -0.29   0.09  4/5     -44   0.04  fail  18:+11 19:+0 20:+2 21:-13 22:+12
S2 momentum 12-7                       +0.2   -1.8   +0.7  0.09 -0.17  -0.09  1/5     -48   0.06  fail  18:-0 19:-2 20:-2 21:-15 22:+11
S3 momentum, constant risk             +5.3   +4.2   +6.2  1.09 -0.13   0.32  4/5     -21   0.03  fail  18:+9 19:+4 20:+6 21:-5 22:+7
S4 reversal 1 month                    +3.0   -1.3   -5.3 -0.70 +0.27  -0.07  2/5     -34   0.15  fail  18:-2 19:+9 20:-14 21:-1 22:+2
S5 reversal 1 week                    +10.2   -6.0   -9.6 -1.16 +0.24  -0.33  1/5     -50   0.63  fail  18:-8 19:-13 20:+3 21:-10 22:-2
S6 low volatility                     -11.3  -12.1   -1.5 -0.18 -0.71  -0.45  2/5     -70   0.01  fail  18:+2 19:-9 20:-45 21:-20 22:+11
S7 betting against beta                +8.1   +7.1   +0.5  0.04 +0.44   0.21  2/5     -53   0.03  fail  18:-1 19:+32 20:-22 21:+31 22:-5
S8 low specific volatility             -7.0  -10.0   -4.6 -0.80 -0.36  -0.60  1/5     -55   0.10  fail  18:-1 19:-9 20:-35 21:-11 22:+6
S9 avoid lottery stocks (MAX)          -8.9  -12.3   -4.6 -0.71 -0.52  -0.61  1/5     -60   0.11  fail  18:-3 19:-15 20:-40 21:-16 22:+13
S10 near 52-week high                  -4.3   -6.6   +2.7  0.29 -0.62  -0.25  2/5     -60   0.07  fail  18:+1 19:-14 20:-11 21:-17 22:+7
S11 high-volume premium                +1.8  -11.3  -12.0 -3.50 +0.05  -1.36  0/5     -46   0.50  fail  18:-8 19:-8 20:-20 21:-9 22:-11
S12 drift after news-like days        -14.3  -23.3  -21.8 -3.15 -0.10  -1.55  0/5     -72   0.34  fail  18:-9 19:-19 20:-25 21:-42 22:-22
S13 overnight winners overnight        +6.8  -94.0  -95.2 -18.05 +0.08  -6.87  0/5     -99   4.00  fail  18:-97 19:-104 20:-67 21:-98 22:-103
S14 fade opening gap (optimistic)      +2.3   -8.6   -8.4 -1.70 -0.01  -0.80  1/5     -43   0.43  fail  18:-23 19:-17 20:-2 21:-11 22:+10
M1 market overnight only              +13.3   +8.2   +1.1  0.26 +0.48   0.53  4/5     -32   2.00  fail  18:+7 19:+8 20:+18 21:+21 22:-14
M2 turn of the month                   +4.1   +3.9   +1.7  0.44 +0.15   0.43  3/5     -14   0.10  fail  18:-0 19:+5 20:+10 21:+5 22:-1
M3 200-day trend filter                +8.2   +8.1   +2.8  0.57 +0.35   0.58  3/5     -22   0.03  fail  18:-3 19:+20 20:+16 21:+30 22:-21
M4 volatility-managed market           +1.5   +1.4   -1.3 -0.45 +0.18   0.19  3/5     -14   0.04  fail  18:-6 19:+7 20:+3 21:+8 22:-4
```

0 of 18 cleared the gate, so the 2023-2026 confirm period was not run and remains unseen. Validate (2011-14) and vault (2015-17) also unopened.
Across both screens (36 strategy-periods) nothing with a published price-only basis earned a reliable return after costs and a one-day delay in liquid US stocks.

# 113-strategy battery (3 Dec 2026, PREREG4.md)

Screen 1 (2005-10, local): 5 of 113 had net alpha t >= 1.5. Screen 2 (2018-22, GitHub Actions): 2 of 113. About 8 expected by luck in each.
No strategy cleared both, so nothing was promoted and the 2023-26 confirm period was not run. Full tables: out/b100_screen1.csv, out/b100_screen2.csv.

Both screens positive alpha: 21 of 113; both negative: 56; correlation of t across screens: 0.91
Largest combined t: 3.35. With 113 tries, about 3.3 is needed to rule out luck.

| Strategy | 2005-10 alpha %/yr (t) | 2018-22 alpha %/yr (t) | Combined t |
|---|---|---|---|
| D09 low price | +17.0 (4.31) | +2.8 (0.43) | 3.35 |
| G12 market: step aside on volatility spike | +5.2 (1.15) | +9.9 (2.00) | 2.23 |
| F06 market: day before a holiday | +2.5 (1.47) | +1.7 (1.30) | 1.96 |
| G14 market: up over 1 month | +6.4 (1.38) | +6.6 (1.38) | 1.96 |
| G16 market: low stock dispersion | +7.6 (1.72) | +3.2 (0.84) | 1.81 |
| G09 market: breadth improving | +2.2 (0.45) | +8.6 (2.05) | 1.77 |
| H04 momentum, off in bear markets | +6.8 (1.47) | +7.8 (0.87) | 1.65 |
| G10 market: more new highs than lows | +7.2 (1.50) | +4.4 (0.83) | 1.65 |
| A06 momentum, constant risk | +4.0 (0.69) | +6.2 (1.09) | 1.26 |
| D01 illiquid over liquid (Amihud) | +3.0 (0.85) | +4.3 (0.87) | 1.22 |
| C11 low volatility of volatility | +2.2 (0.47) | +5.6 (1.10) | 1.12 |
| F04 market: skip Mondays | +3.6 (0.71) | +3.5 (0.79) | 1.06 |

D09 low price: {'alpha': 0.17, 't': 4.311, 'alpha2': 0.028, 't2': 0.431}  E04: {'t': 2.8, 't2': -1.7}

Low price (t = 4.31 in screen 1) is a survivorship artefact: cheap stocks that survived 2008 rebounded, the ones that died are missing. It did not repeat.

# Risk-on market rule on unseen data (3 Dec 2026, PREREG5.md)

Five calm-or-rising signals averaged into one position, traded a day late. Validate (2011-14) and vault (2015-17) opened once for this.

| Period | Rule %/yr | Buy-hold %/yr | Alpha %/yr | t | Sharpe rule vs hold | Worst drawdown rule vs hold | Avg invested |
|---|---|---|---|---|---|---|---|
| 2011-14 | +5.4 | +13.4 | -1.3 | -0.47 | 0.49 vs 0.72 | -17% vs -26% | 69% |
| 2015-17 | +3.6 | +8.9 | -0.2 | -0.08 | 0.49 vs 0.60 | -13% vs -25% | 57% |
| Same positions on SPY, 2011-14 / 2015-17 | +7.9 / +5.8 | +15.4 / +11.4 | +0.3 / +1.1 | 0.12 / 0.63 | | -12% vs -19% / -7% vs -13% | |

FAIL. Alpha is not positive in every period (required), so the outcome is already decided.
The 2023-26 run was therefore not made: it could not change the verdict, and leaving it unseen keeps one clean period for the filing-based ideas.
What the rule does: it holds about 60% of the market and gets about 60% of the return and of the drawdown. That is lower risk, not edge.
Price-and-volume strategies are closed for this project. Validate and vault are now spent for market-timing ideas.

# 119 fundamental strategies (4 Dec 2026, PREREG6.md, run on a home machine from the SEC bulk file)

Universe: actual S&P 500 members with prices, 311 a day in 2012 rising to 492 in 2026 (220 of 858 past members have no Yahoo prices: survivorship hole, largest in the early years). SEC data covers 95-100% of the universe.
Screen 1 (2012-16): 11 of 119 at t >= 1.5. Screen 2 (2017-22): 10 of 119. About 8 each by luck.
Promoted (both screens): T17 profit backed by cash, OCF / (net income + D&A): +4.9%/yr (t = 2.42) and +4.0%/yr (t = 1.84).
Confirm 2023-26: +2.4%/yr, t = 0.75, 3 of 4 years positive (2023 +2, 2024 +7, 2025 -1, 2026 +2). FAIL: needed t >= 2.0.

Both screens positive: 28 of 119; both negative: 39; no data: ['T28', 'T33']; correlation of t across screens 0.17

| Strategy | 2012-16 alpha %/yr (t) | 2017-22 alpha %/yr (t) | Combined t |
|---|---|---|---|
| T17 profit backed by cash (OCF / (NI + D&A)) | +4.9 (2.42) | +4.0 (1.84) | 3.01 |
| TM6 free cash flow yield, only while bond yields rise | +3.3 (1.64) | +4.7 (1.29) | 2.07 |
| Q04 operating profit / equity | +0.9 (0.34) | +9.6 (2.59) | 2.07 |
| C07 quality + low volatility | +9.7 (1.69) | +8.0 (1.24) | 2.07 |
| T11 short cash conversion cycle | +6.3 (2.35) | +1.5 (0.44) | 1.98 |
| G03 low capex growth | +7.4 (3.00) | -1.7 (-0.63) | 1.68 |
| TM4 foreign earners with a falling dollar, against with a rising one | +0.2 (0.08) | +7.2 (2.26) | 1.65 |
| C04 free cash flow yield + buybacks | +7.1 (1.90) | +1.6 (0.31) | 1.56 |
| T34 pays real cash tax | +2.3 (0.83) | +4.1 (1.30) | 1.50 |
| Q10 high asset turnover | -0.7 (-0.24) | +7.7 (2.05) | 1.28 |
| G05 low net operating assets | +5.4 (1.28) | +2.1 (0.48) | 1.25 |
| E04 sales growth accelerating | +5.0 (1.58) | +0.7 (0.16) | 1.23 |

By family (count, mean t screen 1, mean t screen 2, share with positive combined t):
     n    t1    t2   pos
f                       
C   16  0.12  0.24  0.56
E   10 -0.77 -0.23  0.20
G   13  0.75 -0.35  0.62
Q   20 -1.05  0.66  0.60
T   40 -0.42  0.14  0.35
TM   8 -0.63  0.56  0.50
V   12 -0.11 -0.41  0.25

Full output: results_fund/.

# Sector-adjusted fundamentals, 119 strategies (4 Dec 2026, PREREG7.md, rules committed before any fundamentals result was seen)

493 of 612 tickers have a sector; the rest ranked together as Other. Screen 1: 8 of 119 at t >= 1.5. Screen 2: 5 of 119. About 8 each by luck.
Promoted: none. The 2023-26 confirm period was not run for this set.

Both screens positive: 20 of 119; both negative: 44; correlation of t across screens 0.19; correlation of combined t, raw vs sector-adjusted 0.83

| Strategy | 2012-16 alpha %/yr (t) | 2017-22 alpha %/yr (t) | Combined t | Combined t, raw version |
|---|---|---|---|---|
| TM6 free cash flow yield, only while bond yields rise | +3.1 (2.07) | +4.0 (1.24) | 2.34 | 2.07 |
| TM4 foreign earners with a falling dollar, against with a rising one | +1.2 (0.42) | +7.3 (2.64) | 2.17 | 1.65 |
| G12 low equity growth | +5.7 (2.77) | +0.8 (0.28) | 2.15 | 1.14 |
| C04 free cash flow yield + buybacks | +5.6 (2.22) | +1.3 (0.30) | 1.78 | 1.56 |
| G03 low capex growth | +4.9 (2.38) | -0.2 (-0.09) | 1.62 | 1.68 |
| G07 shrinking share count | +3.5 (1.72) | +1.5 (0.53) | 1.59 | 0.65 |
| Q12 low accruals | -0.4 (-0.20) | +4.6 (2.30) | 1.48 | 0.56 |
| T17 profit backed by cash (OCF / (NI + D&A)) | +1.1 (0.60) | +2.5 (1.40) | 1.42 | 3.01 |
| T34 pays real cash tax | +1.1 (0.52) | +3.3 (1.42) | 1.37 | 1.50 |
| Q20 operating leverage | +1.7 (0.81) | +2.7 (1.12) | 1.36 | 0.05 |

T17 sector-adjusted: +1.1 (0.60), +2.5 (1.40)

Profit backed by cash (the one raw-version promotion) roughly halves once sector is removed, so part of its raw result was a sector tilt.

# Two single hypotheses on 2023-2026 (4 Dec 2026, PREREG8.md)

| Hypothesis (sector-adjusted) | Alpha %/yr | t | Years positive | Verdict |
|---|---|---|---|---|
| Free cash flow yield, only while bond yields rise | +0.9 | 0.18 | 2 of 4 (2023 -6, 2024 +6, 2025 -3, 2026 +3) | FAIL |
| Foreign earners traded with the dollar's direction | -3.2 | -0.78 | 1 of 4 (2023 +6, 2024 -2, 2025 -9, 2026 -2) | FAIL |

Both closed. Fundamentals on large US companies have produced no strategy that survives unseen data.

# Banks and smaller companies (4 Dec 2026, PREREG9.md; survivors-only data)

Banks: 92 a day in 2012 rising to 246 in 2026 (survivors only). 25 strategies; t >= 1.5 in 0 and 1; promoted none.
Smaller companies: 654 a day in 2012 rising to about 1,050. 119 strategies; t >= 1.5 in 2 and 5 (about 8 each by luck); promoted none.

**Banks**: both screens positive 2 of 25; both negative 16; correlation of t across screens 0.24

| Strategy | 2012-16 alpha %/yr (t) | 2017-22 alpha %/yr (t) | Combined t |
|---|---|---|---|
| B24 cheap and soundly funded | +4.1 (1.34) | +6.0 (1.66) | 2.12 |
| B22 tangible book to price | +2.6 (0.81) | +6.2 (1.40) | 1.56 |
| B20 avoid fragile funding, only in stressed markets | -1.7 (-1.02) | +3.5 (1.36) | 0.24 |
| B17 deposits fund the balance sheet | -2.4 (-0.73) | +0.6 (0.17) | -0.39 |
| B23 earnings yield | -4.3 (-1.31) | +3.3 (0.72) | -0.42 |
| ... most negative | | | |
| B06 high equity to assets | -7.0 (-2.74), gross -3.5 | -9.9 (-3.29), gross -7.0 | -4.27 |
| B08 few held-to-maturity bonds | -3.4 (-1.53), gross -2.3 | -5.7 (-2.69), gross -3.9 | -2.98 |
| B15 low cost-to-income | -4.8 (-1.57), gross -0.3 | -5.4 (-2.12), gross -2.1 | -2.61 |
| B25 bank momentum 12-1 | -2.3 (-0.53), gross +2.8 | -13.1 (-3.01), gross -7.7 | -2.50 |
| B02 low cost of deposits | -6.9 (-2.26), gross -3.1 | -4.8 (-1.25), gross -1.7 | -2.48 |

Strategies at t <= -2 in both screens: 1

**Smaller companies**: both screens positive 34 of 119; both negative 57; correlation of t across screens 0.66

| Strategy | 2012-16 alpha %/yr (t) | 2017-22 alpha %/yr (t) | Combined t |
|---|---|---|---|
| Q01 gross profit / assets | +3.6 (0.82) | +12.5 (2.40) | 2.28 |
| C07 quality + low volatility | +7.7 (1.33) | +12.4 (1.37) | 1.91 |
| E07 files annual report quickly | +7.0 (1.96) | +5.5 (0.75) | 1.91 |
| TM6 free cash flow yield, only while bond yields rise | +3.5 (1.05) | +9.1 (1.32) | 1.68 |
| C11 profitable with low asset growth | +0.0 (0.01) | +11.6 (2.36) | 1.67 |
| ... most negative | | | |
| T08 cash covers debt due within a year | -10.2 (-3.37), gross -5.2 | -17.1 (-3.81), gross -11.8 | -5.07 |
| T05 paying down net debt | -8.9 (-3.04), gross -3.2 | -15.1 (-3.23), gross -10.2 | -4.43 |
| Q14 low liabilities / assets | -13.9 (-4.06), gross -9.0 | -14.6 (-2.21), gross -11.9 | -4.43 |
| T40 debt falling vs assets | -9.2 (-3.23), gross -5.1 | -10.7 (-2.65), gross -6.1 | -4.16 |
| T16 long supplier payment terms (high DPO) | -10.7 (-2.66), gross -4.7 | -18.5 (-2.98), gross -12.3 | -3.99 |

Strategies at t <= -2 in both screens: 7

Reading: nothing promoted in either set. The strongly negative, repeatable results (conservative balance sheets losing to stretched ones) are what survivors-only data produces: stretched companies that failed are missing, so the stretched ones left look like winners. They are not evidence for the reverse trade.

## Month-end rebalancing flow (PREREG10, 6 Dec 2026)

Rule: in the last three trading days of the month, hold SPY minus AGG opposite to the month's stock-minus-bond gap, sized by the gap (5% = full). Costs 8 bps round trip.

| Test | Screen 2005-2017 | Confirm 2018-2026 |
|---|---|---|
| H1 stocks minus bonds | +26 bps a month, t 2.40, 11 of 13 years: PASS | +9 bps, t 0.84, 7 of 10 years: FAIL |
| H3 dollar | +17 bps, t 3.17, 10 of 11 years: PASS | -3 bps, t -0.68: FAIL |
| H2 snap-back (first 3 days) | +30 bps, t 2.64 (info) | -9 bps, t -0.70: FAIL |
| Mid-month placebo (H1) | -1 bps, t -0.09 | -18 bps, t -1.26 |

Verdict: not confirmed. The effect was real in 2005-2017 (clean placebo, larger gaps gave larger returns) and has faded since. H1 kept its sign but at a third of the size; scaling by gap size no longer holds; the dollar leg and the snap-back are gone. Consistent with a published, crowded effect. The confirm period is now spent for H1, H2 and H3.
Files: research/out/month_end_screen.md, research/out/month_end_confirm.md.

## Index-addition flow (PREREG11, 6 Dec 2026)

Rule: short a stock the day it joins the S&P 500, long SPY, hold 10 trading days. About 24 bps costs a trade.

| Test (screen, 2009-2017, 166 additions with prices) | Mean bps | t | Years positive |
|---|---|---|---|
| H1 short addition vs SPY, D to D+10, net | +29 | 0.53 | 5 of 9: FAIL |
| Placebo: same trade from D+60 | +31 | 0.68 | 4 of 9 |
| Entered at the buying close (D-1), net | +53 | 0.82 | 5 of 9 |
| Run-up, D-6 to D-1, gross (information) | +91 | 2.02 | 5 of 9 |
| Deletions rebound, net (biased: 81 of 182 have prices) | +207 | 1.18 | 6 of 9 |

Verdict: FAIL on the screen; the 2018-2026 confirm period was not opened and stays unseen for this idea.
The reversal after the date is no bigger than the placebo, and it only worked in 2009-2011. The money was in the run-up between announcement and the effective date, which cannot be traded from this file because it holds effective dates only.
Next step if pursued: collect announcement dates (S&P press releases) and test buying at the announcement close and selling at the buying close.
Files: research/out/index_flow_screen.md.

## ML combination of the fundamentals (PREREG12, 6 Dec 2026)

108 features built mechanically from the lab store, sector-ranked; refit each December on past data only; long top fifth, short bottom fifth within sector.

| Model | Explore 2015-2019 alpha | t | Years positive |
|---|---|---|---|
| Ridge (benchmark) | +1.5% | 0.67 | 3 of 5 |
| Boosted trees | +2.9% | 1.40 | 4 of 5 |

Verdict: FAIL (pass mark t 2.0). Check 2020-2022 and final 2023-2026 were not opened for this model.
Trees beat the linear model, so there is some interaction between fields, but not enough to clear the bar. They lean most on trading volume, current liabilities, and changes in net debt and working capital.
This is the baseline any richer model (text, people, settlement) has to beat: +2.9% a year, t 1.40.
Files: research/out/ml_combine.md.

### Like-for-like: single cash rule in the ML harness (PREREG12 amendment 1)

2015-2019, same costs, top fifth minus bottom fifth.

| Strategy | Alpha a year | t | Years positive | Turnover a year |
|---|---|---|---|---|
| ML trees, 108 features, sector-adjusted | +2.9% | 1.40 | 4 of 5 | 6.8x |
| Linear model, 108 features, sector-adjusted | +1.5% | 0.67 | 3 of 5 | 7.0x |
| Profit backed by cash, sector-adjusted | +0.9% | 0.50 | 2 of 5 | 2.1x |
| Profit backed by cash, not adjusted | +2.9% | 1.30 | 4 of 5 | 1.7x |

On equal terms the ML model beats the single rule (+2.9% against +0.9%). The single rule only matches it when allowed sector bets, so most of its return was a sector tilt. The benchmark to beat is the ML trees: +2.9%, t 1.40, unconfirmed.

## Twelve-theme model (PREREG13, 6 Dec 2026)

Twelve reasoned themes replace the 108 mechanical features. Same target, fitting, portfolio and costs. Explore 2015-2019.

| Signal | Alpha a year | t | Years positive |
|---|---|---|---|
| Boosted trees on themes (primary) | -2.5% | -1.30 | 2 of 5 |
| Ridge on themes | -1.6% | -0.70 | 2 of 5 |
| Equal-weight average of themes | +1.9% | 0.79 | 4 of 5 |
| Theme alone: small and less traded | +3.4% | 1.64 | 5 of 5 |
| Theme alone: low risk | +2.0% | 0.48 | 3 of 5 |
| Theme alone: momentum | +1.1% | 0.21 | 3 of 5 |
| Theme alone: cash quality | +0.9% | 0.51 | 3 of 5 |
| Theme alone: reporting quality | +0.2% | 0.11 | 3 of 5 |
| Theme alone: profitability | -0.5% | -0.19 | 3 of 5 |
| Theme alone: returning capital | -1.4% | -0.53 | 1 of 5 |
| Theme alone: low investment | -1.6% | -0.82 | 1 of 5 |
| Theme alone: short-term reversal | -1.7% | -0.56 | 1 of 5 |
| Theme alone: balance-sheet strength | -1.9% | -0.84 | 3 of 5 |
| Theme alone: working capital improving | -2.4% | -1.43 | 2 of 5 |
| Theme alone: value | -4.2% | -1.04 | 1 of 5 |

Verdict: FAIL. The theme model is worse than the 108-feature model; later periods not opened.
Seven of twelve textbook themes lost money within sectors in 2015-2019. The only one with life is "small and less traded" (+3.4%, t 1.64, every year positive), and trading volume was also the 108-feature model's top feature. So the +2.9% benchmark is probably mostly a size and liquidity effect, not accounting insight. Caution: 220 of 858 past members have no prices, and the missing ones are disproportionately small, so that theme may be flattered.

## Trend following across asset classes (PREREG14, 6 Dec 2026)

Ten ETFs, 12-month trend, long and short, each position sized to equal risk. Screen Feb 2003 to Dec 2017, returns over cash after costs.

| Version | Return over cash | Sharpe | t | Alpha vs passive | t | Worst fall | Years positive |
|---|---|---|---|---|---|---|---|
| Trend, long and short (primary) | +2.9% | 0.51 | 2.12 | +1.0% | 0.83 | -12% | 13 of 15 |
| Passive basket, always long (control) | +5.6% | 1.01 | 4.12 | | | -9% | 12 of 15 |
| Trend, long or cash | +4.3% | 0.95 | 3.82 | +0.6% | 0.95 | -8% | 14 of 15 |
| 1 / 3 / 6 month lookbacks | +0.7% / +2.1% / +2.6% | | 0.51 / 1.50 / 1.92 | | | | |

Verdict: FAIL on the control. Trend made money (t 2.12, 13 of 15 years) but did not beat simply holding the same assets at the same risk (alpha +1.0%, t 0.83). Confirm 2018-2026 not opened.
What it did do: +6.5% in 2008 when the passive basket lost 2.7%. It behaves as crisis protection, not as a source of extra return, in a period when almost everything rose.
Files: research/out/trend_screen.md.

## Rand flows: government coupons and BAT dividend fixings (PREREG15, 7 Dec 2026)

Screen 2004-2017, USD/ZAR. Positive = rand weakened into the date, as predicted for coupons.

| Test | Events | Mean bps | t |
|---|---|---|---|
| Coupon dates, long dollar D-3 to D, after 15 bps costs (primary) | 142 | -5.6 | -0.37: FAIL |
| Coupon dates, before costs | 142 | +9.4 | 0.63 |
| Control dates | 362 | +1.2 | 0.12 |
| Coupon minus control | | +8.2 | 0.45 |
| Three days after D | 142 | -8.6 | -0.60 |
| BAT fixing: buy rand D-2 to D (27 events, 2017-2026) | 27 | +12.2 | 0.61 |

Verdict: FAIL. Confirm 2018-2026 not opened. Signs agree with the mechanism in both arms but the sizes are within noise and below costs.
Post-hoc observation, not a result: month-end coupon dates +36 bps (t 1.45) against non-coupon month ends -39 bps (t -2.05), a gap of about 75 bps (t about 2.4). The 15th and 21st dates go the other way. One of three splits looked at after the fact, so it is a lead for a fresh pre-registered test on 2018-2026, nothing more.
Files: research/out/rand_flow_screen.md.

## Month-end coupon dates against other month ends (PREREG16, run 7 Dec 2026)

Unseen data, 2018 to Nov 2026, USD/ZAR, D-3 to D. Positive = rand weakened.

| Test | Events | Mean bps | t | Verdict |
|---|---|---|---|---|
| Coupon month ends, before costs | 54 | +38.4 | 1.89 | |
| Other month ends, before costs | 53 | -12.1 | -0.62 | |
| Coupon minus other (primary) | | +50.5 | 1.79 | PASS (mark 1.5) |
| Tradable: long dollar at coupon ends, short at others, after 15 bps | 107 | +10.3 | 0.73 | FAIL (mark 1.5) |

Verdict: the pattern repeated on fresh data (screen gap about +75 bps, fresh gap +50 bps), which is the first replication in this project. It is not yet a strategy: after costs the tradable version did not clear its mark.
Not ruled out: a calendar-month seasonal unrelated to coupons (coupon months are Jan-Mar and Jul-Sep). Next check: the same months on other emerging-market currencies, which have no South African coupons; if they show the same gap, the coupon story is wrong.
Files: research/out/rand_flow_monthend.md.

## Is the month-end coupon gap specific to the rand? (PREREG17, run 7 Dec 2026)

Same dates and window on five other emerging-market currencies (zloty unavailable). Gap = coupon month ends minus other month ends, bps; both periods together.

| Series | Gap | t |
|---|---|---|
| Rand | +67 | 3.10 |
| Basket of the other five | +42 | 3.75 |
| Rand minus basket | +26 | 1.53 |
| Peso / real / lira / forint / rupee | +33 / +50 / +50 / +62 / +14 | 2.32 / 2.75 / 2.24 / 3.65 / 1.48 |

By period, basket gap: 2004-2017 +37 (t 2.44); 2018 on +40 (t 2.60). Rand minus basket: +38 (t 1.54) then +10 (t 0.46).

Verdict: the coupon story FAILS by the pre-set rule. Currencies with no South African coupons show the same gap, so it is not the coupons. The rand-specific part is small and has shrunk to nothing since 2018.
What is left is unexplained: the dollar tends to rise against emerging-market currencies in the last three days of January-March and July-September and to fall in the other months. It appears in both periods, but it was found by accident, has no mechanism, and at t 3.75 does not clear the bar for roughly 800 tries (about 4.1). A pattern to check on older data, not to trade.
Files: research/out/rand_flow_placebo.md.

## Month-end dollar pattern before 2004 (PREREG18, run 7 Dec 2026)

Dollar index, last three days of the month. A = Jan-Mar and Jul-Sep month ends; B = the rest. Gap = A minus B.

| Period | Gap bps | t |
|---|---|---|
| 1971-2003 (primary) | +15.9 | 1.80 |
| 1971-1986 | +26.5 | 2.27 |
| 1987-2003 | +4.6 | 0.34 |
| 2004 on (information) | +22.7 | 2.41 |

Verdict: INCONCLUSIVE by the pre-set rule (needed 2.0). The sign is the same in every period over 55 years, but the effect is small (about 10 bps a trade if traded both ways, a Sharpe ratio near 0.4 by rough arithmetic) and there is still no mechanism. Dropped, as the rule said, unless a mechanism turns up.
This closes the rand-flow line: the coupon explanation was wrong, and what remained is too weak to act on.
Files: research/out/rand_flow_dollar.md.

## Dividend dates in single stocks (PREREG19, run 7 Dec 2026)

S&P 500 members, 2010-2017, 9,365 ex-dividend events, about 23 stocks held a day, hedged with the member average.

| Test | Return a year | t |
|---|---|---|
| Run-up, five days before the ex-date, after costs (primary) | -14.7% | -9.10: FAIL |
| Run-up, before costs | -1.2% | -0.73 |
| Placebo, 30 days earlier, before costs | +0.1% | 0.08 |
| Short for five days from the ex-date, before costs | -1.0% | -0.60 |

Per event before costs: -5.7 bps over five days against 20 bps of costs. By size: small dividends -1 bps, medium -6, large -11, the opposite of what a buying flow predicts.
Verdict: FAIL, clearly. No run-up and no reversal in large companies even before costs. Confirm 2018-2026 not opened.
With 9,365 events this is a precise zero, not a lack of power. Dividend flows do not move large, liquid shares.
Files: research/out/dividend_flow_screen.md.

## Treasury auction cycle (PREREG20, run 7 Dec 2026)

Screen 2003-2017: 156 ten-year and 112 thirty-year auctions, 155 auction weeks. Short the ETF for the four days before, long for five days after.

| Test | Events | Mean bps | t | Years positive |
|---|---|---|---|---|
| Both legs, after costs (primary) | 155 | +23.1 | 1.81 | 8 of 15: FAIL |
| Both legs, before costs | 155 | +31.9 | 2.50 | 12 of 15 |
| Placebo, ten days earlier | 155 | +5.9 | 0.43 | 6 of 15 |
| Before-leg alone | 268 | +5.4 | 0.67 | 7 of 15 |
| After-leg alone | 268 | +25.5 | 2.97 | 13 of 15 |
| 10-year (IEF), both legs | 156 | +13.6 | 1.29 | 11 of 15 |
| 30-year (TLT), both legs | 112 | +55.0 | 2.45 | 9 of 12 |

Verdict: FAIL by the pre-set marks (t 1.81 against 2.0; 8 of 15 years against 9). Confirm 2018-2026 not opened.
The nearest miss so far among mechanism tests: clear before costs, clean placebo. All of it is in the days after the auction and mostly in the 30-year. Caution: the after-leg alone is a long bond position, and bonds rose about 10-15 bps per five days in these years, so roughly half of its +25 bps is ordinary drift.
Files: research/out/auction_flow_screen.md.

## Auction rebound conditioned on dealer share (PREREG21, run 7 Dec 2026)

Dealer figures exist from Nov 2008, so the screen is Nov 2008 to Dec 2017: 211 auctions (88 high-share, 123 low-share), average dealer share 40%. Five days after the auction, minus normal drift.

| Test | Events | Mean bps | t |
|---|---|---|---|
| High dealer share, after costs (primary a) | 71 | +20.3 | 1.11: FAIL |
| High dealer share, before costs | 71 | +24.3 | 1.33 |
| Low dealer share, before costs | 91 | +13.8 | 0.98 |
| High minus low (primary b) | | +10.5 | 0.46: FAIL |
| All auctions, no condition | 110 | +19.5 | 1.56 |
| 30-year: high / low share | 46 / 55 | +14.5 / +34.8 | 0.51 / 1.37 |

Verdict: FAIL. Dealer share does not sharpen the rebound; in the 30-year it points the wrong way. Confirm not opened. No further conditions will be added to the auction idea, as committed.
The unconditional rebound, once normal bond drift is removed, is +19.5 bps at t 1.56: the same weak, right-signed, uneconomic result as the other flow tests.
Files: research/out/auction_cond_screen.md.

## Balance-sheet scarcity model (PREREG22, run 7 Dec 2026)

Judged by research/DECISIONS.md. Scarcity index = rate volatility, share volatility and dealer-bank share drawdown, known the day before. Trades pooled: auction rebound and month-end rebalancing, after costs.

| Period | Trades when scarce | Mean bps | t | Sharpe | 90% range | Verdict |
|---|---|---|---|---|---|---|
| Screen 2005-2017 | 103 | +41.0 | 2.37 | +0.66 | +0.20 to +1.12 | CONTINUE |
| Fresh 2018-2026 | 90 | -2.8 | -0.18 | -0.06 | -0.61 to +0.49 | REJECT |
| Both | 193 | +20.6 | 1.75 | +0.37 | +0.02 to +0.73 | (undetermined) |

Not scarce: +6.7 bps (t 1.01) on the screen, -3.9 bps (t -0.39) fresh. Mechanism slope: t 1.73 on the screen, t -0.81 fresh.
Verdict: REJECT on fresh data, as pre-set (the reject is narrow, 0.49 against 0.5, but the estimate itself is negative). Scarcity concentrated the return before 2018 (35% of trades earned about three quarters of the profit) and did nothing after. In 2020 the scarce-state trades lost 10%: providing liquidity into the March 2020 fall was the wrong side.
By-product: the auction rebound is now seen on fresh data, -16 bps per auction week in both states (107 auction weeks). The auction idea is closed.
Files: research/out/scarcity_screen.md, research/out/scarcity_all.md.

## Every stored strategy re-scored (7 Dec 2026)

495 stored strategies (price, fundamentals, sector-adjusted fundamentals, banks, smaller companies), both periods combined, judged by research/DECISIONS.md. No new data opened. Full table: research/RESCORE.md.
- 312 REJECT, 159 UNDETERMINED, 24 CONTINUE. About 24 CONTINUE are expected by luck alone, and none survives a check for the number tried (10% false-discovery rate). The batteries as a whole are what chance produces.
- The named CONTINUE cases are already known: low price (a survivorship artefact), profit backed by cash and the two macro-switched rules (all failed on fresh data).
- New: several fast reversal strategies made 7-9% a year before costs in both periods and were rejected only by the 10 bps cost assumption. Break-even is about 5 bps a trade. This is the clearest candidate for a wrongful rejection.

## One-week reversal at realistic costs (PREREG23, run 7 Dec 2026)

Long the week's worst fifth, short the best fifth, held five days. About 540-1,000 liquid shares; turnover about 75 times a year. Return beyond the market:

| Period | Before costs | t | At 3 bps (primary) | t | Verdict at 3 bps |
|---|---|---|---|---|---|
| 2005-2010 (seen) | +13.5% | 2.52 | +8.6% | 1.62 | UNDETERMINED |
| 2011-2017 (fresh) | +3.5% | 1.08 | -1.3% | -0.41 | REJECT |
| 2018-2022 (seen) | +6.7% | 0.81 | +1.5% | 0.18 | UNDETERMINED |
| 2023-2026 (fresh) | -1.8% | -0.30 | -6.9% | -1.18 | REJECT |
| Fresh periods together | | | | -1.03 | REJECT (Sharpe -0.32, range -0.82 to +0.19) |
| All periods together | | | | 0.21 | REJECT (Sharpe +0.05, range -0.31 to +0.40) |

Index members only: fresh periods together t -1.21, REJECT.
Verdict: REJECT, and not because of costs. On the two unseen periods the strategy earns little or nothing even before costs. The 10-15% a year seen earlier came from crisis years (2008-2010, 2020, 2022); in 2018-2022 it also fell 40% at one point. The earlier rejection was right; the suspected wrongful rejection is cleared.
Files: research/out/reversal_local.md, research/out/reversal_fetch.md.

## Last locked periods opened (PREREG24, run 7 Dec 2026)

| Test | t | Years | Sharpe | 90% range | Verdict |
|---|---|---|---|---|---|
| ML trees, new data 2020-26 | -0.54 | 7 | -0.21 | -0.83 to +0.42 | REJECT |
| ML trees, all data 2015-26 | 0.49 | 12 | +0.14 | -0.33 to +0.62 | UNDETERMINED |
| Trend, own return, new data 2018-26 | 0.49 | 9 | +0.16 | -0.39 to +0.72 | UNDETERMINED |
| Trend, own return, all data | 1.98 | 24 | +0.41 | +0.07 to +0.74 | UNDETERMINED |
| Trend, extra over holding, new data 2018-26 | 0.23 | 9 | +0.08 | -0.47 to +0.63 | UNDETERMINED |
| Trend, extra over holding, all data | 0.80 | 24 | +0.16 | -0.17 to +0.50 | UNDETERMINED |
| Index-addition reversal, new data 2018-26 | 0.12 | 9 | +0.04 | -0.51 to +0.59 | UNDETERMINED |
| Index-addition reversal, all data | 0.45 | 17 | +0.11 | -0.29 to +0.51 | UNDETERMINED |
| (info) Index-addition run-up before the date, before costs, all data | 2.61 | 17 | +0.63 | +0.23 to +1.03 | CONTINUE |

- ML trees: +0.7% a year (t 0.19) in 2020-22 and -2.8% (t -0.89) in 2023-26. The 2015-19 result did not carry forward.
- Trend following: +0.8% a year over cash since 2018 (t 0.49); +0.4% beyond holding the same assets (t 0.23). It made 7% in 2022 when holding lost 8%, as in 2008: protection, not extra return.
- Index additions: shorting after the date earns nothing (+9 bps, t 0.12). The run-up in the five days before the date repeated: +131 bps (t 1.68) after +91 bps (t 2.02) on 2009-17. It cannot be traded from this file, and much of it may be the jump at the announcement itself; announcement dates are needed to tell.
- No locked data remains. Nothing in the programme is CONTINUE.

## Does random feature search find anything that lasts? (PREREG25, run 7 Dec 2026)

400 random two-feature strategies on S&P 500 members. Search 2012-2019, hold-out 2020 to Dec 2026.

| Measure | Value |
|---|---|
| Does the search-period t predict the hold-out t? (rank correlation) | +0.10 |
| Best 20 in the search: average t / Sharpe | +1.92 / +0.54 |
| The same 20 in the hold-out: average t / Sharpe / return beyond market | -0.28 / -0.08 / -0.7% |
| Best 20 positive in the hold-out | 8 of 20 |
| CONTINUE in the search / again in the hold-out | 11 / 0 |
| Average of all 400, search / hold-out t | -0.82 / -0.48 |

Reading: on this data a good back-test from random search is luck. The best rule found (t 3.78, +5.1% a year) lost 3.5% a year afterwards. Searching harder produces more good-looking back-tests, not more profit. The average random strategy loses, because costs are certain and the signal is not.
Files: research/out/random_search.md, research/out/random_search.csv.

## Supplier finance disclosures: what is in the SEC file (description only, 7 Dec 2026)

Scan of all 20,636 company files in companyfacts.zip (downloaded 4 Dec 2026) for the supplier finance tags introduced in 2023.
- 289 companies report something; 258 have a ticker; 271 give a positive amount outstanding; 118 of those are current or recent S&P 500 members.
- Coverage by balance-sheet year: 2022: 125 companies, 2023: 221, 2024: 255, 2025: 262, 2026 so far: 219. About 240 also report the yearly additions and settlements.
- Total outstanding: about $167bn.
- Against trade payables (247 companies): median 10%, top quarter above 23%, top tenth above 38%; 56 companies above 25% and 16 above 50%.
- Against reported debt (184 companies): median 5%, top tenth above 71%.
- Largest relative to payables (amount at least $100m): Krispy Kreme 89%, Advance Auto Parts 85%, Dycom 78%, Tapestry 74%, O'Reilly 72%, Monro 69%, JD.com 67%, AutoZone 64%, VF 56%, HP 51%, Genuine Parts 50%.
- Largest by amount: JD.com $17.9bn, Alibaba $15.4bn, HP $10.9bn, Walmart $7.5bn, Procter & Gamble $6.5bn, AutoZone $5.5bn, O'Reilly $5.2bn.
Reading: enough to work with. About 250 companies with three to four years of figures, and wide variation in how heavily they rely on it. Car-parts and clothing retailers stand out. Not checked: whether each figure is the amount outstanding or a programme limit, and a few values above 100% of payables suggest some sit outside trade payables.

## Every filing figure against next month's return (PREREG26, run 7 Dec 2026)

405 annual-report figures reported by at least 150 S&P 500 members; 800 features (size against assets, and yearly change); 289 with enough months in both periods. Search 2012-2019, hold-out 2020 to Nov 2026. Correlations before costs.

| Measure | Value |
|---|---|
| Features beyond t +/-2 in the search period | 31 of 289 (13 expected by luck) |
| Significant after allowing for the number tested | 3 |
| Those 3 in the hold-out | none significant; two changed sign |
| Beyond +/-2 in both periods, same sign | 1 (0.7 expected by luck) |
| Search t predicts hold-out t? (rank correlation) | -0.07 |
| Typical correlation size (median absolute) | 0.007 search, 0.005 hold-out |

Reading: there was more than luck in 2012-2019, almost all of it one theme: more borrowing went with higher returns (interest expense +0.024, liabilities +0.024, long-term debt +0.020, equity -0.019). After 2020 the signs mostly held but the sizes halved and none is significant. Returns here are not adjusted for market sensitivity, and indebted companies move more with the market, so in a rising market this is probably just that. No single filing figure has a stable correlation with next month's return in large companies.
Amendment 1 removed a mechanical artefact (a ratio that is always exactly 1 scored t above 15 through tied ranks).
Limits: annual reports only, S&P 500 members only, one-month horizon. Full table: research/out/filing_scan_all.csv.

## Four five-step strategies (PREREG27, run 7 Dec 2026)

S&P 500 members, sector-neutral fifths, after costs, 2012 to Dec 2026. Return beyond the market.

| Chain | 2012-19 | 2020-26 | Whole period | t | Verdict | Business link |
|---|---|---|---|---|---|---|
| 1 Refinancing wall (when yields rising) | -1.8% | -1.1% | -1.5% | -1.01 | REJECT | Holds strongly: exposure predicts the rise in interest cost (correlation +0.25, t 18) |
| 2 Hidden assets (research capital to market value) | +1.5% | +0.7% | +1.1% | 0.42 | UNDETERMINED | Does not hold: more research capital went with falling gross profit to assets (-0.12, t -3.1) |
| 3 Owner earnings (free cash flow less share pay) | +2.0% | -0.5% | +0.6% | 0.24 | REJECT | Holds: share pay predicts later buybacks (+0.09, t 7.5); but no better than plain free cash flow (+0.4%) |
| 4 Borrowing with the direction of yields | +0.3% | -6.2% | -2.9% | -1.64 | REJECT | Half holds: the indebted cut their interest burden in both conditions |

Reading: the business steps are real and predictable (chains 1 and 3 especially), and the shares do not respond, because a step that anyone can compute from the annual report is already in the price. Predicting what the accounts will show is not the same as predicting a surprise. The missing link in every chain is step 4: what investors currently expect. Testing that needs analyst forecasts, which we do not hold.
Files: research/out/chains.md.

## Step 4 tested directly for 24 chains (PREREG28, run 7 Dec 2026)

5,699 company-years, S&P 500 members, financial years 2012-2026. Reaction = return beyond the market from the year end to two days after the annual report (34 trading days on average), compared within sector and year. Spread = predicted-better fifth minus predicted-worse fifth.

- Chains whose step 4 holds (t at or above 2.2): 0 of 23 testable (chain 18, credit-line draws, had too few companies). About 0.6 expected by luck.
- Chains with even the predicted sign: 7 of 23. Average spread -23 bps.
- Best: research capital to market value, +127 bps (t 1.19, right in 7 of 14 years). Worst: share pay, -147 bps (t -1.27).
- The refinancing wall, whose business link was the strongest found (t 18), reacted the wrong way: -77 bps (t -1.04).
- Annual-report days only (four days around filing): one chain went the predicted way with t above 2.2: companies that filed later than the year before reacted 44 bps worse (t 2.94). Three went the wrong way at similar strength, so across 23 chains this is about what chance gives.

Reading: in large companies, none of these 24 pieces of accounting logic catches investors out at results time. The step "investors have not noticed" is false for all of them. Full table: research/out/step4.md.

## Refinancing beyond the forecast window (PREREG29, run 7 Dec 2026)

S&P 500 members, twelve June cohorts 2012-2023, about 166 companies each. Spread = least exposed fifth minus most exposed fifth, return beyond market and sector.

| Window after the signal | Mean spread | t | Cohorts right |
|---|---|---|---|
| Months 1-12 | -1.6% | -1.02 | 6 of 12 |
| Months 13-24 | +2.5% | 1.66 | 8 of 12 |
| Months 25-36 | +3.2% | 1.64 | 7 of 12 |
| Months 13-36 (primary) | +5.6% | 3.90 (2.56 if the overlapping cohorts are counted as six) | 11 of 12 |

Link: the signal predicts the rise in interest cost over 36 months (correlation +0.34, t 16.6).
By the pre-set mark (t at or above 2.2) the primary test holds: the first in the programme.

### Checks run after seeing the result (post-hoc; they change the interpretation)
| Signal, months 13-36 | Mean spread | t (six cohorts) | Cohorts right |
|---|---|---|---|
| The chain (both parts) | +5.6% | 2.56 | 11 of 12 |
| Part A alone: debt due in years 3-5 against profit | -1.4% | -0.52 | 6 of 12 |
| Part B alone: low interest rate paid on debt | +7.9% | 3.40 | 12 of 12 |
| Net debt to operating earnings | +1.8% | 0.79 | 7 of 12 |
| Debt to assets | -1.3% | -0.40 | 4 of 12 |
| Volatility / market sensitivity | -4.4% / -3.9% | -0.70 / -0.59 | |

Reading: the result is real in this sample but it is not the chain. The maturity wall, the part that was meant to lie beyond analysts' window, adds nothing. All of it comes from one ingredient: companies paying a low interest rate on their debt lag sector peers in years two and three (7.9% over the two years, every cohort). It is not general indebtedness, volatility or market sensitivity.
Untested explanations: a low ratio of interest to debt often means the debt was raised recently (a part-year of interest on a full year-end balance), and companies that have just borrowed heavily are documented to lag; or it marks convertible debt.
Status: a post-hoc finding on seen data in a survivors-only universe. It needs a test on different companies before it counts.
Files: research/out/long_horizon.md.

### Is the low-interest-rate effect just recent borrowing? (PREREG29 amendment 1)
All S&P 500 members with debt, months 13-36:
- Low rate and past-year debt growth are related (rank correlation +0.40), but debt growth alone gives no spread (-0.4%, t -0.14).
- The low-rate spread is +6.3% (t 2.61, 10 of 12 cohorts) and survives: +5.0% on average debt, +5.8% with debt growth removed, +8.2% among companies whose debt grew least. Among those whose debt grew most it disappears (-0.8%).
- Verdict: the recent-borrowing explanation is not confirmed. The effect stands apart from it.
- Both sides contribute: the lowest-rate fifth lags its sector by 2.6%, the highest-rate fifth beats it by 3.5%.
- Survivorship: 29% of June-2012 index members have no price data, falling to 6% by 2023. The spread is smallest in the early cohorts (where most are missing) and largest in the late ones, which argues against missing companies creating it. Not proof.

## The low-interest-rate effect in different companies (PREREG30, run 7 Dec 2026)

Smaller-company set on the laptop: 4,574 non-S&P companies with filings and prices, 344 banks left out, about 596 companies with the signal per June cohort (2012-2023).

| Signal | Spread, months 13-36 | t (six cohorts) | Cohorts right |
|---|---|---|---|
| Interest rate paid on debt: highest fifth minus lowest fifth | +3.4% | 0.90 | 8 of 12 |
| Debt growth: slowest minus fastest (comparison) | -0.1% | -0.01 | 6 of 12 |

By fifth of interest rate, return against the average company: lowest -5.3%, then -7.7%, -6.5%, -4.1%, highest -1.9%.
Verdict: FAIL (needed t 2.0). Same sign as in the S&P 500 test and about half the size, but far noisier (cohorts range from -9% to +18%), and this set is biased towards a pass because failed high-rate companies are missing.
Conclusion on PREREG29-30: the S&P 500 result (+6% to +8%, 10-12 of 12 cohorts) did not repeat in different companies. It is recorded as an unconfirmed pattern in large companies, most likely chance given it was found after the fact. Not an edge.
Files: research/small_lowrate.py; output on the laptop at research/out/small_lowrate.md.

## 150 decision-tree strategies of rising complexity (PREREG31, run 8 Dec 2026)

Five ideas x six ETFs x five levels, 2003 to Dec 2026. Search to 2016, hold-out 2017 on. Returns beyond the instrument's ordinary return, after costs.

| Measure | Value |
|---|---|
| Verdicts on all data | 1 continue, 26 undetermined, 123 reject |
| Continue expected by luck | 1.1 |
| Surviving the luck check | 0 |
| Search t predicts hold-out t? | rank correlation +0.06 |
| Best 15 in the search, then in the hold-out | t +1.63, then -0.42; 5 of 15 positive |

| Level | Adds | Trades per strategy | Average t, search | Hold-out |
|---|---|---|---|---|
| 1 | event only | 207 | -0.10 | -0.29 |
| 2 | trend | 127 | -0.40 | -0.27 |
| 3 | volatility state | 81 | -0.24 | -0.26 |
| 4 | second market | 41 | -0.06 | -0.36 |
| 5 | target, stop and switch | 47 | +0.13 | +0.01 |

Reading: adding conditions does not add return; it removes trades. Each condition roughly halves the sample, so by level 4 a strategy has about 40 trades in 24 years and its branch probabilities are noise (for example one tree's P(stopped) was 71% in the search and 0% in the hold-out). The one CONTINUE (buy long bonds after a sharp fall, managed exit: 37 trades, 68% won, t 1.90 then 2.02) is the number chance predicts among 150. Breakouts lost in both periods. Nothing here is an edge.
Files: research/out/trees.md, research/out/trees_all.csv.

## Is the surviving tree luck? (PREREG32, run 8 Dec 2026)

The tree: buy TLT after a sharp fall (uptrend, VIX high, shares weak), managed exit.

| Test | Result | Pass? |
|---|---|---|
| 1. Earlier history: rebuilt 30-year bond, 1977 to mid-2002 (75 trades) | +0.25% a year, t 0.30. 1977-89: +0.89% (t 1.21); 1990-2002: -0.38% (t -0.71) | FAIL |
| 2. Random days in place of the sharp falls (2,000 draws) | Real +40.0% total against a random average of +1.7%; beats 100% | PASS |
| 3. Fifteen neighbouring settings | 15 of 15 positive; median t 2.12 against the original 2.76 | PASS |

Verdict by the pre-set rule: LUCK (all three had to pass).
What the tests do and do not show: within TLT since 2003 the pattern is solid (not a knife-edge setting, and the fall days are special against random days). It is absent from the bond market before 2002. But the rebuilt bond series does not reproduce it even on 2003 onwards (+0.39%, t 0.62 against TLT's +1.68%, t 2.06 with the same late entry), although the two series correlate 0.94 day to day. So test 1 cannot separate two readings: an effect in how the ETF itself trades around sharp falls, or luck in one instrument. Tests 2 and 3 cannot settle it either, because they reuse the same 37 trades.
Status: not confirmed. A check on Treasury futures over the same years would separate "the ETF" from "the bond market".
Files: research/out/trees_check.md.

### The surviving tree on other bond markets (PREREG32 amendment 1, run 8 Dec 2026)
| Market | Trades | Yearly gain | t |
|---|---|---|---|
| TLT (original) | 38 | +1.59% | 2.64 |
| Treasury bond futures, 2003 on | 31 | +0.25% | 0.77 |
| UK gilts ETF | 49 | -0.34% | -0.60 |
| Canada long bonds ETF | 52 | +0.69% | 0.64 |
| Germany long bonds ETF | 32 | -0.14% | -0.23 |
| Same market, not independent: TLH / VGLT / EDV | 43 / 26 / 28 | +0.68% / +1.67% / +2.69% | 1.17 / 2.67 / 2.60 |

Verdict: CLOSED. Not in futures, not in any of three other countries. It shows only in US long-bond ETFs, which hold the same bonds and share the same days, so that is one observation, not three. Either luck or a quirk of how those funds close on sharp-fall days; at under two trades a year it would not be a usable strategy either way. (IEF returned no data in this run.)

## The FNSPID news archive, described (8 Dec 2026; no back-test)

Two news files: a headline file (5.7 GB, 13.1 million rows) and a larger file with article text (23.2 GB, sampled only). Full pass over the headline file via a Parquet copy.
- Dates run to 2020 in the headline file; the larger file's first rows are dated December 2023.
- Before 2009 the items carry no usable ticker (one placeholder value), so ticker-level news starts in 2009.
- 2010-2019: 3,500 to 5,600 tickers a year, 495 to 577 past or present S&P 500 members covered, with at least one item on 18% to 50% of each covered member's trading days.
- 66% of items carry a time of day, in UTC, clustered at 08:00-12:00 UTC (before the US open). The rest are date-only.
- About 5% are repeats of the same ticker, day and headline. Typical headline is 60 characters.
- The headline file's first 300 rows have no article text; the larger file's first 300 all do.
- A handful of rows have impossible dates (1914, 1969).
Reading: usable for a headline-level test on 2010-2019 for large companies, with a time stamp on two thirds of items. Not usable before 2009. The larger file is needed for 2020-2023 and for anything that reads article text; it has not been described in full.
Detail: research/out/news_archive.md.

## The dislocation test with a news archive (PREREG33, run 8 Dec 2026)

583 past or present S&P 500 members, 2010-2019, FNSPID headlines. 17,982 sharp moves (7.1 a trading day); 68% had news that day, against 28% of ordinary days.

| Test | Result | Verdict |
|---|---|---|
| A. Continuation over five days, moves with news | -4 bps (t -0.94) | |
| A. Continuation, moves without news | +3 bps (t 0.59) | |
| A. With minus without | -12 bps (t -1.70); 2010-14 -12, 2015-19 -11 | FAIL (predicted positive) |
| C. Placebo, news flags shuffled | -6 bps (t -0.89) | as expected |
| B. Fade moves without news, 10 bps / 3 bps costs | -13.5% / -5.4% a year | REJECT |
| B. Follow moves with news, 10 bps / 3 bps costs | -12.5% / -3.3% a year | REJECT |

Reading: the news flag is informative about the move itself (sharp moves are 2.4 times as likely to have news), but not about what follows. After a sharp move in a large company there is neither continuation nor reversal, with or without news, at one day or five, for rises or falls, at thresholds of 2, 2.5 or 3. Both portfolios lose roughly what they pay in costs.
One split (news counted only if timed) had too few cases to compute and is ignored.
So the simplest form of the original design, whether there is news, does not work in large companies. What the text says is untested.
Files: research/out/dislocation_news.md.

## What the headlines say (PREREG34, run 8 Dec 2026)

583 past or present S&P 500 members, 2010-2019, 684,073 headlines. Keyword rules matched: earnings 20.8%, analyst rating 8.7%, guidance 3.0%, deal 2.4%, payout raised 0.7%, legal 0.6%, the other treasury types 0.2% or less each.

- A. Under-reaction by type (does the share keep moving the way it moved on the news day?): no type shows it. Largest t over five days: debt raised +18 bps (t 1.64, 701 events); earnings +2 bps (t 0.61, 22,654 events). None survives the luck check.
- B. Treasury hypotheses, direction set by content: none passes. Payout raised: +16 bps over five days (t 2.60) but opposite signs in the two halves at 20 days, and -3.5% a year as a portfolio after costs. Rating raised went the wrong way (-49 bps over 20 days, t -2.13). Payout cuts (98 events) and finance chiefs leaving (166) are too rare in headlines to say anything.
- C. Tone (VADER, the original design): shares moved 9 bps with the tone on the day and 0 bps (t -0.01) over the next five. As a portfolio: -12.6% a year after costs.
- All seven portfolios: REJECT.

Reading: for large companies, headline text (its presence, its type, its tone) is in the price by the close. There is no drift afterwards to trade at a daily horizon. The treasury events of interest barely appear in headlines at all; they live in filings.
Files: research/out/headline_test.md.

## Headline tests on smaller companies (PREREG35, run 8 Dec 2026)

Companies outside the S&P 500 with at least 50 headlines in 2010-2019: 5,356 tickers, 2,616 with Yahoo prices (the rest returned no data, mostly delisted; 433 of 600 past or present S&P members were found, so some missing ones are renames). About 1,560 eligible companies a day, median trading $6.5m a day. 1.78 million headlines.
The first run lost 87% of tickers to Yahoo rate limits and is not used (kept as research/out/small_news_incomplete_run1.md).

| Test | Result | Verdict |
|---|---|---|
| A. News presence (with minus without, 5 days) | +7 bps, t 1.07; placebo +9 bps | FAIL |
| B. Types (luck check across 13) | none survives; management change reverses -171 bps over 20 days (t -3.87) but only -43 bps over 5 | FAIL |
| C. Payout raised (predicted up) | 4,589 events; +51 bps on the day, then +28 bps over 5 days (t 3.50) and +44 bps over 20 (t 2.71); +53 / +45 in the two halves | PASS (statistical) |
| C. Other five treasury hypotheses | none passes; rating cut -87 bps over 20 days (t -2.23) in the predicted direction but opposite halves; payout cut and finance chief leaving too noisy | FAIL |
| D. Tone (VADER) | +19 bps on the day, +7 bps over the next 5 (t 3.48) | PASS (statistical) |

Profit (5-day holds as pre-registered, positions at most 20% of capital):
- Payout raised: -21.0% a year at 30 bps each way (REJECT); +1.5% at 10 bps (UNDETERMINED). Break-even about 11 bps each way.
- Tone: -31.1% at 30 bps, -8.5% at 10 bps (REJECT). The 7 bps drift is far below any cost.
- All other portfolios: REJECT at 30 bps.

Reading: the first text results to pass a pre-set statistical mark, and both in smaller companies, as the "fewer people watching" logic predicts; nothing comparable showed in the S&P 500. Neither is tradable as pre-registered: the drift is real but smaller than the cost of capturing it over five days. Both are published effects (drift after dividend increases; news tone). Caveats: survivors only, which flatters buy signals; keyword-typed headlines.
Possible next test (new, not a rescue): payout raised in smaller companies, 20-day hold, on 2020-2023 headlines from the larger FNSPID file, which is unseen.
Files: research/out/small_news.md.

## Payout raised in smaller companies, 20-day hold, on unseen 2020-2023 headlines (PREREG36, run 8 Dec 2026)

4,468 payout-raised headlines from 2020 to December 2023 (both news files); 730 became eligible events (companies outside the S&P 500 with prices and enough trading). About 1,490 eligible companies a day.

| Measure | 2010-2019 (where the idea came from) | 2020-2023 (unseen) |
|---|---|---|
| News day | +51 bps | +57 bps |
| Next 5 days | +28 bps (t 3.50) | -7 bps (t -0.23) |
| Next 20 days | +44 bps (t 2.71) | -31 bps (t -0.67); 90% range -108 to +46 |
| By year, 20 days | +53 / +45 (two halves) | 2020 +186, 2021 -148, 2022 -53, 2023 -44 |

Profit, 20-day book, each position at most 10%: -9.6% a year at 30 bps each way, -4.7% at 10 bps, -2.3% before costs. Against IWM: -8.6%. All REJECT except before costs (UNDETERMINED).

Verdict: the drift did not carry forward. The estimate turned negative in three of four years; statistically it is only UNDETERMINED because 730 events cannot rule out the old +44 bps (the range's top is +46), but as a trade it is rejected at every cost level. The idea is closed.
Corrected after the run: the script's first statistical verdict (REJECT) used a range that was too narrow because it mixed two different averages; recomputed from the saved events, and the script fixed.
Two failed attempts before this run: one where my code sent the wrong start date to the price download (no returns computed), recorded in PREREG36.
Files: research/out/payout_holdout.md, research/out/payout_holdout_events.csv.

## 37. Returns before and after publication (PREREG37, 2026-12-10)
- 21 series: 14 Ken French factor and sort series, 5 S&P 500 calendar effects, and our auction rebound and trend series. Split at the year of first publication. Gross, before costs.
- Among the 16 strategies that worked beforehand (t ≥ 2), mean decline after publication was 74% (median 77%), against 58% in McLean & Pontiff.
- Placebo split 10 years before publication, using pre-publication data only: mean −11%, median 16%. Publication effect: +85 points.
- Moving the split 3 years earlier gives 64%; 3 years later gives 77%. The rule for "crowding clock matters" is met.
- After publication, no series is CONTINUE. Momentum, profitability, turn of month, Halloween and trend are UNDETERMINED; the other 16 are REJECT.

## 38. Event diary vs strategy P&L (PREREG38, 2026-12-10)
- Scheduled diary: FOMC from the Fed's pages (8 a year), month and quarter end, option expiry, index rebalance, pre-holiday, payrolls (first-Friday rule, because BLS returned 403), 10- and 30-year auctions, and peak earnings days from our 8-K table. CPI is missing (BLS 403).
- Strategies: the 8 daily French factors and our trend series, 2005-2026.
- Tagged days are 47-48% of days and carry 39-54% of the variance, so concentration is 0.83-1.14. The verdict is NO for all 9 strategies in both halves.
- No scheduled tag is a driver in both halves.
- Only the shock layer matters: VIX +20% days are 2% of days with 2-11x normal variance. That layer is read from the market itself.

## 39. Information diary vs strategy P&L (PREREG39, 2026-12-10)
- Deviation: Treasury files for 2004-05 have no 30-year column and were dropped whole, so the fit effectively runs 2006-2015, not 2005-2015.
- Diary (calendar, event-day yield surprises, market-wide 8-K flow by item, prior-day market state): out-of-sample R² between −4.5% and 0% for all 9 strategies. The verdict is NO everywhere.
- Adding same-day moves in other markets (VIX, credit, yields, dollar, oil): the market gets 61% (LARGELY). The factors get between −18% and +6%.
- For trend and the factors, exposures change as positions rotate, so a fixed regression cannot attribute their P&L. The predictive (one-day-lagged) R² is ≤ 0.1% everywhere.

## 40. Customers stretching payables → short dependent suppliers (PREREG40, 2026-12-11)
- Links: 5,242 supplier-year-customer links (1,240 suppliers, 615 customers) from 10-K text 2009-2024. A hand check found 84% correct after amendment 1.
- Gate 1: 278 stretch events, but only 132 have supplier prices, because tickers cover current listings only. Below the 200 required: FAIL.
- Gate 2: the customer's excess ΔDPO (after removing the industry-quarter median) does not show up in the supplier's excess ΔDSO.
  - 2010-18: 0.005, t 1.41.
  - 2019-: −0.003.
  - FAIL.
- Gate 3: the factor-hedged short of suppliers, net of costs, earned −3.5% a year in 2010-18 (t −0.28) and −35.5% a year on the 2019- hold-out (t −2.15). REJECT. No better than either placebo.

## 41. Revenue pass-through from major customers to suppliers (PREREG41, 2026-12-11)
- 7,747 supplier × customer quarters.
- Pre-registered OLS of supplier excess revenue growth on customer excess cost growth × share: coefficient 0.01 (t 0.15) in 2010-18 and 0.04 (t 0.79) in 2019-. By the written rule the link does NOT hold.
- Exploratory, not pre-registered: medians by decile of customer cost growth rise steadily.
  - Worst decile (customer −17%): supplier −2.8%.
  - Best decile (customer +26%): supplier +2.8%.
  - For shares ≥ 25%: −3.0% to +6.0%.
  - Rank correlation 0.05 (2010-18) and 0.16 (2019-).
  - At the median share of 15%, the worst-decile loss of −2.8% is about what full proportional pass-through implies (−17% × 15% ≈ −2.6%).
  - The OLS miss looks like fat-tailed supplier growth swamping the mean. A rank-based rule would need its own pre-registration, and these years have now been seen.
- Window: the customer files first in 43% of pairs, a median 11 days ahead.

## 42. Customer-cut window trade (PREREG42, 2026-12-11)
- Events with a window, where the customer reported first: 84 cuts and 97 growth events. With supplier prices: 36 and 37.
- Positions taken: screen period 27 short and 25 long; hold-out 6 short and 7 long.
- Short book: 2010-18 −4.1% a year (t −0.45), REJECT. 2019- +5.4% (t 1.53), UNDETERMINED.
- Long-short: 2010-18 −1.8% (t −0.32). 2019- +6.9% (t 1.89), CONTINUE under the standard, but on 13 positions only.
- Placebos earned nothing.
- Event CARs before costs are not different from zero in the screen period: cut +1.0% (t 0.3), growth +1.3% (t 0.4).
- Reading: underpowered. The screen shows no effect, and the hold-out result rests on 13 trades.

## 43. Human-drive strategies vs an ISA proxy (PREREG43, 2026-12-15)
- ISA proxy (S&P 500 total return), Sharpe over T-bills: 0.51 (1988-), 0.75 (2013-), 0.60 (2018-), 0.86 (2023-).
- Hold-out Sharpe of each strategy, against the ISA proxy over the same days:

| Strategy | Hold-out Sharpe | ISA proxy, same days |
|---|---|---|
| H01 CAPE allocation | 0.80 | 0.75 |
| H03 hidden-Markov regime | 0.81 | 0.75 |
| 10-month moving average | 0.63 | 0.75 |
| H02 panic overlay | 0.40 | 0.75 |
| H10 gold trend | 0.34 | 0.77 |
| H11 gifting season | 0.30 | 0.75 |
| H08 contagion fade | −0.08 | 0.63 |
| H12 drift book | −0.41 | 0.63 |
| H12 flow book | −0.57 | 0.63 |

- None beats 1.3. None lifts the ISA proxy's Sharpe by 0.10. The best gains are +0.06 (H03) and +0.05 (H01).
- H09 did not run: FRED timed out from GitHub.
- Addendum (descriptive, not a decision): Sharpe over T-bills since December 2024, the window of Harry's ISA figure of 1.3.
  - Index proxies: S&P 500 total return 0.30, SPY in GBP 0.29, FTSE All-World 0.53, FTSE 100 0.78.
  - Strategies: H01 0.33, H03 −0.10.
  - Over 2 years the 90% range on any Sharpe is about ±1.2.

## 44. CFO style vs genuine concern, and leaks (PREREG44, 2026-12-16)
- Data: 202,869 MD&As (10-Ks 1997-2024); CFO names from signatures on 69,449 of them; 686 CFO moves between firms, 420 usable.
- **Style transfer.** After a move, the new firm's wording moves part of the way towards the CFO's old firm, beyond a same-industry placebo.
  - Style features: 19 of 26 pass. Sentence length +0.14, word length +0.10, passive voice +0.09, function words +0.04 to +0.11.
  - Concern features: 7 of 13 pass. Mean share +0.05, concern index +0.09; "going concern" +0.19, which is likely distressed-firm CFOs moving to distressed firms.
  - The CFO carries roughly 5-15% of the wording gap; the firm and its industry carry the rest.
- **Phrase transport.** 2.37% of the old firm's distinctive 5-word phrases appear at the new firm after arrival, against 0.36% for a random same-industry firm (t 4.66, 414 movers). CFOs bring their phrasing with them.
- **Leaks.**
  - The concern level and the firm's change in concern predict adverse 8-Ks next year in both periods (t 2-4). AUC is only about 0.55 overall (0.68 for bankruptcy).
  - Departures from a CFO's *own* norm add 0.004 (concern) and 0.001 (style) to out-of-sample AUC. Pre-registered verdict: NO leak.
  - Stable terms:
    - sentences longer than the CFO's usual (t 4.1 train, 2.5 test) precede trouble;
    - concern *above* the CFO's own norm, given the level, carries a negative sign (CFOs who are habitually cautious over-warn);
    - first-person use (test period only).

## 45. 10,000 generated strategies (PREREG45, 2026-12-21)
- 9,900 evaluated across 12 families on 82 French daily portfolio and factor series (screen 1963-2004, hold-out 2005-) and 41 ETFs (screen to 2014, hold-out 2015-). Costs included.
- **Screen:** 31% reached t ≥ 1.645 (5% expected by chance). 1,258 survived the 10% false-discovery control plus a t ≥ 3 hurdle. Much of this is the equity premium earned by long/flat rules, plus stale-price autocorrelation in old small-cap portfolios (e.g. a small-value moving-average rule with screen t 11).
- **Hold-out:**
  - Survivors' mean Sharpe fell from 0.95 to 0.06: 709 REJECT, 508 UNDETERMINED, 41 CONTINUE.
  - The top 1% by screen averaged −0.09 on the hold-out.
  - Rank correlation of screen and hold-out Sharpe among strategies with a positive screen Sharpe: 0.09.
- **The 41 CONTINUE** are almost all long/flat timing rules on equity portfolios, with hold-out Sharpe 0.50-0.79. They were not benchmarked against buy-and-hold of the same asset, which carries most of that Sharpe.
- **Bar:** no strategy has a hold-out 90% lower bound above 1.3. The highest lower bound of all 9,900 is 0.59.

## 46. Distress as a self-exciting cascade (PREREG46, 2026-12-22)
- A marked Hawkes model, fitted by expectation-maximisation on 77,940 adverse 8-K events in 2005-2013 (147k events, 19k firms in all).
- **Structure.** Cascades are real but short and sub-critical: half-life 34 days, branching ratio 0.28. Main transitions per event:
  - bankruptcy → further bankruptcy filings 0.27, agreement terminations 0.08;
  - debt acceleration → acceleration 0.20, delisting notice 0.06, bankruptcy 0.04;
  - restatement → delisting notice 0.06, auditor change 0.02;
  - delisting notice → delisting notice 0.28.
- **No contagion.** Industry peers and customer/supplier links add nothing: their fitted rates are 0.
- **Test 1, likelihood on 2015-2024:** self-excitation beats Poisson by +0.26 nats per event (PASS); the network adds 0.000 (FAIL).
- **Test 2, forecasting a severe event within a year:**
  - counts of recent events, AUC 0.722;
  - model alone 0.647;
  - counts + model 0.696;
  - FAIL. The 34-day cascade decays well within a one-year horizon. Persistent fragility (how often bad events happen at a firm) carries the information, not the cascade dynamics.
- **Test 3, price:** low-risk minus high-risk fifth, −40% a year (t −1.6), REJECT. Uninformative: the universe holds current listings only, so the high-risk firms in it are the ones that survived.

## 47. Cross-domain conjunction engine (PREREG47, 2026-12-22)
- 45 conditions in 6 domains (price, filed events, MD&A language and CFO habits, point-in-time accounts, supply-chain and industry contagion, macro). That gives 9,055 single, pair and triple rules across domains.
- Universe: 2,802 FNSPID-priced firms with CIKs. Only 836 rules had enough names to test (≥ 36 screen and ≥ 24 hold-out months with ≥ 5 firms).
- **Screen:** 31 survivors (10% FDR and |t| ≥ 3), against 11 on shuffled outcomes.
- **Hold-out 2017-2023:** 19 CONTINUE, 6 UNDETERMINED, 6 REJECT. Persistence is much higher than in study 45: rank correlation 0.40, and the top 1% averaged 0.83.
- **But every CONTINUE survivor is "long stocks under $5" plus a filter.** "Price under $5" alone earned a hold-out Sharpe of 1.06 (+30% a year). The best conjunction, under $5 plus top-fifth MD&A concern, reached 1.40 (range 0.77 to 2.02).
  - In a current-listings universe this is the classic survivorship artefact: penny stocks that failed are missing. The pre-registration flagged it in advance.
  - The extra conditions add returns within noise of the under-$5 base.
- Every survivor that does not involve price under $5 is UNDETERMINED or REJECT on the hold-out.
- **Bars:** "novel edge" counted 18, all penny-stock based; none credible. Hold-out lower bound above 1.3: 0.

## 48. Gap loop iteration 1: survivorship-free filing aggregates → industry ETFs and markets (PREREG48, 2026-12-30)
- 101 tests: 16 cross-sectional across 16 industry ETFs, and 85 time-series on SPY, IWM, HYG−IEF, TLT and IWM−SPY. Signals were built from all filers, including firms that later died: 8-K rates by item, a small-filer distress rate, aggregate accounts, and MD&A language.
- **One survivor:** industries whose filers lengthen payables underperform the next month. Screen t −3.8, trading Sharpe 1.69 over 2011-2015. Hold-out t 0.07, Sharpe 0.01: UNDETERMINED, effectively nothing.
- Hold-out tests keeping their sign with t ≥ 2: 4 of 101, against 2.3 expected by chance.
- **Literature check on the survivor:**
  - Firm-level payment *timeliness* from private trade-credit data predicts returns: a sudden delay → lower returns ("Show me the receipts", JFE; Hirshleifer, Li, Lourie & Ruchti, NBER 25553).
  - Firm-level trade credit ratio predicts returns (Goto, Xiao & Xu 2015).
  - Reported payables days are a noisy proxy for the private payment data that carries the signal. This matches studies 40 and 48.
- **Loop decision: BIN** the filings-aggregate → ETF branch.

## 49. Gap engine: 50,000 generated hypotheses with steering (PREREG49, 2026-12-30)
- **Grammar:** 83 public filing features (8-K items, MD&A, 10-K sections, point-in-time accounts) × transforms × combinations × regimes × horizons × targets.
  - Targets: French 49 industries (survivorship-free) and six factors.
  - Each hypothesis is judged on six-factor alpha and has a null twin: its own weights shifted in time.
- **Calibration on simulated returns, real features:**
  - noise → BIN;
  - planted 8-K edge at IR 1.4 → missed;
  - planted 8-K edge at IR 4.2 → found;
  - planted MD&A edge at IR 1.5 → found.
  - Resolving power is therefore about IR 1.5 on long-history features. Smaller 8-K edges cannot be seen, however many loops run.
- **Run 1 void:** P&L and factors were misaligned by one month, so mostly-long market rules looked like alpha (null twins passed validation 59%). The lockbox was never loaded. Fixed with a start-up self-test (amendment 1).
- **Corrected run, 50,000 hypotheses:**
  - Discovery passes: real 303, null twins 394.
  - Validation 2015-19: real 5.6%, null 9.8%. Cluster-bootstrap P(real ≤ null) 0.94.
  - Discovery t vs validation t correlation: −0.16.
  - Effective independent bets: about 570.
- **Steering learned nothing:**
  - Even-year confirmation (years the steering never saw): steered 4.0% vs uniform 3.1%, Fisher p 0.13. Both are below the null twins' rates.
  - Steered vs uniform validation: 5.7% vs 5.0%.
- **Engine decision: BIN.** The lockbox (2020+) stays closed.
- Lesson for any "loop thousands of times" design: steering on discovery data re-uses the same lucky months, so it amplifies noise (seen in the smoke tests). Iteration count is not progress. The validation hit rate against null twins is the only honest gauge, and it was flat.
