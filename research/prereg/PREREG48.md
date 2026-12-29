# PREREG48 — Gap loop, iteration 1: survivorship-free filing signals aggregated to industries and the market

Written 2026-12-29, before any of these aggregates is built or any return is computed.

## Why these, from the literature check (2026-12-29)
- **Big leads small, not the reverse.** Within an industry, large firms' returns lead small firms', because negative industry news diffuses slowly (Hou 2007, RFS). Nobody in that literature uses *filings* from all firms, including dead and micro firms, to predict the *large-firm* sector index. Theory predicts this should fail. If it works, it is in the data and not in the theory.
- **Trade credit amplifies downturns in macro models** (Altinoglu 2018; Shao 2017, Bank of Canada). Credit spreads predict activity (Gilchrist & Zakrajšek). We found no work using firm-level payables and receivables from filings, aggregated, as a timed credit or equity signal.
- **8-K filing intensity is studied at firm level** (information intensity, Management Science 2016; "Capturing firm economic events", Management Science 2024). We found no work aggregating it to industry or market level.
- **Bullwhip has no stock-return effect** in 7,200 firms over 1985-2018 (Singhal & Wu 2024). It is dropped from this round: theory and data agree.

## Instruments (complete price histories, Yahoo)
- **Sector SPDRs:** XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY.
- **Industry ETFs:** KRE, XHB, XRT, XME, XOP, SMH, IBB.
- **Time-series targets:** SPY and IWM, both in excess of T-bills; HYG − IEF; TLT in excess of T-bills; IWM − SPY.

**Map from filings to ETFs, by SIC:**
- XLE: 13, 29;
- XLB: 10, 12, 14, 26, 28 (not 283), 32, 33;
- XLF: 60-67;
- XLI: 15-17, 34, 35 (not 357), 37 (not 371), 40-47, 50;
- XLK: 357, 366, 367, 737;
- XLP: 20, 21, 54, 284;
- XLU: 49;
- XLV: 283, 384, 385, 80;
- XLY: 23, 25, 31, 371, 52-59 (not 54), 70, 78, 79;
- KRE: 602, 603; XHB: 152, 153; XRT: 53, 56, 57, 59; XME: 10, 33; XOP: 13; SMH: 367; IBB: 283.

## Signals: all filers, including firms that later died
For each ETF's filer set, and for all filers combined, at each month-end:
- **8-K items as rates per active filer** (any 8-K in the past year), over the last 90 days:
  - adverse (1.02, 1.03, 2.04, 2.05, 2.06, 3.01, 4.01, 4.02, CFO left);
  - severe (1.03, 2.04, 3.01);
  - restatement/auditor (4.01, 4.02);
  - impairment/restructuring (2.05, 2.06);
  - CFO left;
  - new debt (2.03);
  - agreement entered (1.01);
  - other events (8.01);
  - Reg FD (7.01);
  - officer/director changes (5.02);
  - total 8-K count.
- **Small-filer adverse rate:** adverse rate among filers *without* a current ticker map, i.e. mostly small, private-debt or dead firms.
- **Accounts:** the median of each filer's excess Δpayables days, Δreceivables days, revenue growth and cost growth (study 40 definitions), over filings accepted in the last 120 days.
- **Language:** the mean change in the MD&A concern index, and the share of new CFO names, for filing year y, applied January to December of y+1.
- **Abnormal level:** each signal is z-scored against its own trailing 24 months (36 months for language), excluding the current month.

## Tests
- **Cross-section (industries):** each month, the Spearman correlation (IC) between a signal's z across ETFs and the next month's ETF return minus the mean of all ETFs. Mean IC with Newey-West t.
  - Trading version: long 3 / short 3 ETFs by the signal (sign set in the screen), 3 bps per side on turnover.
- **Time series (aggregate signal → each target):** the slope of next-month target on the signal, with Newey-West t.
  - Trading version: hold the target long or short by the sign of the signal × the screen slope.
- **Periods:** screen 2007-01 to 2015-12; hold-out 2016-01 to 2025-06.
- **Luck control:** Benjamini-Hochberg at 10% across all signal × test pairs on the screen, plus |t| ≥ 2.5.
- **Survivors:** sign must persist on the hold-out. The trading version is scored with the DECISIONS.md standard.

## Loop rule
- **Each survivor** is checked against the literature. Published → binned as crowded. Not found → becomes iteration 2's refinement (horizon, size split, interaction) under a new pre-registration.
- **No survivors at all** → bin this branch and move to the next gap.
