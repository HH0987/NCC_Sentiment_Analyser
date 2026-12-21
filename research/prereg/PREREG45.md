# PREREG45 — 10,000 generated strategies, with multiple-testing control

Written 2026-12-21, before the data for this run is downloaded. Study 25 ran a smaller random search, and its back-test winners did not persist. This run is larger and more diverse, with the protection against luck fixed in advance.

## Data
- **Portfolio source (Ken French, daily, from July 1963):** 49 industry portfolios, 25 size × book-to-market portfolios, and 8 factors (Mkt-RF, SMB, HML, RMW, CMA, Mom, ST_Rev, LT_Rev).
  - Screen: 1963-07 to 2004-12. Hold-out: 2005 to latest.
- **ETF source (Yahoo daily OHLCV, adjusted):** 41 ETFs:
  - US and country equity: SPY, QQQ, IWM, DIA, EFA, EEM, EWJ, EWG, EWU, EWZ, FXI, EWA, EWC, EWH, EWY, EWT;
  - bonds: TLT, IEF, SHY, LQD, HYG, TIP;
  - commodities: GLD, SLV, USO, UNG, DBA, DBC;
  - currencies: UUP, FXE, FXY;
  - US sectors: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY;
  - real estate: VNQ.
  - Plus ^VIX, and ^IRX for cash.
  - Screen: start to 2014-12. Hold-out: 2015 to latest.
- A strategy needs at least 5 years in each period.

## Execution and costs
- Signals use data to the close of day t. Positions earn from day t + 1.
- Long-only assets earn their return in excess of cash. Factors are already long-short.
- Cost per unit of turnover, each way: 3 bps for ETFs, 5 bps for portfolios and factors.
- Overnight and intraday strategies pay both legs every day.

## Grammar: 12 families, 834 strategies each (the last family takes the remainder), drawn at random without repeats (seed 45)
| Family | Parameters |
|---|---|
| F1 Time-series momentum | asset; lookback {5, 10, 21, 42, 63, 126, 189, 252}; skip {0, 5, 21}; long/short or long/flat; rebalance every {1, 5, 21} days |
| F2 Moving-average cross | asset; fast {5, 10, 20, 50}; slow {50, 100, 150, 200, 250} (fast < slow); long/short or long/flat |
| F3 Mean reversion | asset; z-score of price against its moving average over {5, 10, 21, 63}; entry \|z\| {1, 1.5, 2, 2.5}; hold {1, 3, 5, 10}; fade |
| F4 Breakout | asset; new N-day high → long, low → short, N {20, 55, 100, 250}; hold {5, 10, 21, 63} |
| F5 Cross-sectional | universe {49 industries, 25 size-value, 9 US sectors, 16 equity ETFs, all ETFs}; lookback {5, 21, 63, 126, 252}; skip {0, 5, 21}; top/bottom fraction {0.1, 0.2, 0.3}; momentum or reversal; hold {1, 5, 21, 63} |
| F6 Calendar | asset; long on: one weekday; turn of month (last k = 1-3 days to first m = 1-4 days); one calendar month; a 5-day block of the month; the day before a holiday |
| F7 Lead-lag | ordered pair of assets from one source; sign of X's past {1, 5, 21}-day return sets the position in Y for {1, 5, 21} days |
| F8 Pairs | pair from one source; z of the log price ratio over {21, 63, 126}; entry {1.5, 2}; hold {5, 21}; fade |
| F9 Volatility-managed | asset; position = 10% annual target / realised volatility over {21, 63, 126} days, capped at {1, 2} |
| F10 Regime filter | asset; hold only when VIX's (from 1990) or the asset's own 1-year percentile of 21-day volatility is below/above {20, 30, 50, 70, 80} |
| F11 Overnight / intraday (ETFs) | asset; overnight or intraday leg; always, after an up day, or after a down day |
| F12 Volume shock (ETFs) | asset; volume z over 63 days > {1.5, 2, 3}; trade with or against that day's return for {1, 5} days |

## Statistics and decision
- Each strategy gets a one-sided Newey-West t (5 lags) on the screen.
- **Survivors** must pass both:
  - Benjamini-Hochberg at a 10% false discovery rate across all 10,000;
  - the Harvey-Liu-Zhu hurdle, screen t ≥ 3.0.
- Survivors are scored on the hold-out with the DECISIONS.md standard (CONTINUE / UNDETERMINED / REJECT).
- **Persistence, for all strategies:**
  - rank correlation of screen and hold-out Sharpe;
  - mean hold-out Sharpe of the top 1%, top 10% and bottom 10% by screen Sharpe.
- **Beats the ISA bar:** a hold-out Sharpe whose 90% lower bound is above 1.3.

## Amendment 1 (2026-12-21, code fix only)
- The first run crashed on every 1-day-hold variant of F3 and F12: pandas forward-fill rejects a limit of 0. Those strategies were dropped from that run.
- With the fix, a 1-day hold uses the event day only.
- I read only the run log, not its results, before rerunning. The first run's output is in the commit history.
