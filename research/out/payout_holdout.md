## Payout raised in smaller companies, 20-day hold, 2020 onward (unseen data)

Headlines read from 2020 on: headline file, 2020 on: 201557; larger file, 2020 on: 1767996; larger file: GB read, minutes, reconnects: (23.2, 4, 0).
Payout-raised headlines (distinct ticker, day, headline): 4,468; dates 2020-01-02 to 2023-12-16.
Tickers with at least 20 headlines from 2020: 4,884; with prices: 2,179. Download: [2180, {'rate limited': 0, 'no data': 2704}, 0].
Eligible companies on a typical day: 1494.

### 1. Statistical test

730 events. On the news day: +57 bps beyond the average. Next 5 days: -7 bps (t -0.23). Next 20 days: -31 bps (t -0.67). 90% range -108 to +46 bps. UNDETERMINED (range still includes +44 bps, only just) (mark: t 1.5). For comparison, 2010-2019: +44 bps, t 2.71. [Corrected after the run: the script computed the range from the event average (-5 bps) but the t-statistic from the by-day average (-31 bps), giving a range that was too narrow and a wrong REJECT. Recomputed from research/out/payout_holdout_events.csv; the script is fixed.]
By year (bps, events): 2020: +186 (168)  2021: -148 (75)  2022: -53 (260)  2023: -44 (227)

### 2. Profit test

| Book | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |
|---|---|---|---|---|---|---|
| Beyond the eligible average | 30 bps | -9.6% | -2.11 | -1.00 (-1.79 to -0.22) | -43% | REJECT |
| Beyond the eligible average | 10 bps | -4.7% | -1.04 | -0.49 (-1.28 to +0.29) | -33% | REJECT |
| Beyond the eligible average | 0 bps | -2.3% | -0.50 | -0.24 (-1.02 to +0.55) | -27% | UNDETERMINED |
| Against IWM (tradable hedge) | 30 bps | -8.6% | -1.77 | -0.84 (-1.63 to -0.06) | -43% | REJECT |

Positions held on a typical day: 9. Break-even cost: about -9 bps each way.

## Verdict: statistical UNDETERMINED (estimate negative, range -108 to +46 bps); profit at 30 bps REJECT.
