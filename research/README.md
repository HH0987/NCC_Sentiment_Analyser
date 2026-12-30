# Research programme

Each study has a pre-registration (`prereg/`), one or more scripts (`studies/`), outputs (`out/`) and an entry in the dated log (`reports/RESULTS.md`). The method is in [../docs/METHOD.md](../docs/METHOD.md); the summary is in [../docs/FINDINGS.md](../docs/FINDINGS.md).

## Layout

| Folder | Contents |
|---|---|
| `prereg/` | `PREREG01.md` to `PREREG36.md`: rules written before each run, with dated amendments. Kept exactly as written, so file paths inside them refer to the layout at the time (scripts were then in `research/`). |
| `studies/` | One script per study, plus shared helpers (`battery.py`, `lab.py`, `filing_scan.py`, `dislocation_news.py`, `headline_types.py`). Run from the repository root, e.g. `python research/studies/trend.py screen`. |
| `out/` | Outputs: tables (`.md`, `.csv`) and run logs. `out/results_fund/`, `out/results_broad/` hold the fundamentals batteries run on a home machine. |
| `reports/` | `RESULTS.md` (dated log of every run), `DECISIONS.md` (decision standard and verdicts), `RESCORE.md` (all stored batteries re-scored), `STOCKTAKE.md` (8 Dec review), `attempts.csv` (run ledger). |
| `data/` | Small public reference files: point-in-time S&P 500 membership, member lists, sectors, NY Fed rates. |
| `run_request.txt` | Writing a job name here and pushing runs a study on GitHub Actions (see `.github/workflows/research.yml`). |

## Studies

Verdicts use the standard in `reports/DECISIONS.md` where it applies. "Seen" data had been used before for that idea; "unseen" had not.

| # | Study | Script | Outcome |
|---|---|---|---|
| 01 | Small-cap forced moves: buy drops, short jumps | `smallcap_tests.py` | Short jumps real (t 2.3) but far below cost. Fail |
| 02 | Funding stress and snap-back on 2018-26 | `funding_tests.py` | Right sign, below the mark. Fail |
| 03 | 18 published strategies | `battery.py`, `battery_fresh.py` | None passed both screens |
| 04 | 113 price strategies | `battery100.py`, `battery100_fresh.py` | None passed both screens |
| 05 | One market risk-on rule | `risk_on.py` | Fail |
| 06 | 119 fundamental strategies | `battery_fund.py` | One promoted (profit backed by cash); failed on 2023-26 |
| 07 | Same, within sectors | `battery_fund.py --sector-neutral` | None promoted |
| 08 | Two macro-switched rules on 2023-26 | `battery_fund.py --confirm-only` | Fail |
| 09 | Banks and smaller companies | `battery_broad.py` | None promoted |
| 10 | Month-end stock/bond rebalancing | `month_end_flow.py` | Passed 2005-17, failed 2018-26 |
| 11 | Index-addition reversal | `index_flow.py` | Fail; run-up before the date noted |
| 12 | ML on 108 fundamental features | `ml_combine.py` | Below the mark (t 1.40); rejected on 2020-26 |
| 13 | Twelve-theme model | `ml_themes.py` | Fail |
| 14 | Trend following, ten asset classes | `trend.py` | Positive but no better than holding |
| 15 | Rand flows: bond coupons and dividend fixings | `rand_flow.py` | Reject |
| 16 | Month-end coupon dates on unseen data | `rand_flow.py monthend` | Gap repeated; not tradable |
| 17 | Same pattern in other currencies | `rand_flow.py placebo` | Coupon explanation fails |
| 18 | Dollar index before 2004 | `rand_flow.py dollar` | Inconclusive; set aside |
| 19 | Dividend dates in single stocks | `dividend_flow.py` | Reject (9,365 events, no effect) |
| 20 | Treasury auction cycle | `auction_flow.py` | Narrow fail; negative on 2018-26 |
| 21 | Auction rebound by dealer share | `auction_flow.py cond_screen` | Fail |
| 22 | Balance-sheet scarcity model | `scarcity.py` | Continue on 2005-17, reject on 2018-26 |
| 23 | One-week reversal at realistic costs | `reversal_costs.py` | Reject on unseen periods, even before costs |
| 24 | Opening the last locked periods | `ml_combine.py`, `trend.py`, `index_flow.py` | Nothing passed |
| 25 | Random feature search with hold-out | `random_search.py` | Back-test winners did not persist |
| 26 | Every filing figure vs next month | `filing_scan.py` | No stable correlation (800 features) |
| 27 | Four five-step chains | `chains.py` | Business links hold; no profit |
| 28 | Step 4 tested for 24 chains | `step4.py` | None holds |
| 29 | Refinancing beyond the forecast window | `long_horizon.py` | Passed, but driven by a different variable; unconfirmed |
| 30 | That variable in smaller companies | `small_lowrate.py` (needs local caches) | Fail |
| 31 | 150 decision trees of rising complexity | `trees.py` | One survivor, chance level |
| 32 | Luck checks on the survivor | `trees_check.py`, `trees_check2.py` | Closed |
| 33 | Sharp moves with and without news | `dislocation_news.py` | Reject |
| 34 | Headline type, treasury content, tone | `headline_test.py`, `headline_types.py` | Reject |
| 35 | Headline tests on smaller companies | `small_news.py` | Payout rise and tone pass statistically; not tradable |
| 36 | Payout rise, 20-day hold, 2020-23 | `payout_holdout.py` | Did not carry forward |
| 37 | Returns before and after publication, 21 series | `publication_split.py` | Average fall of 74% after publication; nothing CONTINUE afterwards |
| 38 | Event diary vs daily P&L of 9 strategies | `event_diary.py` | Calendar explains nothing; only VIX shock days concentrate variance |
| 39 | Information diary (surprises, 8-K flow, state, other markets) vs daily P&L | `info_diary.py` | Diary R² ≈ 0 out of sample; other markets explain 61% of the market only |
| 40 | Customers stretching payables → short dependent suppliers | `supplier_squeeze.py` | No business link, no profit; rejected |
| 41 | Revenue pass-through, customer → supplier | `supplier_revenue.py` | OLS: no link; medians: roughly proportional (exploratory) |
| 42 | Customer-cut window trade (short supplier until it reports) | `supplier_cut.py` | Underpowered: screen nothing; hold-out 13 trades; paper trade forward |
| 43 | Human-drive strategies vs ISA proxy | `human_drives.py` | None beats 1.3 or improves the ISA; CAPE and regime ≈ ISA Sharpe |
| 44 | CFO style vs genuine concern, and leaks | `cfo_style.py` | Style real but small (5-15%); phrases travel with CFO; no useful leak |
| 45 | 10,000 generated strategies, 12 families | `strategy_factory.py` | 1,258 screen survivors → hold-out Sharpe 0.06; nothing near 1.3 |
| 46 | Marked, networked Hawkes model of distress cascades | `hawkes_events.py` | Cascades real but 34-day half-life; no contagion; no forecast gain |
| 47 | Cross-domain conjunction engine (9,055 rules, 6 domains) | `conjunction_engine.py` | Only long-penny-stock rules survive: survivorship artefact |
| 48 | Gap loop 1: filing aggregates → industry ETFs, credit, rates | `gap_loop1.py` | 1 screen survivor (payables), dead on hold-out; branch binned |
| 49 | Gap engine: 50,000 steered hypotheses, filings → French industries/factors | `gap_engine.py` | Calibrated (finds IR ≥ ~1.5); real run BIN; steering learned nothing; run 1 voided (alignment bug) |

Other scripts: `real_data_tests.py` (first real-data checks of the pipeline), `liquid_snapback.py` and `liquid_gradient.py` (exploratory checks behind 01-02), `rescore.py` (re-scores all batteries), `news_describe.py` (describes the news archive), `sec_probe.py` (SEC access check), `lab.py` (the first interactive strategy lab; superseded by `ncc/lab.py`).
