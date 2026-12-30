# PREREG49 calibration (simulated returns, real features)

## noise
Decision: **BIN**
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 44, null twins 33; estimated false share 0.75
Validated (discovery passers with 2015-19 data): 43; validation passes 1 = 2.3%
Null twins through the same gate: 0 of 32 = 0.0%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 2.3%): 0.6323
Correlation of discovery t and validation t (sign-aligned): 0.01; mean validation t 0.49
Even-year confirmation of odd-year passers, uniform: 3.6% of 494 (null twins 3.6%)
Even-year confirmation of odd-year passers, steered: 4.2% of 646 (null twins 4.2%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.3818
Steered vs uniform validation hit rate: 0.0% (26) vs 5.9% (17); Fisher p (steered higher) 1.000
Discovery pass rate uniform 0.34% vs steered 0.54% (null twins 0.30% vs 0.36%)
Effective independent tests in a sample of 2,000: 33 (scale to all: about 165)

## 8-K 5.02 d12, k 0.011
Decision: **CONTINUE**; exact planted rule in discovery: alpha t 4.76, IR 1.66; validation passers using the planted feature 2; planted unit's steering rank 32 of 480
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 64, null twins 38; estimated false share 0.59
Validated (discovery passers with 2015-19 data): 64; validation passes 5 = 7.8%
Null twins through the same gate: 0 of 37 = 0.0%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 2.3%): 0.0160
Correlation of discovery t and validation t (sign-aligned): 0.00; mean validation t 0.41
Even-year confirmation of odd-year passers, uniform: 4.0% of 502 (null twins 4.0%)
Even-year confirmation of odd-year passers, steered: 5.8% of 773 (null twins 4.4%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.0910
Steered vs uniform validation hit rate: 9.1% (44) vs 5.0% (20); Fisher p (steered higher) 0.499
Discovery pass rate uniform 0.40% vs steered 0.88% (null twins 0.34% vs 0.42%)
Effective independent tests in a sample of 2,000: 34 (scale to all: about 168)

## 8-K 5.02 d12, k 0.033
Decision: **CONTINUE**; exact planted rule in discovery: alpha t 12.96, IR 4.50; validation passers using the planted feature 1362; planted unit's steering rank 2 of 480
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 1,739, null twins 40; estimated false share 0.02
Validated (discovery passers with 2015-19 data): 1,739; validation passes 1387 = 79.8%
Null twins through the same gate: 10 of 39 = 25.6%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 25.6%): 0.0000
Correlation of discovery t and validation t (sign-aligned): 0.82; mean validation t 4.14
Even-year confirmation of odd-year passers, uniform: 6.3% of 526 (null twins 4.0%)
Even-year confirmation of odd-year passers, steered: 66.4% of 2,570 (null twins 6.0%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.0000
Steered vs uniform validation hit rate: 80.5% (1706) vs 39.4% (33); Fisher p (steered higher) 0.000
Discovery pass rate uniform 0.66% vs steered 34.12% (null twins 0.34% vs 0.46%)
Effective independent tests in a sample of 1,999: 34 (scale to all: about 170)

## MD&A going concern lvl, k 0.011
Decision: **CONTINUE**; exact planted rule in discovery: alpha t 6.07, IR 1.58; validation passers using the planted feature 110; planted unit's steering rank 2 of 480
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 356, null twins 97; estimated false share 0.27
Validated (discovery passers with 2015-19 data): 353; validation passes 252 = 71.4%
Null twins through the same gate: 27 of 92 = 29.3%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 29.3%): 0.0000
Correlation of discovery t and validation t (sign-aligned): 0.57; mean validation t 2.86
Even-year confirmation of odd-year passers, uniform: 12.1% of 619 (null twins 7.0%)
Even-year confirmation of odd-year passers, steered: 25.9% of 1,088 (null twins 11.8%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.0000
Steered vs uniform validation hit rate: 74.8% (278) vs 58.7% (75); Fisher p (steered higher) 0.005
Discovery pass rate uniform 1.50% vs steered 5.62% (null twins 0.64% vs 1.30%)
Effective independent tests in a sample of 1,999: 35 (scale to all: about 176)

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
```