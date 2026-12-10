# PREREG38 — Event diary and strategy P&L

- FOMC scheduled decisions per year: 2005:8, 2006:8, 2007:8, 2008:8, 2009:8, 2010:8, 2011:8, 2012:8, 2013:8, 2014:8, 2015:8, 2016:8, 2017:6, 2018:7, 2019:8, 2020:7, 2021:8, 2022:8, 2023:8, 2024:8, 2025:9, 2026:8
- BLS cpi unreachable (403 Client Error: Forbidden for url: https://www.bls.gov/bls/news-release/cpi.htm)
- BLS empsit unreachable (403 Client Error: Forbidden for url: https://www.bls.gov/bls/news-release/empsit.htm)
- Payrolls: using first Friday of each month (flagged rule)

Tags in the scheduled layer: Month end, Quarter end, Option expiry, Index rebalance, Pre-holiday, FOMC, Payrolls, Bond auction (10y, 30y), Peak earnings. Shock layer: Shock: VIX +20%, Shock: unscheduled FOMC.

## Union of the scheduled diary

| Strategy | Half | Days tagged | Variance share | Concentration | Worst 5% days tagged | P&L share | Mean on / off (bps) | t of gap | Verdict | With shocks |
|---|---|---|---|---|---|---|---|---|---|---|
| Market (Mkt-RF) | 2005-15 | 47% | 49% | 1.03 | 50% | 93% | 6.2 / 0.4 | 1.2 | NO | NO (55% var) |
| Market (Mkt-RF) | 2016- | 48% | 48% | 1.00 | 55% | 39% | 4.2 / 6.1 | -0.4 | NO | NO (59% var) |
| Size (SMB) | 2005-15 | 47% | 49% | 1.05 | 49% | -145% | -0.6 / 1.0 | -0.7 | NO | NO (51% var) |
| Size (SMB) | 2016- | 48% | 47% | 0.97 | 47% | -21% | 0.3 / -1.5 | 0.7 | NO | NO (48% var) |
| Value (HML) | 2005-15 | 47% | 47% | 0.99 | 46% | -779% | 2.0 / -2.0 | 1.6 | NO | NO (50% var) |
| Value (HML) | 2016- | 48% | 47% | 0.98 | 52% | -699% | -2.3 / 2.5 | -1.4 | NO | NO (50% var) |
| Profitability (RMW) | 2005-15 | 47% | 49% | 1.04 | 52% | -9% | -0.3 / 2.7 | -2.1 | NO | NO (51% var) |
| Profitability (RMW) | 2016- | 48% | 48% | 1.00 | 51% | -49% | -0.6 / 1.8 | -1.0 | NO | NO (49% var) |
| Investment (CMA) | 2005-15 | 47% | 48% | 1.03 | 54% | 62% | 0.2 / 0.1 | 0.1 | NO | NO (51% var) |
| Investment (CMA) | 2016- | 48% | 50% | 1.04 | 51% | 124% | 0.4 / -0.1 | 0.2 | NO | NO (52% var) |
| Momentum | 2005-15 | 47% | 46% | 0.98 | 59% | -147% | -3.6 / 5.4 | -2.4 | NO | NO (49% var) |
| Momentum | 2016- | 48% | 49% | 1.02 | 46% | -90% | -1.4 / 2.8 | -1.0 | NO | NO (51% var) |
| Short-term reversal | 2005-15 | 47% | 39% | 0.83 | 48% | -2% | -0.1 / 4.8 | -1.5 | NO | NO (43% var) |
| Short-term reversal | 2016- | 48% | 42% | 0.86 | 48% | 56% | 2.8 / 2.0 | 0.2 | NO | NO (46% var) |
| Long-term reversal | 2005-15 | 47% | 46% | 0.98 | 49% | 79% | -1.5 / -0.4 | -0.6 | NO | NO (49% var) |
| Long-term reversal | 2016- | 48% | 49% | 1.02 | 49% | 114% | -0.9 / 0.1 | -0.4 | NO | NO (52% var) |
| Trend (ours, net) | 2005-15 | 47% | 54% | 1.14 | 50% | 35% | 0.9 / 1.5 | -0.5 | NO | NO (57% var) |
| Trend (ours, net) | 2016- | 48% | 50% | 1.04 | 53% | -178% | -0.9 / 1.4 | -2.0 | NO | NO (57% var) |

P&L share can exceed 100% or be negative when the strategy's total P&L is small or negative.

## Drivers (variance ratio ≥ 1.5 in both halves, or same-sign mean with t ≥ 2 in both)

| Strategy | Tag | Days | Variance ratio (05-15 / 16-) | Mean bps (05-15 / 16-) | t (05-15 / 16-) | Driver |
|---|---|---|---|---|---|---|
| Market (Mkt-RF) | Shock: VIX +20% | 2% | 9.44 / 11.30 | -310.4 / -287.9 | -11.9 / -11.7 | volatility + direction |
| Market (Mkt-RF) | Shock: unscheduled FOMC | 0% | 5.90 / 63.90 | -57.8 / -384.5 | -0.8 / nan | volatility |
| Size (SMB) | Shock: unscheduled FOMC | 0% | 4.12 / 3.34 | 58.1 / -96.0 | 2.2 / nan | volatility |
| Value (HML) | Shock: VIX +20% | 2% | 3.39 / 1.77 | -55.7 / 4.5 | -3.7 / 0.3 | volatility |
| Profitability (RMW) | Shock: VIX +20% | 2% | 3.14 / 1.49 | 34.3 / 29.3 | 4.5 / 3.5 | direction |
| Investment (CMA) | Shock: VIX +20% | 2% | 2.23 / 1.71 | 5.0 / 17.7 | 0.9 / 2.2 | volatility |
| Investment (CMA) | Shock: unscheduled FOMC | 0% | 3.10 / 2.96 | 14.9 / 82.5 | 1.3 / nan | volatility |
| Momentum | Shock: VIX +20% | 2% | 2.18 / 1.56 | 7.8 / -14.6 | 0.4 / -0.8 | volatility |
| Momentum | Shock: unscheduled FOMC | 0% | 4.57 / 3.36 | 65.9 / -13.5 | 1.3 / nan | volatility |
| Short-term reversal | Shock: VIX +20% | 2% | 3.56 / 3.32 | -71.9 / -30.4 | -3.5 / -1.3 | volatility |
| Short-term reversal | Shock: unscheduled FOMC | 0% | 4.42 / 16.95 | 13.9 / -328.5 | 0.3 / nan | volatility |
| Long-term reversal | Shock: VIX +20% | 2% | 4.13 / 2.34 | -31.3 / 12.8 | -2.3 / 1.0 | volatility |
| Long-term reversal | Shock: unscheduled FOMC | 0% | 2.31 / 2.41 | 19.2 / 27.0 | 1.0 / nan | volatility |
| Trend (ours, net) | Shock: VIX +20% | 2% | 7.91 / 6.23 | -21.4 / -39.6 | -1.7 / -5.2 | volatility |

Full per-tag table: research/out/event_diary_tags.csv. The diary itself: research/data/event_diary.csv.gz.

## Verdicts on 2016- (scheduled layer)

- Market (Mkt-RF): NO (with shocks: NO)
- Size (SMB): NO (with shocks: NO)
- Value (HML): NO (with shocks: NO)
- Profitability (RMW): NO (with shocks: NO)
- Investment (CMA): NO (with shocks: NO)
- Momentum: NO (with shocks: NO)
- Short-term reversal: NO (with shocks: NO)
- Long-term reversal: NO (with shocks: NO)
- Trend (ours, net): NO (with shocks: NO)