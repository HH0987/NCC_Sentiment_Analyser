# PREREG47 — Cross-domain conjunction engine

- Price panel: 2,802 firms with CIKs (of 7,693 FNSPID tickers)
- condition P mom top decile: 7.63% of firm-months
- condition P mom bottom decile: 7.59% of firm-months
- condition P 1m return top decile: 7.86% of firm-months
- condition P 1m return bottom decile: 7.83% of firm-months
- condition P volatility top decile: 7.84% of firm-months
- condition P near 52w low: 7.01% of firm-months
- condition P near 52w high: 16.16% of firm-months
- condition P volume shock: 5.01% of firm-months
- condition P price under $5: 10.42% of firm-months
- condition E any adverse 90d: 9.54% of firm-months
- condition E restatement or auditor change: 1.10% of firm-months
- condition E debt acceleration or delisting notice: 1.37% of firm-months
- condition E impairment or restructuring: 1.11% of firm-months
- condition E CFO left: 4.44% of firm-months
- condition E new debt obligation: 9.20% of firm-months
- condition E material agreement entered: 18.83% of firm-months
- condition E results in last 30d: 21.97% of firm-months
- condition E first adverse in 2 years: 2.77% of firm-months
- condition E cascade active: 0.44% of firm-months
- condition T concern top fifth: 10.15% of firm-months
- condition T concern rising (top fifth): 11.91% of firm-months
- condition T concern falling (bottom fifth): 12.76% of firm-months
- condition T sentences longer than CFO norm: 2.67% of firm-months
- condition T new CFO: 3.54% of firm-months
- condition T uncertainty words top fifth: 10.76% of firm-months
- condition T first-person words top fifth: 13.03% of firm-months
- condition T MD&A length growth top fifth: 10.39% of firm-months
- condition A payables days up (top decile): 1.53% of firm-months
- condition A payables days down (bottom decile): 1.64% of firm-months
- condition A receivables days up (top decile): 2.63% of firm-months
- condition A revenue growth top decile: 2.69% of firm-months
- condition A revenue growth bottom decile: 2.36% of firm-months
- condition A cost cut (bottom decile): 1.67% of firm-months
- condition A revenue and receivables both up: 3.57% of firm-months
- condition N customer had adverse event: 0.56% of firm-months
- condition N customer cut purchases: 0.05% of firm-months
- condition N supplier had adverse event: 1.01% of firm-months
- condition N industry stress (top decile of months): 11.92% of firm-months
- condition N industry peer restatement or bankruptcy: 49.81% of firm-months
- condition M VIX above 25: 21.23% of firm-months
- condition M S&P down over 12 months: 20.11% of firm-months
- condition M yield curve inverted: 10.61% of firm-months
- condition M January: 7.82% of firm-months
- condition M results season next: 32.96% of firm-months
- condition M credit stress: 8.38% of firm-months
- Rules: 9,055

Eligible rules: 836 (singles 38, pairs 373, triples 425). Screen 2010-2016, hold-out 2017-2023. Net of 30 bps each way and 3%/yr borrow on shorts.

## Luck control

- Survivors (10% FDR and |t| ≥ 3): **31**; on shuffled outcomes (empirical null): 11
- Screen |t| ≥ 3: 31 real vs 15 on shuffled outcomes

## Persistence

- Rank correlation of screen and hold-out net returns (signed by screen direction): 0.40
- Mean hold-out Sharpe: survivors 0.40; top 1% by screen t 0.83; top 10% 0.40; all -0.17
- Survivors keeping their sign on the hold-out: 81%; verdicts {'CONTINUE': 19, 'UNDETERMINED': 6, 'REJECT': 6}

## Survivors that are CONTINUE on the hold-out

| Rule | Direction | Names per month | Screen t (annual) | Hold-out Sharpe (90% range), annual |
|---|---|---|---|---|
| P price under $5 + T concern top fifth | long | 41 | 3.8 (+27.6%) | 1.40 (0.77 to 2.02), +37.4% |
| P price under $5 + T concern rising (top fifth) | long | 43 | 3.7 (+23.1%) | 1.17 (0.55 to 1.80), +30.6% |
| P price under $5 + T first-person words top fifth | long | 33 | 3.6 (+25.5%) | 1.10 (0.48 to 1.73), +34.6% |
| P price under $5 + T MD&A length growth top fifth | long | 38 | 4.8 (+35.3%) | 1.09 (0.47 to 1.72), +38.0% |
| P price under $5 | long | 291 | 11.7 (+40.9%) | 1.06 (0.44 to 1.69), +30.4% |
| P price under $5 + T concern falling (bottom fifth) | long | 41 | 5.6 (+30.9%) | 1.04 (0.42 to 1.67), +32.7% |
| P price under $5 + T uncertainty words top fifth | long | 32 | 3.5 (+24.8%) | 1.04 (0.41 to 1.66), +30.2% |
| P price under $5 + E any adverse 90d + T concern top fifth | long | 11 | 3.3 (+34.3%) | 1.00 (0.38 to 1.63), +47.5% |
| P price under $5 + N industry peer restatement or bankruptcy | long | 167 | 8.8 (+38.5%) | 0.96 (0.33 to 1.59), +25.8% |
| P price under $5 + E new debt obligation | long | 20 | 3.9 (+30.8%) | 0.92 (0.29 to 1.54), +37.9% |
| P price under $5 + T uncertainty words top fifth + N industry peer restatement or bankruptcy | long | 20 | 3.0 (+24.4%) | 0.91 (0.28 to 1.53), +26.3% |
| P price under $5 + T MD&A length growth top fifth + N industry peer restatement or bankruptcy | long | 23 | 3.3 (+29.2%) | 0.90 (0.28 to 1.53), +29.1% |
| P price under $5 + E any adverse 90d | long | 40 | 3.7 (+28.4%) | 0.89 (0.27 to 1.52), +42.7% |
| P price under $5 + E material agreement entered | long | 63 | 6.0 (+30.4%) | 0.86 (0.24 to 1.49), +33.0% |
| P price under $5 + T concern falling (bottom fifth) + N industry peer restatement or bankruptcy | long | 23 | 3.7 (+27.7%) | 0.83 (0.20 to 1.45), +22.3% |
| P price under $5 + E material agreement entered + N industry peer restatement or bankruptcy | long | 38 | 4.6 (+28.2%) | 0.81 (0.18 to 1.43), +25.9% |
| P price under $5 + A cost cut (bottom decile) | long | 16 | 3.2 (+18.5%) | 0.80 (0.17 to 1.42), +41.8% |
| P price under $5 + E any adverse 90d + T concern falling (bottom fifth) | long | 9 | 3.2 (+33.8%) | 0.76 (0.13 to 1.38), +42.1% |
| P price under $5 + E material agreement entered + T MD&A length growth top fifth | long | 14 | 3.4 (+32.7%) | 0.74 (0.12 to 1.37), +32.8% |

## Which domains the survivors come from

- P + T: 6 survivors, 6 CONTINUE
- P: 4 survivors, 1 CONTINUE
- E + P + T: 4 survivors, 3 CONTINUE
- E: 3 survivors, 0 CONTINUE
- N + P: 3 survivors, 1 CONTINUE
- E + P: 3 survivors, 3 CONTINUE
- N + P + T: 3 survivors, 3 CONTINUE
- A + P: 2 survivors, 1 CONTINUE
- N: 1 survivors, 0 CONTINUE
- E + T: 1 survivors, 0 CONTINUE
- E + N + P: 1 survivors, 1 CONTINUE

## Bars

- Novel edge (CONTINUE, not a single price condition): 18
- Hold-out 90% lower bound above 1.3: 0