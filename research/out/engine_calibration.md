# PREREG49 calibration (simulated returns, real features)

## noise
Decision: **BIN**
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 42, null twins 26; estimated false share 0.62
Validated (discovery passers with 2015-19 data): 42; validation passes 3 = 7.1%
Null twins through the same gate: 2 of 25 = 8.0%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 8.0%): 0.6636
Cluster bootstrap over base signals (30 real, 25 null clusters): P(real hit rate <= null) = 0.528
Correlation of discovery t and validation t (sign-aligned): 0.28; mean validation t 0.36
Even-year confirmation of odd-year passers, uniform: 5.7% of 366 (null twins 4.5%)
Even-year confirmation of odd-year passers, steered: 3.8% of 586 (null twins 3.0%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.9431
Steered vs uniform validation hit rate: 0.0% (21) vs 14.3% (21); Fisher p (steered higher) 1.000
Discovery pass rate uniform 0.42% vs steered 0.42% (null twins 0.30% vs 0.22%)

## 8-K 5.02 d12, k 0.011
Decision: **BIN**; exact planted rule in discovery: alpha t 3.97, IR 1.36; validation passers using the planted feature 1; planted unit's steering rank 3 of 480
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 58, null twins 24; estimated false share 0.41
Validated (discovery passers with 2015-19 data): 58; validation passes 6 = 10.3%
Null twins through the same gate: 3 of 23 = 13.0%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 13.0%): 0.7847
Cluster bootstrap over base signals (33 real, 21 null clusters): P(real hit rate <= null) = 0.624
Correlation of discovery t and validation t (sign-aligned): 0.16; mean validation t 0.61
Even-year confirmation of odd-year passers, uniform: 6.2% of 369 (null twins 3.9%)
Even-year confirmation of odd-year passers, steered: 5.7% of 610 (null twins 3.1%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.6792
Steered vs uniform validation hit rate: 8.6% (35) vs 13.0% (23); Fisher p (steered higher) 0.838
Discovery pass rate uniform 0.46% vs steered 0.70% (null twins 0.26% vs 0.22%)

## 8-K 5.02 d12, k 0.033
Decision: **CONTINUE**; exact planted rule in discovery: alpha t 12.25, IR 4.19; validation passers using the planted feature 1683; planted unit's steering rank 1 of 480
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 2,010, null twins 37; estimated false share 0.02
Validated (discovery passers with 2015-19 data): 2,010; validation passes 1692 = 84.2%
Null twins through the same gate: 10 of 35 = 28.6%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 28.6%): 0.0000
Cluster bootstrap over base signals (181 real, 22 null clusters): P(real hit rate <= null) = 0.000
Correlation of discovery t and validation t (sign-aligned): 0.70; mean validation t 4.72
Even-year confirmation of odd-year passers, uniform: 8.9% of 406 (null twins 4.2%)
Even-year confirmation of odd-year passers, steered: 82.4% of 2,397 (null twins 7.0%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.0000
Steered vs uniform validation hit rate: 85.1% (1974) vs 33.3% (36); Fisher p (steered higher) 0.000
Discovery pass rate uniform 0.72% vs steered 39.48% (null twins 0.30% vs 0.44%)

## MD&A going concern lvl, k 0.011
Decision: **CONTINUE**; exact planted rule in discovery: alpha t 5.28, IR 1.47; validation passers using the planted feature 124; planted unit's steering rank 2 of 480
Hypotheses tested: 10,000 (5,000 uniform, 5,000 steered)
Discovery passes: real 596, null twins 140; estimated false share 0.23
Validated (discovery passers with 2015-19 data): 589; validation passes 428 = 72.7%
Null twins through the same gate: 62 of 135 = 45.9%; theoretical 2.3%
Binomial p (real hit rate > max(null, 2.3%) = 45.9%): 0.0000
Cluster bootstrap over base signals (125 real, 61 null clusters): P(real hit rate <= null) = 0.002
Correlation of discovery t and validation t (sign-aligned): 0.40; mean validation t 2.69
Even-year confirmation of odd-year passers, uniform: 15.2% of 501 (null twins 7.6%)
Even-year confirmation of odd-year passers, steered: 33.0% of 1,574 (null twins 18.6%)
Steering learned something real (steered even-year confirmation higher), Fisher p: 0.0000
Steered vs uniform validation hit rate: 75.4% (513) vs 53.9% (76); Fisher p (steered higher) 0.000
Discovery pass rate uniform 1.52% vs steered 10.40% (null twins 0.56% vs 2.24%)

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
```