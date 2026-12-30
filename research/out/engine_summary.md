# PREREG49 gap engine: run stage results

Hypotheses tested: 50,000 (5,000 uniform, 45,000 steered)
Discovery passes: real 303, null twins 394; estimated false share 1.30
Validated (discovery passers with 2015-19 data): 303; validation passes 17 = 5.6%
Null twins through the same gate: 38 of 386 = 9.8%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 9.8%): 0.9971
Cluster bootstrap over base signals (146 real, 199 null clusters): P(real hit rate <= null) = 0.943
Correlation of discovery t and validation t (sign-aligned): -0.16; mean validation t 0.25
Even-year confirmation of odd-year passers, uniform: 3.1% of 713 (null twins 8.3%)
Even-year confirmation of odd-year passers, steered: 4.0% of 7,448 (null twins 6.3%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.1265
Steered vs uniform validation hit rate: 5.7% (283) vs 5.0% (20); Fisher p (steered higher) 0.689
Discovery pass rate uniform 0.40% vs steered 0.63% (null twins 1.00% vs 0.76%)
Effective independent tests in a sample of 2,000: 23 (scale to all: about 572)

## Steering scores (mean t² real minus null twin, odd discovery years only)

- target: TS_Mom +0.90, XS_EW +0.60, TS_CMA +0.54, TS_RMW +0.37, XS_VW +0.13, TS_SMB -0.04, TS_HML -0.11, TS_Mkt-RF -0.28
- combo: add +0.51, sub +0.39, gate +0.21, single +0.09
- regime: down +0.39, lovol +0.38, all +0.37, up +0.24, hivol +0.13
- horizon: 12 +0.42, 6 +0.31, 3 +0.28, 1 +0.25
- trans: z36 +0.40, lvl +0.38, d12 +0.35, d3 +0.26
- neutral: none +0.33, mom +0.32
- top base signals: 10k_1A_maturity~d12~XS +3.78 (n 346), mdna_downgrade~lvl~XS +2.91 (n 612), mdna_liquidity~lvl~XS +2.52 (n 594), 8k_2.03~d12~TS +2.43 (n 275), 8k_2.02~z36~XS +2.43 (n 406), 10k_7_rating_downgrade~lvl~XS +2.27 (n 544), 10k_7_rating_downgrade~d12~TS +2.10 (n 765), 10k_1A_going_concern~lvl~XS +1.83 (n 325), 8k_4.01~d12~TS +1.77 (n 282), 8k_5.05~d12~XS +1.63 (n 230), mdna_downgrade~d12~TS +1.61 (n 647), 8k_2.02~d12~XS +1.52 (n 343)
- top features: 10k_7_rating_downgrade +1.55 (n 2034), mdna_downgrade +1.48 (n 1950), mdna_liquidity +1.04 (n 1569), 10k_1A_maturity +1.04 (n 1339), 8k_2.02 +0.95 (n 1628), 8k_5.05 +0.91 (n 632), 8k_5.01 +0.84 (n 582), 8k_4.01 +0.76 (n 1472), 8k_7.01 +0.74 (n 528), 8k_1.04 +0.74 (n 504), mdna_logwords +0.73 (n 1567), mdna_num_p100 +0.70 (n 1595)
- bottom features: 8k_1.01 -0.20, 10k_1A_rating_downgrade -0.23, mdna_supplier_finance -0.30, mdna_refinance -0.33, 10k_7_supplier_finance -0.46, 10k_7_refinancing -0.55

## Engine decision: **BIN**

Validation passers (top 25 by validation t):

|    id |   batch | target    | combo   | fa                      | ta   | fb                      | tb   | neutral   | regime   |   horizon |   sign |   odd_t |   even_t |   disc_sr |   val_t |   val_sr |
|------:|--------:|:----------|:--------|:------------------------|:-----|:------------------------|:-----|:----------|:---------|----------:|-------:|--------:|---------:|----------:|--------:|---------:|
| 42252 |      43 | TS_CMA    | gate    | 8k_3.02                 | lvl  | 8k_4.02                 | d3   | none      | all      |         6 |     -1 |    2.12 |     2.2  |      0.99 |    4.25 |     1.31 |
|  9541 |      10 | TS_HML    | sub     | 8k_3.01                 | d12  | 8k_2.05                 | d3   | none      | all      |        12 |      1 |    2.61 |     2.19 |      0.67 |    3.12 |     1.09 |
| 36237 |      37 | XS_EW     | gate    | 8k_5.07                 | lvl  | mdna_downgrade          | d12  | mom       | all      |        12 |     -1 |    3.23 |     2.74 |      1.28 |    3.02 |     1.22 |
| 40892 |      41 | TS_HML    | sub     | 8k_3.01                 | d12  | 8k_2.03                 | d12  | none      | all      |        12 |      1 |    3.09 |     2.28 |      0.73 |    2.63 |     0.95 |
| 46403 |      47 | XS_VW     | add     | 10k_1A_rating_downgrade | lvl  | 10k_7_liquidity         | lvl  | none      | all      |        12 |     -1 |    2.41 |     4.25 |      1.41 |    2.56 |     0.58 |
| 41965 |      42 | TS_HML    | add     | 8k_1.01                 | d12  | 10k_7_material_weakness | d12  | none      | all      |        12 |     -1 |    3.46 |     2.69 |      0.73 |    2.52 |     0.89 |
| 35400 |      36 | TS_Mkt-RF | single  | 10k_1A_factoring        | lvl  |                         |      | none      | lovol    |        12 |     -1 |    2.26 |     2.3  |      0.94 |    2.37 |     1.02 |
| 43357 |      44 | TS_HML    | sub     | 10k_7_factoring         | lvl  | 8k_3.02                 | lvl  | none      | all      |         6 |      1 |    3.51 |     3.87 |      1.04 |    2.23 |     0.71 |
| 17527 |      18 | TS_HML    | single  | 8k_3.02                 | lvl  |                         |      | none      | all      |        12 |     -1 |    2.25 |     3.68 |      1.04 |    2.19 |     0.78 |
| 13460 |      14 | TS_HML    | gate    | 8k_3.02                 | lvl  | 10k_1A_going_concern    | lvl  | none      | all      |        12 |     -1 |    4.05 |     5.31 |      1.27 |    2.19 |     0.78 |
| 34206 |      35 | XS_EW     | single  | 10k_7_revolver_draw     | lvl  |                         |      | none      | all      |         3 |     -1 |    2.06 |     2.83 |      0.91 |    2.17 |     0.97 |
|   301 |       1 | TS_CMA    | sub     | mdna_revolver           | d12  | mdna_going_concern      | lvl  | none      | hivol    |        12 |     -1 |    4    |     2.28 |      0.8  |    2.13 |     0.36 |
| 25654 |      26 | XS_EW     | single  | mdna_wps                | d12  |                         |      | mom       | lovol    |        12 |     -1 |    2.16 |     2.29 |      0.64 |    2.12 |     0.67 |
| 43749 |      44 | TS_CMA    | gate    | mdna_num_p100           | lvl  | 10k_7_factoring         | d12  | none      | hivol    |        12 |     -1 |    2.29 |     2.76 |      0.8  |    2.06 |     0.44 |
| 14238 |      15 | XS_VW     | add     | mdna_going_concern      | d12  | 10k_7_rating_downgrade  | lvl  | mom       | all      |        12 |      1 |    2.17 |     2.36 |      0.6  |    2.03 |     0.82 |
| 47174 |      48 | XS_EW     | gate    | 8k_1.04                 | d12  | 8k_3.01                 | d3   | mom       | all      |        12 |     -1 |    4.56 |     2.08 |      0.53 |    2.01 |     0.79 |
| 14197 |      15 | XS_VW     | sub     | 10k_1A_going_concern    | d12  | mdna_covenant           | d12  | none      | all      |        12 |      1 |    2.91 |     2.34 |      0.72 |    2    |     0.96 |

Frozen shortlist for the lockbox (de-correlated, max 10): ids [42252, 9541, 36237, 46403, 41965, 35400, 34206, 25654, 14238, 14197]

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
Self-test passed: static market exposure alpha t = 1.0e-08
batch  1 uniform: 1000 tested | odd-year pass 7.8% (null 6.4%) | disc pass 3 (null 3) | val pass 0 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 7.6% (null 6.7%) | disc pass 6 (null 4) | val pass 1 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 5.9% (null 6.8%) | disc pass 2 (null 4) | val pass 0 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 7.8% (null 5.7%) | disc pass 6 (null 0) | val pass 0 | 4,000 in 6s
batch  5 uniform: 1000 tested | odd-year pass 7.5% (null 7.7%) | disc pass 4 (null 4) | val pass 2 | 5,000 in 8s
batch  6 steered: 1000 tested | odd-year pass 10.4% (null 5.5%) | disc pass 2 (null 1) | val pass 0 | 6,000 in 10s
batch  7 steered: 1000 tested | odd-year pass 12.1% (null 8.1%) | disc pass 4 (null 2) | val pass 0 | 7,000 in 12s
batch  8 steered: 1000 tested | odd-year pass 13.3% (null 7.6%) | disc pass 5 (null 1) | val pass 0 | 8,000 in 14s
batch  9 steered: 1000 tested | odd-year pass 12.8% (null 7.5%) | disc pass 5 (null 2) | val pass 0 | 9,000 in 16s
batch 10 steered: 1000 tested | odd-year pass 10.0% (null 8.0%) | disc pass 5 (null 5) | val pass 0 | 10,000 in 18s
calibration noise: Decision: **BIN**
Base signals: 240 feature-transforms, 480 cross-sectional arrays
Self-test passed: static market exposure alpha t = 1.0e-08
batch  1 uniform: 1000 tested | odd-year pass 7.9% (null 6.4%) | disc pass 3 (null 3) | val pass 0 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 7.9% (null 6.6%) | disc pass 7 (null 3) | val pass 1 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 5.4% (null 6.9%) | disc pass 2 (null 3) | val pass 0 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 7.7% (null 5.7%) | disc pass 6 (null 0) | val pass 0 | 4,000 in 6s
batch  5 uniform: 1000 tested | odd-year pass 8.0% (null 7.7%) | disc pass 5 (null 4) | val pass 2 | 5,000 in 8s
batch  6 steered: 1000 tested | odd-year pass 13.7% (null 6.3%) | disc pass 5 (null 3) | val pass 0 | 6,000 in 10s
batch  7 steered: 1000 tested | odd-year pass 12.4% (null 7.1%) | disc pass 6 (null 1) | val pass 0 | 7,000 in 12s
batch  8 steered: 1000 tested | odd-year pass 11.4% (null 6.7%) | disc pass 5 (null 3) | val pass 1 | 8,000 in 14s
batch  9 steered: 1000 tested | odd-year pass 11.7% (null 7.4%) | disc pass 9 (null 3) | val pass 2 | 9,000 in 16s
batch 10 steered: 1000 tested | odd-year pass 11.8% (null 7.7%) | disc pass 10 (null 1) | val pass 0 | 10,000 in 18s
calibration 8-K 5.02 d12, k 0.011: Decision: **BIN**; exact planted rule in discovery: alpha t 3.97, IR 1.36; validation passers using the planted feature 1; planted unit's steering rank 3 of 480
Base signals: 240 feature-transforms, 480 cross-sectional arrays
Self-test passed: static market exposure alpha t = 1.0e-08
batch  1 uniform: 1000 tested | odd-year pass 8.4% (null 6.4%) | disc pass 5 (null 4) | val pass 2 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 8.4% (null 7.0%) | disc pass 13 (null 3) | val pass 5 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 6.3% (null 7.5%) | disc pass 6 (null 4) | val pass 2 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 8.7% (null 5.7%) | disc pass 6 (null 0) | val pass 1 | 4,000 in 6s
batch  5 uniform: 1000 tested | odd-year pass 8.8% (null 9.0%) | disc pass 6 (null 4) | val pass 2 | 5,000 in 8s
batch  6 steered: 1000 tested | odd-year pass 47.5% (null 8.2%) | disc pass 372 (null 7) | val pass 313 | 6,000 in 10s
batch  7 steered: 1000 tested | odd-year pass 51.9% (null 6.0%) | disc pass 436 (null 6) | val pass 383 | 7,000 in 12s
batch  8 steered: 1000 tested | odd-year pass 45.8% (null 5.7%) | disc pass 379 (null 3) | val pass 329 | 8,000 in 14s
batch  9 steered: 1000 tested | odd-year pass 45.7% (null 6.5%) | disc pass 381 (null 3) | val pass 328 | 9,000 in 16s
batch 10 steered: 1000 tested | odd-year pass 48.8% (null 5.1%) | disc pass 406 (null 3) | val pass 327 | 10,000 in 18s
calibration 8-K 5.02 d12, k 0.033: Decision: **CONTINUE**; exact planted rule in discovery: alpha t 12.25, IR 4.19; validation passers using the planted feature 1683; planted unit's steering rank 1 of 480
Base signals: 240 feature-transforms, 480 cross-sectional arrays
Self-test passed: static market exposure alpha t = 1.0e-08
batch  1 uniform: 1000 tested | odd-year pass 10.8% (null 7.7%) | disc pass 18 (null 8) | val pass 10 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 10.8% (null 7.2%) | disc pass 18 (null 6) | val pass 9 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 9.0% (null 7.2%) | disc pass 16 (null 6) | val pass 11 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 9.9% (null 5.9%) | disc pass 12 (null 1) | val pass 5 | 4,000 in 6s
batch  5 uniform: 1000 tested | odd-year pass 9.6% (null 8.7%) | disc pass 12 (null 7) | val pass 6 | 5,000 in 8s
batch  6 steered: 1000 tested | odd-year pass 27.6% (null 11.5%) | disc pass 92 (null 22) | val pass 66 | 6,000 in 10s
batch  7 steered: 1000 tested | odd-year pass 25.8% (null 10.2%) | disc pass 72 (null 13) | val pass 55 | 7,000 in 12s
batch  8 steered: 1000 tested | odd-year pass 31.8% (null 11.0%) | disc pass 105 (null 28) | val pass 79 | 8,000 in 14s
batch  9 steered: 1000 tested | odd-year pass 35.6% (null 13.6%) | disc pass 116 (null 23) | val pass 93 | 9,000 in 16s
batch 10 steered: 1000 tested | odd-year pass 36.6% (null 13.8%) | disc pass 135 (null 26) | val pass 94 | 10,000 in 18s
calibration MD&A going concern lvl, k 0.011: Decision: **CONTINUE**; exact planted rule in discovery: alpha t 5.28, IR 1.47; validation passers using the planted feature 124; planted unit's steering rank 2 of 480
Targets: 49 industries 1997-01..2019-12, factors ['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'RF', 'Mom']
Siccodes49: 598 SIC ranges, 49 industries
8-K features: 26 from 1,239,495 filings, 26,633 filers
MD&A features: 20 from 208,889 filings
10-K features: 26 from 220,375 reports
Accounts features: 11 from 196,897 quarterly filings
Features kept: 83 of 83
Base signals: 240 feature-transforms, 480 cross-sectional arrays
Self-test passed: static market exposure alpha t = -1.4e-08
batch  1 uniform: 1000 tested | odd-year pass 13.6% (null 10.3%) | disc pass 4 (null 6) | val pass 1 | 1,000 in 2s
batch  2 uniform: 1000 tested | odd-year pass 14.5% (null 12.4%) | disc pass 5 (null 10) | val pass 0 | 2,000 in 3s
batch  3 uniform: 1000 tested | odd-year pass 13.9% (null 12.9%) | disc pass 5 (null 11) | val pass 0 | 3,000 in 5s
batch  4 uniform: 1000 tested | odd-year pass 14.8% (null 12.6%) | disc pass 4 (null 16) | val pass 0 | 4,000 in 7s
batch  5 uniform: 1000 tested | odd-year pass 14.5% (null 12.1%) | disc pass 2 (null 7) | val pass 0 | 5,000 in 8s
batch  6 steered: 1000 tested | odd-year pass 16.9% (null 11.5%) | disc pass 7 (null 6) | val pass 0 | 6,000 in 10s
batch  7 steered: 1000 tested | odd-year pass 14.9% (null 12.6%) | disc pass 2 (null 9) | val pass 0 | 7,000 in 12s
batch  8 steered: 1000 tested | odd-year pass 18.6% (null 11.6%) | disc pass 8 (null 7) | val pass 0 | 8,000 in 14s
batch  9 steered: 1000 tested | odd-year pass 17.3% (null 11.2%) | disc pass 7 (null 3) | val pass 0 | 9,000 in 16s
batch 10 steered: 1000 tested | odd-year pass 16.8% (null 13.3%) | disc pass 4 (null 6) | val pass 1 | 10,000 in 19s
batch 11 steered: 1000 tested | odd-year pass 15.5% (null 12.4%) | disc pass 10 (null 7) | val pass 0 | 11,000 in 21s
batch 12 steered: 1000 tested | odd-year pass 16.0% (null 12.3%) | disc pass 6 (null 9) | val pass 0 | 12,000 in 23s
batch 13 steered: 1000 tested | odd-year pass 18.8% (null 13.5%) | disc pass 8 (null 7) | val pass 0 | 13,000 in 25s
batch 14 steered: 1000 tested | odd-year pass 17.1% (null 13.0%) | disc pass 5 (null 9) | val pass 1 | 14,000 in 27s
batch 15 steered: 1000 tested | odd-year pass 17.7% (null 11.9%) | disc pass 13 (null 6) | val pass 2 | 15,000 in 29s
batch 16 steered: 1000 tested | odd-year pass 16.4% (null 12.4%) | disc pass 5 (null 5) | val pass 0 | 16,000 in 32s
batch 17 steered: 1000 tested | odd-year pass 14.8% (null 13.3%) | disc pass 5 (null 9) | val pass 0 | 17,000 in 34s
batch 18 steered: 1000 tested | odd-year pass 16.6% (null 13.3%) | disc pass 7 (null 6) | val pass 1 | 18,000 in 36s
batch 19 steered: 1000 tested | odd-year pass 15.9% (null 11.4%) | disc pass 5 (null 8) | val pass 0 | 19,000 in 38s
batch 20 steered: 1000 tested | odd-year pass 14.0% (null 12.8%) | disc pass 7 (null 6) | val pass 0 | 20,000 in 40s
batch 21 steered: 1000 tested | odd-year pass 18.6% (null 12.3%) | disc pass 8 (null 7) | val pass 0 | 21,000 in 43s
batch 22 steered: 1000 tested | odd-year pass 16.3% (null 12.3%) | disc pass 4 (null 11) | val pass 0 | 22,000 in 45s
batch 23 steered: 1000 tested | odd-year pass 16.6% (null 12.2%) | disc pass 3 (null 11) | val pass 0 | 23,000 in 47s
batch 24 steered: 1000 tested | odd-year pass 17.6% (null 12.9%) | disc pass 6 (null 4) | val pass 0 | 24,000 in 49s
batch 25 steered: 1000 tested | odd-year pass 16.0% (null 11.9%) | disc pass 6 (null 7) | val pass 0 | 25,000 in 51s
batch 26 steered: 1000 tested | odd-year pass 16.9% (null 12.4%) | disc pass 6 (null 6) | val pass 1 | 26,000 in 54s
batch 27 steered: 1000 tested | odd-year pass 17.6% (null 13.0%) | disc pass 8 (null 4) | val pass 0 | 27,000 in 56s
batch 28 steered: 1000 tested | odd-year pass 15.6% (null 11.1%) | disc pass 6 (null 10) | val pass 0 | 28,000 in 58s
batch 29 steered: 1000 tested | odd-year pass 15.1% (null 11.6%) | disc pass 6 (null 11) | val pass 0 | 29,000 in 61s
batch 30 steered: 1000 tested | odd-year pass 15.7% (null 11.5%) | disc pass 7 (null 6) | val pass 0 | 30,000 in 63s
batch 31 steered: 1000 tested | odd-year pass 16.9% (null 11.2%) | disc pass 6 (null 6) | val pass 0 | 31,000 in 65s
batch 32 steered: 1000 tested | odd-year pass 16.5% (null 13.8%) | disc pass 5 (null 9) | val pass 0 | 32,000 in 68s
batch 33 steered: 1000 tested | odd-year pass 16.1% (null 13.6%) | disc pass 0 (null 7) | val pass 0 | 33,000 in 70s
batch 34 steered: 1000 tested | odd-year pass 17.7% (null 12.9%) | disc pass 10 (null 10) | val pass 0 | 34,000 in 72s
batch 35 steered: 1000 tested | odd-year pass 15.9% (null 13.5%) | disc pass 1 (null 12) | val pass 1 | 35,000 in 75s
batch 36 steered: 1000 tested | odd-year pass 17.8% (null 10.9%) | disc pass 10 (null 7) | val pass 1 | 36,000 in 77s
batch 37 steered: 1000 tested | odd-year pass 15.1% (null 11.3%) | disc pass 4 (null 3) | val pass 1 | 37,000 in 80s
batch 38 steered: 1000 tested | odd-year pass 16.7% (null 12.8%) | disc pass 6 (null 9) | val pass 0 | 38,000 in 82s
batch 39 steered: 1000 tested | odd-year pass 16.1% (null 13.6%) | disc pass 4 (null 10) | val pass 0 | 39,000 in 84s
batch 40 steered: 1000 tested | odd-year pass 17.8% (null 10.3%) | disc pass 9 (null 8) | val pass 0 | 40,000 in 87s
batch 41 steered: 1000 tested | odd-year pass 17.7% (null 12.8%) | disc pass 6 (null 7) | val pass 1 | 41,000 in 89s
batch 42 steered: 1000 tested | odd-year pass 17.6% (null 14.9%) | disc pass 9 (null 14) | val pass 1 | 42,000 in 91s
batch 43 steered: 1000 tested | odd-year pass 14.7% (null 13.0%) | disc pass 5 (null 9) | val pass 1 | 43,000 in 94s
batch 44 steered: 1000 tested | odd-year pass 17.7% (null 14.4%) | disc pass 10 (null 6) | val pass 2 | 44,000 in 96s
batch 45 steered: 1000 tested | odd-year pass 17.5% (null 13.6%) | disc pass 4 (null 7) | val pass 0 | 45,000 in 99s
batch 46 steered: 1000 tested | odd-year pass 16.0% (null 11.0%) | disc pass 10 (null 8) | val pass 0 | 46,000 in 101s
batch 47 steered: 1000 tested | odd-year pass 17.6% (null 12.2%) | disc pass 7 (null 7) | val pass 1 | 47,000 in 104s
batch 48 steered: 1000 tested | odd-year pass 15.4% (null 11.5%) | disc pass 4 (null 5) | val pass 1 | 48,000 in 106s
batch 49 steered: 1000 tested | odd-year pass 13.9% (null 13.8%) | disc pass 8 (null 12) | val pass 0 | 49,000 in 109s
batch 50 steered: 1000 tested | odd-year pass 16.8% (null 13.2%) | disc pass 6 (null 8) | val pass 0 | 50,000 in 111s
```