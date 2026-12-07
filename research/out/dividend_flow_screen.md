## Dividend dates in single stocks, screen: 2010-01-01 to 2017-12-31

628 tickers with prices; 9,365 ex-dividend events; on average 23 stocks held a day.

| Test | Return a year | t | Sharpe | Years positive | Verdict |
|---|---|---|---|---|---|
| H1 run-up, five days before ex-date, after costs (primary) | -14.7% | -9.10 | -3.13 | 0/8 | FAIL |
| H1 run-up, before costs | -1.2% | -0.73 | -0.25 | 3/8 |  |
| Placebo: 30 days earlier, before costs | +0.1% | 0.08 | 0.03 | 5/8 | should be ~0 |
| Placebo: 30 days earlier, after costs | -13.2% | -7.33 | -2.55 | 0/8 |  |
| After: short ex-date to +4, before costs | -1.0% | -0.60 | -0.22 | 5/8 | info |
| After: short, after costs | -14.6% | -8.30 | -3.03 | 0/8 | info |

Per event, before costs: mean run-up -5.7 bps over five days (9,357 events; costs are 20 bps).
By dividend size: small dividend -1.2 bps (yield 0.27%, rough t -0.2); medium -5.5 bps (yield 0.57%, rough t -1.1); large dividend -10.5 bps (yield 0.98%, rough t -2.1)

Primary by year (%): 2010:-7.5  2011:-3.7  2012:-11.4  2013:-13.9  2014:-27.3  2015:-19.6  2016:-17.4  2017:-16.8

screen verdict: FAIL
