# PREREG49: Gap engine, an automated loop of tens of thousands of hypotheses (written 30 Dec 2026, before any run)

## Question
Can an automated generate → test → steer loop over our public filings data find an edge that survives fresh data, and does steering the loop make later hypotheses better than random ones?

## Why this design
Study 45 showed that testing 10,000 strategies and keeping the best gives Sharpe ratios that collapse out of sample (0.95 → 0.06). Running tens of thousands more is only useful if:
1. every hypothesis carries its own null, so we know how many passes luck alone would produce;
2. the steering uses discovery data only, so the validation and lockbox years never leak into the choice of what to test;
3. the measure of "going in the right direction" is the validation hit rate against chance, not the number of discovery passes.

## Data (all public, no client data)
- Targets: Ken French 49 industry portfolios (value- and equal-weighted, monthly) and the factors Mkt-RF, SMB, HML, RMW, CMA, Mom. These include firms that later died, so there is no survivorship bias.
- Signals, built point-in-time from our committed files:
  - 8-K item rates by industry: about 25 item codes, CFO departures, all 8-Ks and active filers. Filer-months with the item in the last 3 months ÷ filers active in the last 12 months. Available from 2005.
  - MD&A features from research/data/cfo/filings_features.csv.gz, plus a new-CFO share (industry mean). A filing labelled `year` is treated as known only from 30 June of year+1, whichever convention the source uses.
  - 10-K section counts from research/data/tenk_language.csv.gz, per 10,000 characters, with the same availability rule.
  - Accounts from research/data/supplier/fund_q.csv.gz: DPO, DSO, AP/AR/revenue/COGS year-on-year growth, gross margin and its change, DSO − DPO, AP growth − revenue growth, and AR growth − revenue growth. Dated by acceptance time. Industry median of filings accepted in the last 120 days, with at least 10 firms.
  - Industries are mapped by current SIC to French's Siccodes49 definitions. Using today's SIC is a small, disclosed look-ahead.
  - Every feature also exists as an all-industry aggregate for the time-series tests.

## Hypothesis grammar
A hypothesis is a combination of:
- feature (or two features);
- transform: level, 3-month change, 12-month change, or surprise against its own trailing 36 months (annual features take level and 12-month change only);
- combination: single, a+b, a−b, or "a only where b is in the top half";
- neutralisation: none, or the industry's 12-1 month momentum removed;
- regime gate: all months, high market volatility, low volatility, market down over 12 months, or up;
- holding horizon: 1, 3, 6 or 12 months, in overlapping cohorts;
- target: cross-section of the 49 industries (value- or equal-weighted, rank weights, dollar-neutral, gross 2), or time-series of one factor using the aggregate signal.

The sign is free in discovery and fixed from then on. Costs are 10 bps per unit of turnover.

## Periods
| Period | Use |
|---|---|
| Discovery: start of data to Dec 2014 | Every hypothesis |
| Validation: Jan 2015 to Dec 2019 | Only hypotheses that pass discovery |
| Lockbox: Jan 2020 to latest | Opened once, for the frozen shortlist only, in a separate run |

The run stage cuts returns at Dec 2019 in code.

Disclosure: PREREG48 already used 2016–2025 for about 100 related 8-K/accounts signals on ETFs. The lockbox is fresh for everything except those analogues.

## Each hypothesis
- The statistic is **alpha after the six factors** (Mkt-RF, SMB, HML, RMW, CMA, Mom), on net monthly P&L:
  - Newey-West t with lags 3 + horizon and a small-sample factor n/(n−k);
  - information ratio = alpha ÷ residual standard deviation × √12.
  - Raw Sharpe is also recorded.
- Discovery is split into **odd and even calendar years**:
  - odd years choose the sign and are the only data the steering sees;
  - even years confirm.
- A null twin: the same weights circularly shifted by 12 months or more *within the signal's own live span*, so it has the same length and window. The twin goes through every gate the real one does.

## Gates
- Discovery pass: odd-year t ≥ 2.0, even-year t ≥ 2.0 with the same sign, full-discovery IR ≥ 0.5, and at least 72 live months.
- Validation pass: same sign, alpha t ≥ 2.0 and IR ≥ 0.3. Under no edge, about 2.3% of discovery passers would clear this by chance.
- Shortlist: validation passers ranked by validation t, added greedily only if the validation-return correlation with those already chosen is below 0.6. At most 10. Frozen and committed before the lockbox run.
- Lockbox verdicts:
  - each item judged by DECISIONS.md, with Holm correction across the shortlist;
  - the equal-weight shortlist portfolio compared with the 1.3 benchmark;
  - fewer than 36 lockbox months → UNDETERMINED.

## Steering
- Batches of 1,000; 50 batches (50,000 hypotheses).
- Batches 1–5 are drawn uniformly. These are the control.
- From batch 6, each grammar value is scored by the mean odd-year t² of real hypotheses minus that of their null twins. Grammar values are target, combination, regime, horizon, neutralisation, and the base signal (feature × transform × cross-section or time-series).
- Values are sampled with probability ∝ exp(score / 2), mixed with 30% uniform exploration. Duplicates are skipped.

## Measures of direction (reported every batch and at the end)
1. Discovery: real passes vs null-twin passes. The estimated false discovery share is null ÷ real.
2. Validation hit rate of real discovery passers vs:
   - null-twin passers through the same validation gate;
   - the 2.3% theoretical rate.
   Binomial p is reported.
3. Steering learning: the even-year confirmation rate of odd-year passers, steered vs uniform (Fisher p < 0.05). The steering never sees even years. Validation hit rates steered vs uniform are also reported.
4. Correlation of discovery t with validation t across all validated hypotheses.
5. Effective number of independent tests, from the eigenvalues of 2,000 sampled discovery return series.

## Calibration (runs first, in the same job)
The whole loop runs on simulated returns with the real features: 10 batches per case.
- Pure noise must give BIN, or the real run is aborted.
- Planted signals measure power:
  - 8-K 5.02 12-month change at two strengths;
  - MD&A going-concern level at one strength.

## Design changes made before any real return was loaded
These came from smoke tests on simulated returns, so no real result influenced them:
1. **Raw return → six-factor alpha.** On noise, time-series signals that sat on one side collected the factor's drift and "passed".
2. **Null twin shifted within the live span.** Short-history accounts features had inflated t-statistics that the old twin did not share.
3. **Steering on odd years, confirmation on even years.** Steering on full discovery re-used the same lucky months: steered batches passed 5–8 times more often than their null twins on pure noise.
4. **Steering by base signal, τ 0.5 → 2.**

Local smoke results with a fake industry map:
- noise → BIN;
- 8-K plant at IR 1.0 → missed;
- 8-K plant at IR 3.7 → found;
- MD&A plant at IR 1.35 → found, ranked 1st of 480 by steering.

The engine therefore cannot detect an 8-K-based edge of about IR 1 with 8 discovery years, however many hypotheses it runs.

## Decision
- **Engine BIN:** the validation hit rate of real passers is not above both the null-twin rate and 2.3% (binomial p ≥ 0.05). Nothing goes to the lockbox: the engine finds nothing beyond luck in this data.
- **Engine CONTINUE:** the hit rate beats both (p < 0.05). The shortlist goes to the lockbox. Any item reaching CONTINUE in the lockbox is literature-checked ("is this already known?") before any paper trade.
- **Steering:** judged separately by measure 3.

## Not tested here
Single-stock signals (our stock prices have survivorship bias), intraday data, and anything needing private data.

## Amendment 1 (30 Dec 2026, after run 1, before any lockbox data was loaded)
**Run 1 (Actions run 52656124604) is void.** Its rule-based verdict was CONTINUE, but a bug caused it:
- The P&L for month t+1 was stored at month t and regressed on month t's factor returns. The six-factor adjustment therefore removed nothing.
- Market-timing rules that were mostly long in 2015–19 showed as alpha. Null twins on the market target passed validation 59% of the time, against 2.3% expected; on the industry cross-section, 1%.
- Its outputs are kept as `research/out/engine_*_VOID_run1.*`.
- The lockbox years were never loaded: the run stage cuts returns at Dec 2019.

Changes. The grammar, seed, gates and steering are unchanged, so the rerun cannot be tuned to run 1's passers.
1. P&L is stored at the month it is earned, and the costs of a trade are charged in the next month. A self-test runs at start-up: static market exposure must show alpha t ≈ 0, or the run aborts.
2. The engine decision no longer uses a binomial test, which assumed independent hypotheses (the sample had about 23 independent bets per 2,000). It now uses a bootstrap over base-signal clusters (feature × transform × cross-section or time-series), 2,000 draws. CONTINUE needs P(real hit rate ≤ null-twin rate) < 0.05 and a hit rate above 2.3%.
3. Lockbox: each rule's lockbox t is also compared with 500 shifts of its own weights within its live span. CONTINUE additionally needs empirical p < 0.05.

Disclosure: run 1 showed which hypotheses passed validation in 2015–19. The rerun uses the same seed, so validation is no longer untouched in a strict sense. It is still untouched by any choice: nothing in the design was changed in response to which rules passed.
