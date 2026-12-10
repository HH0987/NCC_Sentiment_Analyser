# PREREG39 — Information diary vs daily strategy P&L

- Event diary log: FOMC scheduled decisions per year: 2005:8, 2006:8, 2007:8, 2008:8, 2009:8, 2010:8, 2011:8, 2012:8, 2013:8, 2014:8, 2015:8, 2016:8, 2017:6, 2018:7, 2019:8, 2020:7, 2021:8, 2022:8, 2023:8, 2024:8, 2025:9, 2026:8 | BLS cpi unreachable (403 Client Error: Forbidden for url: https://www.bls.gov/bls/news-release/cpi.htm) | BLS empsit unreachable (403 Client Error: Forbidden for url: https://www.bls.gov/bls/news-release/empsit.htm) | Payrolls: using first Friday of each month (flagged rule)
- Treasury yields 2004 failed ("['30 Yr'] not in index")
- Treasury yields 2005 failed ("['30 Yr'] not in index")
- Treasury yields: 5004 days, 2006-01-03 to 2025-12-31

Regressors: A 9, B 5, C 13, D 4, E 7. Fit 2005-2015; R² measured on 2016 to mid-2025 with the fitted coefficients.

## Out-of-sample R² (cumulative layers)

| Strategy | A calendar | +B surprises | +C company flow | +D state (= diary) | +E other markets | Diary in-sample | Predictive (lagged) | Diary verdict | With E |
|---|---|---|---|---|---|---|---|---|---|
| Market (Mkt-RF) | -0.4% | -2.2% | -2.5% | -4.5% | 61.4% | 3.3% | -1.3% | NO | LARGELY |
| Size (SMB) | -0.5% | -0.7% | -1.1% | -1.1% | 2.2% | 1.3% | -2.4% | NO | NO |
| Value (HML) | -0.5% | -0.6% | -1.1% | -1.2% | -2.6% | 1.3% | -1.8% | NO | NO |
| Profitability (RMW) | 0.2% | 0.3% | 0.0% | -0.4% | 2.0% | 1.8% | -1.1% | NO | NO |
| Investment (CMA) | -0.1% | -0.1% | -0.4% | -0.4% | -3.0% | 1.6% | -1.1% | NO | NO |
| Momentum | -0.1% | -0.4% | -0.8% | -1.2% | 0.3% | 2.4% | 0.1% | NO | NO |
| Short-term reversal | -0.2% | -1.0% | -1.3% | -0.9% | 5.8% | 1.8% | -2.1% | NO | NO |
| Long-term reversal | -0.3% | -0.2% | -0.9% | -1.0% | -14.6% | 1.9% | -2.0% | NO | NO |
| Trend (ours, net) | -0.5% | -2.1% | -3.0% | -3.1% | -18.2% | 2.2% | -1.3% | NO | NO |

## What moves each strategy (diary + E, fitted on 2005-2015, t-stats of the largest effects)

- Market (Mkt-RF): dvix (t -34.7), dvix_x_high (t -20.6), credit (t +14.0), dy2 (t +7.5), dollar (t -6.6)
- Size (SMB): dvix (t -6.9), dy2 (t -5.5), credit (t +3.8), dvix_x_high (t +3.2), Payrolls (t -2.9)
- Value (HML): dvix_x_high (t -9.4), credit (t +7.2), dy2 (t +4.8), dy2_FOMC (t -3.1), vix (t -3.0)
- Profitability (RMW): credit (t -8.3), dvix (t +7.0), dvix_x_high (t +5.5), oil (t +3.6), Index rebalance (t -2.6)
- Investment (CMA): oil (t -6.0), dvix_x_high (t +3.7), FOMC (t -3.2), Index rebalance (t -2.6), 8k_1.01 (t +2.1)
- Momentum: credit (t -9.4), dvix_x_high (t +9.0), dvix (t -6.9), dy2 (t -6.1), drawdown (t +4.6)
- Short-term reversal: dvix_x_high (t -9.8), credit (t +3.5), dy2 (t +3.3), oil (t +2.7), dollar (t -2.4)
- Long-term reversal: oil (t -8.1), dy2 (t -6.1), dy10 (t +5.4), dvix (t -5.4), credit (t +2.9)
- Trend (ours, net): dvix (t -19.2), dvix_x_high (t +10.3), dy10 (t -7.0), dy2 (t -5.0), dollar (t -4.4)

## Verdicts (diary = layers A-D, out of sample)

- Market (Mkt-RF): diary NO (-4.5%); with other markets LARGELY (61.4%)
- Size (SMB): diary NO (-1.1%); with other markets NO (2.2%)
- Value (HML): diary NO (-1.2%); with other markets NO (-2.6%)
- Profitability (RMW): diary NO (-0.4%); with other markets NO (2.0%)
- Investment (CMA): diary NO (-0.4%); with other markets NO (-3.0%)
- Momentum: diary NO (-1.2%); with other markets NO (0.3%)
- Short-term reversal: diary NO (-0.9%); with other markets NO (5.8%)
- Long-term reversal: diary NO (-1.0%); with other markets NO (-14.6%)
- Trend (ours, net): diary NO (-3.1%); with other markets NO (-18.2%)