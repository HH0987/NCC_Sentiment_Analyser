# PREREG49 gap engine: run stage results

Hypotheses tested: 50,000 (5,000 uniform, 45,000 steered)
Discovery passes: real 334, null twins 308; estimated false share 0.92
Validated (discovery passers with 2015-19 data): 331; validation passes 171 = 51.7%
Null twins through the same gate: 120 of 301 = 39.9%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 39.9%): 0.0000
Correlation of discovery t and validation t (sign-aligned): 0.05; mean validation t 1.63
Even-year confirmation of odd-year passers, uniform: 8.6% of 525 (null twins 8.0%)
Even-year confirmation of odd-year passers, steered: 6.2% of 4,649 (null twins 6.9%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.9815
Steered vs uniform validation hit rate: 49.7% (286) vs 64.4% (45); Fisher p (steered higher) 0.978
Discovery pass rate uniform 0.90% vs steered 0.64% (null twins 0.80% vs 0.60%)
Effective independent tests in a sample of 2,000: 23 (scale to all: about 583)

## Steering scores (mean t² real minus null twin, odd discovery years only)

- target: TS_Mom +0.58, TS_CMA +0.36, TS_HML +0.22, XS_EW +0.21, XS_VW +0.20, TS_RMW +0.04, TS_SMB -0.49, TS_Mkt-RF -0.75
- combo: sub +0.18, add +0.12, gate +0.11, single +0.08
- regime: all +0.17, up +0.12, lovol +0.10, down +0.09, hivol -0.11
- horizon: 1 +0.26, 3 +0.16, 6 +0.10, 12 +0.02
- trans: d12 +0.16, lvl +0.13, d3 +0.07, z36 +0.04
- neutral: mom +0.24, none +0.09
- top base signals: mdna_no_assurance~lvl~XS +2.55 (n 687), mdna_liquidity~lvl~XS +1.87 (n 537), 10k_7_going_concern~lvl~XS +1.54 (n 458), 8k_2.02~z36~XS +1.53 (n 376), mdna_going_concern~d12~XS +1.42 (n 440), 10k_7_liquidity~lvl~XS +1.39 (n 400), mdna_going_concern~lvl~XS +1.28 (n 381), 10k_1A_factoring~d12~TS +1.24 (n 427), 10k_7_going_concern~d12~XS +1.23 (n 349), mdna_new_cfo~lvl~XS +1.21 (n 399), mdna_new_cfo~d12~XS +1.20 (n 392), 10k_1A_going_concern~d12~XS +1.17 (n 139)
- top features: mdna_no_assurance +1.02 (n 1677), 10k_7_going_concern +0.86 (n 1733), mdna_new_cfo +0.79 (n 1528), mdna_going_concern +0.76 (n 1608), mdna_liquidity +0.70 (n 1604), 8k_2.02 +0.64 (n 1619), 10k_1A_factoring +0.48 (n 1034), mdna_num_p100 +0.46 (n 1566), 8k_1.02 +0.45 (n 1562), 10k_7_liquidity +0.44 (n 1507), mdna_downgrade +0.36 (n 1460), 8k_5.01 +0.35 (n 575)
- bottom features: 10k_7_supplier_finance -0.23, 8k_any -0.29, 10k_1A_rating_downgrade -0.30, 8k_3.01 -0.31, 8k_4.02 -0.33, 8k_1.01 -0.37

## Engine decision: **CONTINUE**

Validation passers (top 25 by validation t):

|    id |   batch | target    | combo   | fa                      | ta   | fb                       | tb   | neutral   | regime   |   horizon |   sign |   odd_t |   even_t |   disc_sr |   val_t |   val_sr |
|------:|--------:|:----------|:--------|:------------------------|:-----|:-------------------------|:-----|:----------|:---------|----------:|-------:|--------:|---------:|----------:|--------:|---------:|
|   871 |       1 | TS_Mkt-RF | add     | 8k_2.04                 | d3   | mdna_revolver            | lvl  | none      | all      |        12 |     -1 |    2.96 |     2.03 |      0.71 |    3.35 |     1.19 |
| 49718 |      50 | TS_Mkt-RF | gate    | mdna_passive_ps         | lvl  | 8k_5.02                  | lvl  | none      | all      |        12 |      1 |    2.78 |     3.12 |      1.05 |    3.34 |     1.07 |
| 44314 |      45 | TS_Mkt-RF | add     | 10k_1A_covenant_waiver  | d12  | 10k_7_revolver_draw      | lvl  | none      | all      |        12 |     -1 |    2.15 |     2.56 |      0.89 |    3.32 |     1.07 |
| 47597 |      48 | TS_Mkt-RF | sub     | 10k_7_covenant_breach   | d12  | mdna_going_concern       | lvl  | none      | all      |        12 |     -1 |    3.31 |     2.26 |      1.13 |    3.21 |     1.15 |
| 33620 |      34 | TS_Mkt-RF | add     | 8k_intensity            | d3   | 10k_1A_going_concern     | lvl  | none      | all      |        12 |      1 |    2.66 |     3.38 |      1.22 |    3.21 |     1.11 |
| 48900 |      49 | TS_Mkt-RF | single  | 10k_7_revolver_draw     | lvl  |                          |      | none      | all      |        12 |     -1 |    3.45 |     2.15 |      0.87 |    3.2  |     1.2  |
|  3358 |       4 | TS_Mkt-RF | add     | 8k_2.02                 | lvl  | mdna_refinance           | d12  | none      | all      |        12 |      1 |    2.81 |     6.41 |      1.68 |    3.18 |     1.02 |
| 23737 |      24 | TS_Mkt-RF | single  | mdna_num_p100           | lvl  |                          |      | none      | all      |        12 |     -1 |    5.31 |     2.02 |      0.94 |    3.18 |     1.2  |
| 38493 |      39 | TS_Mkt-RF | single  | mdna_passive_ps         | lvl  |                          |      | none      | all      |        12 |      1 |    3.49 |     3.04 |      1.06 |    3.17 |     1.17 |
| 36958 |      37 | TS_Mkt-RF | sub     | 10k_1A_supplier_finance | lvl  | 10k_1A_covenant_breach   | d12  | none      | all      |        12 |      1 |    3.51 |     2.05 |      0.59 |    3.17 |     1.26 |
| 39485 |      40 | TS_Mkt-RF | add     | mdna_impairment         | lvl  | 10k_1A_material_weakness | lvl  | none      | all      |        12 |      1 |    3.93 |     3.31 |      0.8  |    3.15 |     1.19 |
| 29572 |      30 | TS_Mkt-RF | add     | 10k_7_going_concern     | lvl  | 8k_1.03                  | d3   | none      | all      |        12 |      1 |    3.08 |     4.56 |      1.36 |    3.15 |     1.25 |
| 13212 |      14 | TS_Mkt-RF | sub     | 10k_7_going_concern     | lvl  | 10k_1A_dividend_cut      | d12  | none      | all      |        12 |      1 |    2.14 |     2.43 |      0.92 |    3.14 |     1.23 |
| 21286 |      22 | TS_Mkt-RF | sub     | 8k_4.02                 | lvl  | mdna_liquidity           | lvl  | none      | all      |        12 |     -1 |    2.19 |     4.45 |      1.33 |    3.14 |     1.19 |
|   618 |       1 | TS_Mkt-RF | sub     | 10k_1A_dividend_cut     | lvl  | mdna_wlen                | lvl  | none      | all      |        12 |      1 |    2.45 |     2.59 |      1    |    3.14 |     1.09 |
| 45406 |      46 | TS_Mkt-RF | single  | 10k_1A_supplier_finance | lvl  |                          |      | none      | all      |        12 |      1 |    3.3  |     2.09 |      0.57 |    3.14 |     1.32 |
| 39676 |      40 | TS_Mkt-RF | gate    | 10k_1A_supplier_finance | lvl  | 10k_1A_liquidity         | lvl  | none      | all      |        12 |      1 |    3.3  |     2.09 |      0.57 |    3.14 |     1.32 |
| 15164 |      16 | TS_Mkt-RF | gate    | 8k_2.02                 | d3   | 8k_2.06                  | d3   | none      | all      |        12 |     -1 |    3.14 |     2.42 |      0.99 |    3.13 |     1.24 |
|  1651 |       2 | TS_Mkt-RF | add     | 10k_7_liquidity         | lvl  | 8k_5.02                  | lvl  | none      | all      |         1 |      1 |    2.24 |     3.28 |      1.05 |    3.12 |     1.33 |
| 48855 |      49 | TS_Mkt-RF | add     | 8k_2.02                 | lvl  | 10k_7_refinancing        | d12  | none      | all      |        12 |      1 |    2.62 |     6.12 |      1.67 |    3.12 |     1.09 |
| 42743 |      43 | TS_Mkt-RF | sub     | 8k_1.02                 | d12  | mdna_wps                 | lvl  | none      | all      |         1 |     -1 |    2.37 |     2.61 |      1.5  |    3.12 |     1.31 |
| 24450 |      25 | TS_Mkt-RF | sub     | 8k_4.02                 | d3   | mdna_first               | lvl  | none      | all      |        12 |     -1 |    3.25 |     2.89 |      0.91 |    3.11 |     1.2  |
| 37489 |      38 | TS_Mkt-RF | sub     | 8k_intensity            | d12  | 10k_1A_liquidity         | lvl  | none      | all      |        12 |     -1 |    3.1  |     2.98 |      1.22 |    3.1  |     1.44 |
| 15446 |      16 | TS_Mkt-RF | add     | mdna_downgrade          | lvl  | 8k_cfo_left              | d3   | none      | all      |        12 |      1 |    2.61 |     2.17 |      0.74 |    3.09 |     1.22 |
| 28663 |      29 | TS_Mkt-RF | add     | 10k_1A_liquidity        | lvl  | 8k_1.01                  | lvl  | none      | all      |        12 |      1 |    3.24 |     3.18 |      0.88 |    3.09 |     1.1  |

Frozen shortlist for the lockbox (de-correlated, max 10): ids [871, 42962, 18576, 37288, 9250, 28438]

## Log

```
Targets: 49 industries 1997-01..2019-12, factors ['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'RF', 'Mom']
Siccodes49: 598 SIC ranges, 49 industries
8-K features: 26 from 1,239,495 filings, 26,633 filers
MD&A features: 20 from 208,889 filings
10-K features: 26 from 220,375 reports
Accounts features: 11 from 196,897 quarterly filings
Features kept: 83 of 83
Base signals: 240 feature-transforms, 480 cross-sectional arrays
batch  1 uniform: 1000 tested | odd-year pass 11.8% (null 10.3%) | disc pass 3 (null 2) | val pass 0 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 9.5% (null 8.2%) | disc pass 1 (null 5) | val pass 0 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 9.9% (null 6.9%) | disc pass 4 (null 3) | val pass 0 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 8.6% (null 6.9%) | disc pass 5 (null 1) | val pass 0 | 4,000 in 7s
batch  5 uniform: 1000 tested | odd-year pass 9.6% (null 8.9%) | disc pass 4 (null 4) | val pass 1 | 5,000 in 9s
batch  6 steered: 1000 tested | odd-year pass 13.4% (null 9.0%) | disc pass 6 (null 2) | val pass 0 | 6,000 in 11s
batch  7 steered: 1000 tested | odd-year pass 14.5% (null 8.4%) | disc pass 5 (null 5) | val pass 0 | 7,000 in 13s
batch  8 steered: 1000 tested | odd-year pass 12.8% (null 8.8%) | disc pass 6 (null 5) | val pass 0 | 8,000 in 15s
batch  9 steered: 1000 tested | odd-year pass 11.5% (null 8.1%) | disc pass 6 (null 3) | val pass 0 | 9,000 in 18s
batch 10 steered: 1000 tested | odd-year pass 12.4% (null 8.4%) | disc pass 4 (null 3) | val pass 0 | 10,000 in 20s
calibration noise: Decision: **BIN**
Base signals: 240 feature-transforms, 480 cross-sectional arrays
batch  1 uniform: 1000 tested | odd-year pass 11.8% (null 10.8%) | disc pass 4 (null 3) | val pass 0 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 9.8% (null 8.1%) | disc pass 0 (null 4) | val pass 0 | 2,000 in 4s
batch  3 uniform: 1000 tested | odd-year pass 9.7% (null 6.8%) | disc pass 3 (null 3) | val pass 0 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 8.6% (null 6.8%) | disc pass 7 (null 1) | val pass 0 | 4,000 in 7s
batch  5 uniform: 1000 tested | odd-year pass 10.3% (null 9.6%) | disc pass 6 (null 6) | val pass 1 | 5,000 in 9s
batch  6 steered: 1000 tested | odd-year pass 16.1% (null 8.0%) | disc pass 14 (null 1) | val pass 0 | 6,000 in 11s
batch  7 steered: 1000 tested | odd-year pass 17.1% (null 9.4%) | disc pass 9 (null 5) | val pass 2 | 7,000 in 13s
batch  8 steered: 1000 tested | odd-year pass 15.1% (null 8.9%) | disc pass 2 (null 4) | val pass 0 | 8,000 in 16s
batch  9 steered: 1000 tested | odd-year pass 16.1% (null 11.6%) | disc pass 9 (null 7) | val pass 0 | 9,000 in 18s
batch 10 steered: 1000 tested | odd-year pass 12.9% (null 9.8%) | disc pass 10 (null 4) | val pass 2 | 10,000 in 20s
calibration 8-K 5.02 d12, k 0.011: Decision: **CONTINUE**; exact planted rule in discovery: alpha t 4.76, IR 1.66; validation passers using the planted feature 2; planted unit's steering rank 32 of 480
Base signals: 240 feature-transforms, 480 cross-sectional arrays
batch  1 uniform: 1000 tested | odd-year pass 11.7% (null 10.5%) | disc pass 4 (null 2) | val pass 1 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 10.4% (null 8.4%) | disc pass 6 (null 5) | val pass 5 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 10.2% (null 7.2%) | disc pass 7 (null 5) | val pass 2 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 9.3% (null 6.7%) | disc pass 8 (null 1) | val pass 3 | 4,000 in 7s
batch  5 uniform: 1000 tested | odd-year pass 11.0% (null 9.5%) | disc pass 8 (null 4) | val pass 2 | 5,000 in 9s
batch  6 steered: 1000 tested | odd-year pass 39.5% (null 10.4%) | disc pass 164 (null 3) | val pass 97 | 6,000 in 11s
batch  7 steered: 1000 tested | odd-year pass 44.7% (null 9.9%) | disc pass 235 (null 7) | val pass 152 | 7,000 in 13s
batch  8 steered: 1000 tested | odd-year pass 57.3% (null 7.2%) | disc pass 397 (null 3) | val pass 330 | 8,000 in 15s
batch  9 steered: 1000 tested | odd-year pass 56.5% (null 5.9%) | disc pass 442 (null 4) | val pass 387 | 9,000 in 17s
batch 10 steered: 1000 tested | odd-year pass 59.0% (null 5.2%) | disc pass 468 (null 6) | val pass 408 | 10,000 in 19s
calibration 8-K 5.02 d12, k 0.033: Decision: **CONTINUE**; exact planted rule in discovery: alpha t 12.96, IR 4.50; validation passers using the planted feature 1362; planted unit's steering rank 2 of 480
Base signals: 240 feature-transforms, 480 cross-sectional arrays
batch  1 uniform: 1000 tested | odd-year pass 13.7% (null 11.3%) | disc pass 13 (null 6) | val pass 8 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 12.8% (null 9.2%) | disc pass 15 (null 8) | val pass 11 | 2,000 in 4s
batch  3 uniform: 1000 tested | odd-year pass 12.7% (null 8.0%) | disc pass 18 (null 7) | val pass 13 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 10.1% (null 7.5%) | disc pass 12 (null 2) | val pass 3 | 4,000 in 7s
batch  5 uniform: 1000 tested | odd-year pass 12.6% (null 9.9%) | disc pass 17 (null 9) | val pass 9 | 5,000 in 9s
batch  6 steered: 1000 tested | odd-year pass 23.9% (null 10.8%) | disc pass 68 (null 13) | val pass 47 | 6,000 in 11s
batch  7 steered: 1000 tested | odd-year pass 20.4% (null 10.3%) | disc pass 43 (null 13) | val pass 34 | 7,000 in 13s
batch  8 steered: 1000 tested | odd-year pass 20.5% (null 11.0%) | disc pass 52 (null 11) | val pass 43 | 8,000 in 16s
batch  9 steered: 1000 tested | odd-year pass 22.2% (null 11.9%) | disc pass 65 (null 14) | val pass 45 | 9,000 in 18s
batch 10 steered: 1000 tested | odd-year pass 21.8% (null 11.1%) | disc pass 53 (null 14) | val pass 39 | 10,000 in 20s
calibration MD&A going concern lvl, k 0.011: Decision: **CONTINUE**; exact planted rule in discovery: alpha t 6.07, IR 1.58; validation passers using the planted feature 110; planted unit's steering rank 2 of 480
Targets: 49 industries 1997-01..2019-12, factors ['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'RF', 'Mom']
Siccodes49: 598 SIC ranges, 49 industries
8-K features: 26 from 1,239,495 filings, 26,633 filers
MD&A features: 20 from 208,889 filings
10-K features: 26 from 220,375 reports
Accounts features: 11 from 196,897 quarterly filings
Features kept: 83 of 83
Base signals: 240 feature-transforms, 480 cross-sectional arrays
batch  1 uniform: 1000 tested | odd-year pass 10.2% (null 10.6%) | disc pass 8 (null 9) | val pass 6 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 11.3% (null 10.6%) | disc pass 7 (null 5) | val pass 4 | 2,000 in 4s
batch  3 uniform: 1000 tested | odd-year pass 9.2% (null 9.5%) | disc pass 10 (null 9) | val pass 7 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 10.7% (null 8.9%) | disc pass 12 (null 7) | val pass 8 | 4,000 in 7s
batch  5 uniform: 1000 tested | odd-year pass 11.1% (null 10.3%) | disc pass 8 (null 10) | val pass 4 | 5,000 in 9s
batch  6 steered: 1000 tested | odd-year pass 10.6% (null 6.5%) | disc pass 6 (null 6) | val pass 2 | 6,000 in 11s
batch  7 steered: 1000 tested | odd-year pass 9.3% (null 8.4%) | disc pass 5 (null 6) | val pass 1 | 7,000 in 13s
batch  8 steered: 1000 tested | odd-year pass 10.3% (null 8.1%) | disc pass 9 (null 2) | val pass 4 | 8,000 in 16s
batch  9 steered: 1000 tested | odd-year pass 11.5% (null 7.9%) | disc pass 6 (null 2) | val pass 3 | 9,000 in 18s
batch 10 steered: 1000 tested | odd-year pass 9.9% (null 8.0%) | disc pass 11 (null 1) | val pass 5 | 10,000 in 20s
batch 11 steered: 1000 tested | odd-year pass 12.0% (null 9.0%) | disc pass 6 (null 8) | val pass 2 | 11,000 in 23s
batch 12 steered: 1000 tested | odd-year pass 12.5% (null 8.6%) | disc pass 7 (null 10) | val pass 3 | 12,000 in 25s
batch 13 steered: 1000 tested | odd-year pass 9.1% (null 8.9%) | disc pass 4 (null 8) | val pass 1 | 13,000 in 28s
batch 14 steered: 1000 tested | odd-year pass 10.2% (null 9.9%) | disc pass 10 (null 6) | val pass 3 | 14,000 in 30s
batch 15 steered: 1000 tested | odd-year pass 11.3% (null 8.5%) | disc pass 9 (null 4) | val pass 3 | 15,000 in 32s
batch 16 steered: 1000 tested | odd-year pass 10.0% (null 7.2%) | disc pass 5 (null 5) | val pass 4 | 16,000 in 35s
batch 17 steered: 1000 tested | odd-year pass 11.8% (null 7.9%) | disc pass 9 (null 6) | val pass 5 | 17,000 in 37s
batch 18 steered: 1000 tested | odd-year pass 10.9% (null 10.4%) | disc pass 5 (null 8) | val pass 4 | 18,000 in 39s
batch 19 steered: 1000 tested | odd-year pass 10.9% (null 9.2%) | disc pass 8 (null 5) | val pass 5 | 19,000 in 42s
batch 20 steered: 1000 tested | odd-year pass 9.9% (null 9.6%) | disc pass 7 (null 9) | val pass 4 | 20,000 in 44s
batch 21 steered: 1000 tested | odd-year pass 10.4% (null 8.8%) | disc pass 6 (null 8) | val pass 1 | 21,000 in 47s
batch 22 steered: 1000 tested | odd-year pass 11.4% (null 9.1%) | disc pass 7 (null 4) | val pass 2 | 22,000 in 49s
batch 23 steered: 1000 tested | odd-year pass 9.7% (null 8.3%) | disc pass 6 (null 6) | val pass 4 | 23,000 in 52s
batch 24 steered: 1000 tested | odd-year pass 9.6% (null 8.3%) | disc pass 6 (null 2) | val pass 3 | 24,000 in 54s
batch 25 steered: 1000 tested | odd-year pass 9.0% (null 9.7%) | disc pass 10 (null 7) | val pass 6 | 25,000 in 57s
batch 26 steered: 1000 tested | odd-year pass 10.2% (null 8.0%) | disc pass 4 (null 6) | val pass 1 | 26,000 in 60s
batch 27 steered: 1000 tested | odd-year pass 8.2% (null 8.2%) | disc pass 2 (null 4) | val pass 1 | 27,000 in 62s
batch 28 steered: 1000 tested | odd-year pass 10.0% (null 8.0%) | disc pass 2 (null 10) | val pass 1 | 28,000 in 65s
batch 29 steered: 1000 tested | odd-year pass 10.3% (null 7.4%) | disc pass 8 (null 7) | val pass 5 | 29,000 in 67s
batch 30 steered: 1000 tested | odd-year pass 11.6% (null 7.1%) | disc pass 7 (null 5) | val pass 6 | 30,000 in 70s
batch 31 steered: 1000 tested | odd-year pass 11.6% (null 8.8%) | disc pass 7 (null 4) | val pass 2 | 31,000 in 73s
batch 32 steered: 1000 tested | odd-year pass 10.9% (null 9.5%) | disc pass 6 (null 7) | val pass 2 | 32,000 in 75s
batch 33 steered: 1000 tested | odd-year pass 9.4% (null 6.9%) | disc pass 6 (null 6) | val pass 5 | 33,000 in 78s
batch 34 steered: 1000 tested | odd-year pass 10.6% (null 8.3%) | disc pass 12 (null 5) | val pass 7 | 34,000 in 81s
batch 35 steered: 1000 tested | odd-year pass 9.3% (null 9.7%) | disc pass 8 (null 10) | val pass 4 | 35,000 in 84s
batch 36 steered: 1000 tested | odd-year pass 11.0% (null 7.9%) | disc pass 7 (null 6) | val pass 3 | 36,000 in 87s
batch 37 steered: 1000 tested | odd-year pass 9.7% (null 9.2%) | disc pass 5 (null 4) | val pass 4 | 37,000 in 89s
batch 38 steered: 1000 tested | odd-year pass 10.5% (null 9.7%) | disc pass 12 (null 9) | val pass 5 | 38,000 in 92s
batch 39 steered: 1000 tested | odd-year pass 9.2% (null 9.7%) | disc pass 10 (null 7) | val pass 4 | 39,000 in 95s
batch 40 steered: 1000 tested | odd-year pass 10.3% (null 9.4%) | disc pass 5 (null 3) | val pass 3 | 40,000 in 97s
batch 41 steered: 1000 tested | odd-year pass 11.1% (null 9.1%) | disc pass 5 (null 6) | val pass 3 | 41,000 in 100s
batch 42 steered: 1000 tested | odd-year pass 9.5% (null 8.9%) | disc pass 4 (null 8) | val pass 1 | 42,000 in 103s
batch 43 steered: 1000 tested | odd-year pass 10.2% (null 6.9%) | disc pass 5 (null 6) | val pass 3 | 43,000 in 106s
batch 44 steered: 1000 tested | odd-year pass 9.5% (null 10.3%) | disc pass 3 (null 5) | val pass 1 | 44,000 in 108s
batch 45 steered: 1000 tested | odd-year pass 11.3% (null 10.2%) | disc pass 4 (null 8) | val pass 1 | 45,000 in 111s
batch 46 steered: 1000 tested | odd-year pass 10.6% (null 8.2%) | disc pass 5 (null 5) | val pass 3 | 46,000 in 114s
batch 47 steered: 1000 tested | odd-year pass 10.4% (null 8.2%) | disc pass 4 (null 5) | val pass 2 | 47,000 in 117s
batch 48 steered: 1000 tested | odd-year pass 10.5% (null 9.3%) | disc pass 5 (null 4) | val pass 3 | 48,000 in 120s
batch 49 steered: 1000 tested | odd-year pass 8.8% (null 9.0%) | disc pass 3 (null 10) | val pass 3 | 49,000 in 123s
batch 50 steered: 1000 tested | odd-year pass 9.9% (null 10.4%) | disc pass 8 (null 5) | val pass 4 | 50,000 in 126s
```