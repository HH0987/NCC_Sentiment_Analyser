# PREREG43 — Human-drive strategies vs an ISA proxy (S&P 500 total return)

- CAPE from multpl failed (ConnectionError); trying the Shiller data mirror on GitHub (datasets/s-and-p-500)
- CAPE (Shiller mirror): 1752 months, 1881-01-01 to 2026-12-01, latest 38.3
- H02: 33 month-ends with VIX ≥ 30
- H03: equities held 71% of days since 1995
- FRED CSUSHPINSA attempt 1 failed: ReadTimeout
- FRED CSUSHPINSA attempt 2 failed: ReadTimeout
- FRED CSUSHPINSA attempt 3 failed: ReadTimeout
- FRED CSUSHPINSA attempt 4 failed: ReadTimeout
- Stock books: 780 stocks; 8-K table ends 2025-07-17
- H12 drift book (follow earnings shocks): 16296 positions
- H12 flow book (fade non-earnings shocks): 33995 positions
- H08: 44 bad-news events with a ≥5% idiosyncratic fall
- H08 contagion fade (buy hit peers): 104 positions

## The bar

ISA proxy Sharpe (excess of T-bills): 1988-2026 0.51; 2013- 0.75; 2018- 0.59; 2023- 0.85.

## Results (hold-out: 2013- for index strategies, 2018 to mid-2025 for stock books)

| Strategy | Type | Screen Sharpe | Hold-out Sharpe (90% range) | Hold-out annual (excess) | Correlation with ISA | Weight chosen on screen | ISA alone, same days | ISA + strategy | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| H01 CAPE allocation | portfolio | 0.43 | 0.80 (0.44 to 1.32) | +3.9% | 1.00 | 1 | 0.75 | 0.80 | CONTINUE |
| H02 Panic overlay (vs ISA) | overlay | 0.42 | 0.40 (-0.02 to 0.86) | +1.9% | 0.56 | 2 | 0.75 | 0.70 | UNDETERMINED |
| H03 Regime (hidden Markov) | portfolio | 0.82 | 0.81 (0.38 to 1.26) | +9.8% | 0.71 | 1 | 0.75 | 0.81 | CONTINUE |
| 10-month moving average (comparison) | portfolio | 0.68 | 0.63 (0.23 to 1.11) | +7.9% | 0.74 | 1 | 0.75 | 0.63 | CONTINUE |
| H11 Gifting season (XRT − SPY) | overlay | -0.25 | 0.30 (-0.12 to 0.76) | +2.0% | 0.01 | 0 | 0.75 | 0.75 | UNDETERMINED |
| H12 Drift book (follow earnings shocks) | overlay | 0.03 | -0.41 (-1.04 to 0.16) | -3.1% | 0.05 | 0 | 0.63 | 0.63 | REJECT |
| H12 Flow book (fade non-earnings shocks) | overlay | -0.22 | -0.57 (-1.20 to 0.00) | -5.3% | 0.09 | 0 | 0.63 | 0.63 | REJECT |
| H08 Contagion fade | overlay | 0.02 | -0.08 (-0.69 to 0.51) | -1.3% | 0.02 | 0 | 0.63 | 0.63 | UNDETERMINED |

Overlay rows show the overlay's own return (a self-financing book) and ISA + k × book. Portfolio rows show (1 − w) × ISA + w × strategy.

## Decision

- H01 CAPE allocation: beats the 1.3 bar alone: no; improves the ISA: no (0.05 Sharpe)
- H02 Panic overlay (vs ISA): beats the 1.3 bar alone: no; improves the ISA: no (-0.05 Sharpe)
- H03 Regime (hidden Markov): beats the 1.3 bar alone: no; improves the ISA: no (0.06 Sharpe)
- 10-month moving average (comparison): beats the 1.3 bar alone: no; improves the ISA: no (-0.12 Sharpe)
- H11 Gifting season (XRT − SPY): beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)
- H12 Drift book (follow earnings shocks): beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)
- H12 Flow book (fade non-earnings shocks): beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)
- H08 Contagion fade: beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)

## Since December 2024 (the ISA's window; descriptive only)

UK funds use USD T-bills as the cash rate here, for comparability. A 2-year Sharpe has a 90% range of about ±1.2.

| Series | Sharpe | 90% range | Years |
|---|---|---|---|
| S&P 500 total return (USD) | 0.30 | -0.88 to 1.47 | 2.0 |
| S&P 500 (SPY) in GBP | 0.29 | -0.88 to 1.47 | 2.0 |
| FTSE All-World (VWRL, GBP) | 0.53 | -0.63 to 1.70 | 2.0 |
| FTSE 100 (ISF, GBP) | 0.78 | -0.39 to 1.94 | 2.0 |
| H01 CAPE allocation | 0.33 | -0.82 to 1.49 | 2.0 |
| H03 Regime (hidden Markov) | -0.10 | -1.26 to 1.05 | 2.0 |
| 10-month moving average (comparison) | 0.10 | -1.05 to 1.26 | 2.0 |
| H11 Gifting season (XRT − SPY) | 0.42 | -0.73 to 1.58 | 2.0 |
| H12 Drift book (follow earnings shocks) | -0.27 | -2.37 to 1.83 | 0.6 |
| H12 Flow book (fade non-earnings shocks) | 0.79 | -1.31 to 2.89 | 0.6 |