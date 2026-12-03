# Real-data test results (3 Dec 2026)

Data: public GitHub mirrors. S&P 500 members 2013-02 to 2018-02 (477 stocks), DJIA 2006-2017 (31 stocks), VIX daily.
Run: `python research/real_data_tests.py <sp500_csv> <djia_csv> <vix_csv>`. Pass marks were fixed before running.

| Test | Result | Verdict |
|---|---|---|
| T1 Snap-back return rises with VIX, S&P 2013-18 | slope t = -0.85 | FAIL |
| T1 Snap-back return rises with VIX, DJIA 2006-17 | slope t = 2.20, placebo p = 0.000; 8.7 bps/day when VIX >= 20, break-even cost 3 bps per $ traded | PASS (but about break-even after costs) |
| T2 Fading 3-sigma moves, next-open entry | No fade. Large moves kept going: DJIA drops fell a further 14 bps next day (t = -2.2) | FAIL |
| T2 Fade stronger on stressed days | Not significant in either panel | FAIL |
| T3 Direction model vs majority baseline (120 stocks, unseen days) | lift -0.57 pts | FAIL |
| T4 Placebo: same model on time-shuffled prices | lift +0.06 pts, t = 0.63 | PASS (harness does not invent edge) |
| T5 Dislocation module's reversion classifier vs base rate | lift -0.57 pts, 38% of stocks positive | FAIL |
| T6 Spread estimator on large caps | 79 bps before fix, 17 bps after; true is a few bps | FAIL (fixed ordering bug; still an upper bound) |

Not tested (no data reachable): cash-need fade, repo signals, small caps, delisted companies, borrow costs.
Limits: large caps, survivors only, no news filter.
