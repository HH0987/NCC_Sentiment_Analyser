# PREREG43 — Human-drive strategies vs an ISA proxy (S&P 500 total return)

- CAPE download failed: HTTPSConnectionPool(host='www.multpl.com', port=443): Max retries exceeded with url: /shiller-pe/table/by-month (Caused by NewConnectionError("HTTPSConnection(host='www.multpl.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused"))
- H02: 33 month-ends with VIX ≥ 30
- H03: equities held 71% of days since 1995
- FRED CSUSHPINSA failed: HTTPSConnectionPool(host='fred.stlouisfed.org', port=443): Read timed out. (read timeout=60)
- Stock books: 780 stocks; 8-K table ends 2025-07-17
- H12 drift book (follow earnings shocks): 16296 positions
- H12 flow book (fade non-earnings shocks): 33995 positions
- H08: 44 bad-news events with a ≥5% idiosyncratic fall
- H08 contagion fade (buy hit peers): 104 positions

## The bar

ISA proxy Sharpe (excess of T-bills): 1988-2026 0.51; 2013- 0.75; 2018- 0.60; 2023- 0.86.

## Results (hold-out: 2013- for index strategies, 2018 to mid-2025 for stock books)

| Strategy | Type | Screen Sharpe | Hold-out Sharpe (90% range) | Hold-out annual (excess) | Correlation with ISA | Weight chosen on screen | ISA alone, same days | ISA + strategy | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| H02 Panic overlay (vs ISA) | overlay | 0.42 | 0.40 (-0.02 to 0.86) | +1.9% | 0.56 | 2 | 0.75 | 0.70 | UNDETERMINED |
| H03 Regime (hidden Markov) | portfolio | 0.82 | 0.81 (0.38 to 1.26) | +9.8% | 0.71 | 1 | 0.75 | 0.81 | CONTINUE |
| 10-month moving average (comparison) | portfolio | 0.68 | 0.63 (0.23 to 1.11) | +7.9% | 0.74 | 1 | 0.75 | 0.63 | CONTINUE |
| H10 Gold trend | portfolio | 0.66 | 0.34 (-0.08 to 0.80) | +4.9% | 0.07 | 0.9 | 0.77 | 0.44 | UNDETERMINED |
| H11 Gifting season (XRT − SPY) | overlay | -0.25 | 0.30 (-0.12 to 0.76) | +2.1% | 0.01 | 0 | 0.75 | 0.75 | UNDETERMINED |
| H12 Drift book (follow earnings shocks) | overlay | 0.03 | -0.41 (-1.04 to 0.16) | -3.1% | 0.05 | 0 | 0.63 | 0.63 | REJECT |
| H12 Flow book (fade non-earnings shocks) | overlay | -0.22 | -0.57 (-1.20 to 0.00) | -5.3% | 0.09 | 0 | 0.63 | 0.63 | REJECT |
| H08 Contagion fade | overlay | 0.02 | -0.08 (-0.69 to 0.51) | -1.3% | 0.02 | 0 | 0.63 | 0.63 | UNDETERMINED |

Overlay rows show the overlay's own return (a self-financing book) and ISA + k × book. Portfolio rows show (1 − w) × ISA + w × strategy.

## Decision

- H02 Panic overlay (vs ISA): beats the 1.3 bar alone: no; improves the ISA: no (-0.05 Sharpe)
- H03 Regime (hidden Markov): beats the 1.3 bar alone: no; improves the ISA: no (0.06 Sharpe)
- 10-month moving average (comparison): beats the 1.3 bar alone: no; improves the ISA: no (-0.13 Sharpe)
- H10 Gold trend: beats the 1.3 bar alone: no; improves the ISA: no (-0.33 Sharpe)
- H11 Gifting season (XRT − SPY): beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)
- H12 Drift book (follow earnings shocks): beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)
- H12 Flow book (fade non-earnings shocks): beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)
- H08 Contagion fade: beats the 1.3 bar alone: no; improves the ISA: no (0.00 Sharpe)