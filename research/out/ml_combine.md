ML combination: 108 features, store built 2026-12-04T18:22:45

| Model | Period | Alpha a year | t | Return | Sharpe | Worst fall | Turnover a year | Years positive |
|---|---|---|---|---|---|---|---|---|
| ridge | explore 2015-2019 | +1.5% | 0.67 | +1.7% | 0.36 | -14% | 7.0x | 3/5 |
| trees | explore 2015-2019 | +2.9% | 1.40 | +2.7% | 0.59 | -8% | 6.8x | 4/5 |

explore verdict: FAIL (trees t 1.40 vs 2.0; trees alpha +2.9% vs ridge +1.5%)

Features the 2015 trees lean on most (explore period): log_dvol (4.4), cl/at (2.6), d_netdebt (1.9), d_nwc (1.6), intan/at (1.3), d_gw (1.2), cogs/at (0.9), d_capex (0.9), d_buyb (0.8), sga/at (0.8)
