## Screen (Kaggle ETFs): 2005-03 to 2017-10

Return per month on the capital at risk, after costs. Position size averages 54% of full.

| Test | Months | Mean bps | t | Months won | A year | Years positive | Worst month | Verdict |
|---|---|---|---|---|---|---|---|---|
| H1 stocks minus bonds, last 3 days | 152 | +26.4 | 2.40 | 57% | +3.17% | 11/13 | -4.1% | PASS |
| Placebo: same rule mid-month | 152 | -0.9 | -0.09 | 41% | -0.10% | 6/13 | -6.1% | should be ~0 |
| H1b stocks only | 152 | +23.7 | 2.16 | 55% | +2.84% | 10/13 | -4.6% | info |
| H2 snap-back, first 3 days of next month | 152 | +30.2 | 2.64 | 59% | +3.63% | 11/13 | -6.2% | info |
| H3 dollar, last 3 days | 128 | +17.2 | 3.17 | 64% | +2.06% | 10/11 | -1.6% | PASS |
| Placebo: dollar rule mid-month | 128 | -1.0 | -0.29 | 53% | -0.12% | 5/11 | -1.2% | should be ~0 |

Scaling check (return in the predicted direction, before costs, bps per month): small gap +10.4 (t 0.57); medium gap +20.2 (t 1.00); large gap +79.4 (t 2.53)
H1 by year (% of capital): 2005:+0.7  2006:+1.4  2007:+5.9  2008:+7.9  2009:-0.0  2010:+0.9  2011:+12.5  2012:+0.3  2013:+2.3  2014:+0.2  2015:-0.3  2016:+8.0  2017:+0.6

screen verdicts: {'H1': True, 'H3': True}
