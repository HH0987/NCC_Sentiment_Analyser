# PREREG44 — CFO style vs genuine concern, and leaks

- Filings with MD&A: 202,869; with CFO name: 69,449
- Name keys dropped as ambiguous (two firms in one year): 1,493
- CFO moves between firms (gap 1-2 years): 686
- Movers usable for test A: 420

## Test A — what moves with the CFO (style transfer, adjusted for industry-year)

λ = how far firm B's wording moves towards the CFO's old firm A after arrival (0 none, 1 fully). Placebo = a random firm in A's industry instead of A (500 draws).

| Feature | Group | Movers | λ | Placebo λ | Style share | p |
|---|---|---|---|---|---|---|
| going_concern | concern | 420 | 0.433 | 0.244 | +0.188 | 0.000 |
| concern_index | concern | 420 | 0.273 | 0.180 | +0.093 | 0.000 |
| downgrade | concern | 420 | 0.072 | -0.009 | +0.081 | 0.002 |
| material_weakness | concern | 420 | 0.272 | 0.200 | +0.072 | 0.240 |
| liquidity | concern | 420 | 0.218 | 0.159 | +0.058 | 0.010 |
| covenant | concern | 420 | 0.118 | 0.069 | +0.048 | 0.036 |
| no_assurance | concern | 420 | 0.384 | 0.337 | +0.048 | 0.054 |
| tone_negpos | concern | 420 | 0.263 | 0.217 | +0.046 | 0.028 |
| revolver | concern | 420 | 0.151 | 0.107 | +0.044 | 0.016 |
| impairment | concern | 420 | 0.191 | 0.158 | +0.032 | 0.148 |
| refinance | concern | 420 | 0.174 | 0.147 | +0.027 | 0.218 |
| restructuring | concern | 420 | 0.099 | 0.093 | +0.006 | 0.392 |
| supplier_finance | concern | 420 | -0.288 | -0.169 | -0.120 | 0.868 |
| wps | style | 420 | 0.238 | 0.095 | +0.144 | 0.000 |
| fw_a | style | 420 | 0.336 | 0.228 | +0.108 | 0.000 |
| fw_as | style | 420 | 0.386 | 0.284 | +0.102 | 0.008 |
| wlen | style | 420 | 0.248 | 0.146 | +0.102 | 0.000 |
| passive_ps | style | 420 | 0.272 | 0.181 | +0.091 | 0.000 |
| fw_the | style | 420 | 0.281 | 0.190 | +0.091 | 0.000 |
| fw_by | style | 420 | 0.234 | 0.146 | +0.088 | 0.004 |
| fw_with | style | 420 | 0.274 | 0.189 | +0.086 | 0.002 |
| fw_is | style | 420 | 0.184 | 0.108 | +0.077 | 0.000 |
| fw_for | style | 420 | 0.243 | 0.168 | +0.075 | 0.000 |
| fw_which | style | 420 | 0.266 | 0.192 | +0.074 | 0.000 |
| fw_to | style | 420 | 0.212 | 0.145 | +0.066 | 0.002 |
| fw_at | style | 420 | 0.245 | 0.185 | +0.060 | 0.006 |
| fw_of | style | 420 | 0.254 | 0.196 | +0.058 | 0.004 |
| fw_in | style | 420 | 0.166 | 0.123 | +0.044 | 0.004 |
| fw_from | style | 420 | 0.171 | 0.127 | +0.043 | 0.018 |
| unc | style | 420 | 0.286 | 0.247 | +0.038 | 0.048 |
| first | style | 420 | 0.210 | 0.173 | +0.037 | 0.012 |
| fw_are | style | 420 | 0.247 | 0.214 | +0.033 | 0.042 |
| fw_that | style | 420 | 0.210 | 0.185 | +0.025 | 0.124 |
| fw_be | style | 420 | 0.270 | 0.252 | +0.018 | 0.220 |
| fw_and | style | 420 | 0.173 | 0.157 | +0.016 | 0.218 |
| num_p100 | style | 420 | 0.147 | 0.143 | +0.004 | 0.464 |
| fw_or | style | 420 | 0.233 | 0.238 | -0.005 | 0.582 |
| fw_this | style | 420 | 0.139 | 0.156 | -0.018 | 0.716 |
| fw_on | style | 420 | 0.217 | 0.234 | -0.018 | 0.664 |

Mean style share by group: concern +0.048 (median +0.048, 13 features); style +0.055 (median +0.059, 26 features)
Features passing (share > 0, p < 0.05): style 19/26; concern 7/13

## Phrase transport

Share of the old firm's distinctive 5-word phrases appearing at the new firm after the CFO arrives: 2.37%; same for a random same-industry firm: 0.36%. Difference +2.01% (paired t 4.66, 414 movers).

## Test B — do departures from a CFO's own norm leak trouble? (adverse 8-K next year)

Training filings 2004-2013: 11,264 (adverse-event rate 14.7%); test 2014-2023: 13,665 (13.5%). AUC = mean within-year out-of-sample AUC.

| Outcome | (i) level | (ii) + firm change | (iii) + CFO-norm concern | (iv) + CFO-norm style |
|---|---|---|---|---|
| bad | 0.559 | 0.551 | 0.555 | 0.555 |
| 1.03 | 0.676 | 0.678 | 0.682 | 0.637 |
| 2.04 | 0.644 | 0.631 | 0.625 | 0.598 |
| 2.05 | 0.531 | 0.543 | 0.562 | 0.582 |
| 2.06 | 0.539 | 0.512 | 0.515 | 0.538 |
| 3.01 | 0.555 | 0.546 | 0.546 | 0.533 |
| 4.02 | 0.597 | 0.556 | 0.551 | 0.523 |

Coefficients, full model (iv), standardised (train | refit on test):

- concern_index_L: +0.082 (t 2.2) | +0.148 (t 3.8)
- concern_index_F: +0.179 (t 3.7) | +0.148 (t 3.2)
- concern_index_D: -0.062 (t -1.5) | -0.114 (t -2.7)
- unc_D: -0.118 (t -4.0) | +0.033 (t 1.3)
- wps_D: +0.117 (t 4.1) | +0.038 (t 2.5)
- passive_ps_D: -0.086 (t -3.0) | -0.030 (t -1.2)
- wlen_D: +0.040 (t 1.5) | -0.046 (t -1.8)
- first_D: -0.008 (t -0.3) | -0.065 (t -2.0)

## Reading

- AUC gain from CFO-norm concern deviation: 0.004; from CFO-norm style deviations: 0.001
- Deviation terms stable in sign with |t| ≥ 2 on the test refit: concern_index_D, wps_D, first_D
- Leak (pre-registered: gain ≥ 0.01 and a stable deviation term): NO