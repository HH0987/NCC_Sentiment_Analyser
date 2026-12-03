# Fresh-data tests, 2018-01-02 to 2026-12-02

Run 2026-12-03T13:17:45 UTC. Rules fixed in PREREG2.md before this data was seen.
Universe: 556 stocks/day (median). Tickers requested 708, unavailable 117 (mostly delisted or renamed: a survivorship hole).
Days: 2242 total, VIX >= 25 on 373, funding-stress flag on 216 (of 2060 with a flag).
Returns: bps per 5-day trade, hedged to each stock's market exposure, before costs (budget 15 bps).

| Test | Days | Mean bps | t | Share of days > 0 | Verdict |
|---|---|---|---|---|---|
| L1 snap-back, VIX >= 25 (primary) | 372 | +46 | 1.68 | 56% | FAIL |
| L1 with the simple hedge | 372 | +63 | 1.78 | 58% | info |
| L1 entering one day late | 371 | +33 | 1.32 | 55% | info |
| Same trade, VIX < 25 | 1865 | +7 | 1.31 | 52% | info |
| F1a funding stress on, VIX < 25 | 194 | +1 | 0.07 | 45% | FAIL |
|     funding stress off, VIX < 25 | 1495 | +6 | 1.04 | 53% | info |
| F1b VIX >= 25 and funding stress on | 18 | +229 | 1.11 | 39% | FAIL |
|     VIX >= 25 and funding stress off | 348 | +38 | 1.69 | 57% | info |
| F2 quarter-end window | 175 | +26 | 1.21 | 52% | info |
|     other days | 2062 | +12 | 1.86 | 53% | info |

L1 by year (bps, days): 2018:-6(16d)  2019:+130(1d)  2020:+72(155d)  2021:+15(21d)  2022:+12(131d)  2023:-182(3d)  2024:-57(4d)  2025:+64(20d)  2026:+159(21d)
F1a by year: 2018:-43(6d)  2019:+23(18d)  2020:+431(1d)  2022:-90(9d)  2023:+0(43d)  2024:+2(55d)  2025:-7(59d)  2026:+232(3d)
Funding-stress days by year: {2018: np.int64(9), 2019: np.int64(19), 2020: np.int64(5), 2021: np.int64(1), 2022: np.int64(11), 2023: np.int64(44), 2024: np.int64(57), 2025: np.int64(63), 2026: np.int64(7)}
VIX >= 25 days by year: {2018: np.int64(16), 2019: np.int64(1), 2020: np.int64(155), 2021: np.int64(21), 2022: np.int64(131), 2023: np.int64(3), 2024: np.int64(4), 2025: np.int64(20), 2026: np.int64(22)}

Pass marks. L1: mean >= 40, t >= 2.0, one-day-late > 0, positive in >= 60% of years with 20+ stressed days (at least two such years). F1a: mean >= 30, t >= 2.0. F1b: on-minus-off >= 30 with 20+ days on.
