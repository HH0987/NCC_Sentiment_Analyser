# Pre-registration 5: one market "risk-on" rule (written 3 Dec 2026, before any unseen period was opened)

## Where it comes from
In the 113-strategy battery the only cluster positive in both screens (2005-10 and 2018-22) was "hold the market when it is calm or rising".
Five of those rules are combined here into one rule. This is a single hypothesis, chosen from seen data and tested only on unseen data.

## The rule
Market = equal-weight average of the liquid universe (close >= $5, $20M+ a day, 250+ days history). Each day, five yes/no signals from data up to that close:
1. Calm: 5-day market volatility is below 1.5x its 60-day volatility.
2. Rising: market level is above its level 21 trading days ago.
3. Orderly: 21-day average spread of stock returns is below its 252-day median.
4. Breadth improving: share of stocks above their 200-day average is higher than 21 days ago.
5. Leadership: over the last 10 days, more new 52-week highs than lows on average.
Position = share of the five that say yes (0, 20, ... 100% invested), traded at the next day's close. Cost 1 bp per unit traded.
No parameter is changed from the battery definitions (G12, G14, G16, G09, G10).

## Unseen data, each opened once for this rule
- 2011-01-01 to 2014-12-31 and 2015-01-01 to 2017-11-10 (Kaggle), run locally.
- 2023-01-01 to the run date (Yahoo), run on GitHub Actions.

## Pass marks (all required)
- Pooled over the three periods: return after costs with market exposure removed (alpha) has t >= 2.0.
- Alpha is positive in each of the three periods.
- Worst drawdown is smaller than buy-and-hold's over the same days.
- Tradable check: the same positions applied to the S&P 500 ETF (SPY) show positive alpha against SPY with t >= 1.5, pooled.

## If it fails
Recorded as a fail. Price-and-volume strategies are then closed for this project; the vault is spent.
