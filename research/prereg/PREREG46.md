# PREREG46 — Corporate distress as a self-exciting cascade (marked, networked Hawkes model)

Written 2026-12-22, before the model is fitted or any forecast or return is computed. The event counts were checked to size the build: 147k adverse 8-K events from 29k firms, 2005 to July 2025.

## Model
**Events:** adverse 8-K items, each a "mark":
- 1.02 material agreement terminated;
- 1.03 bankruptcy;
- 2.04 triggering event (debt acceleration);
- 2.05 exit or restructuring costs;
- 2.06 material impairment;
- 3.01 delisting notice;
- 4.01 auditor change;
- 4.02 non-reliance on past statements (restatement);
- CFO departure.

The event time is the filing date in days. Events on the same day cannot trigger each other.

**Intensity of type-k events at firm f:**

λ_fk(t) = μ_fk + Σ_own A[m_j, k] g(t − t_j) + α_peer,k · mean over SIC-3 peers of Σ g(t − t_j) + α_cust · Σ over customers' events g + α_supp · Σ over suppliers' events g

- g(Δ) = β e^(−βΔ), truncated at 730 days.
- **A (9 × 9):** how much each event type triggers each other type. This is the continuous-time version of a Markov transition matrix between treasury states.
- **Peers:** same 3-digit SIC (ZipLime). Firms with unknown SIC get no peer term.
- **Customers and suppliers:** the study 40 links, active from the supplier's 10-K date.
- **μ_fk:** firm and type background rates. Firms not seen in training get the population mean per type.
- **Branching ratio** = the leading eigenvalue of A. Above 1 means self-sustaining cascades.
- **Fitting:** expectation-maximisation on events from 2005-01-01 to 2013-12-31, with an observation window per firm from its first to its last 8-K.

**Three nested variants, each fitted separately:**
- (P) Poisson: μ only;
- (S) self-excitation: μ + A;
- (N) network: μ + A + peer and link terms.

## Test 1 — does the structure hold on unseen years?
- Score the log-likelihood per event of 2015-2024 events for firms seen in training, using parameters fixed from training. States update online from observed past events.
- **Pass:** S beats P by ≥ 0.01 nats per event, and N beats S by ≥ 0.005.
- Reported: A, β (half-life), the branching ratio, and the peer and link coefficients.

## Test 2 — does it forecast distress better than counting events?
- At each quarter end τ, for firms with an 8-K in the prior 2 years.
- **Outcome:** a severe event (1.03, 2.04 or 3.01) in (τ, τ + 365 days].
- **Predictors:**
  - (i) counts of each type in the past 365 days, plus log(1 + all earlier adverse events) and log(1 + 8-Ks in the past 365 days);
  - (ii) the model's expected severe count over the next 365 days;
  - (iii) = (i) + (ii) from S;
  - (iv) = (iii) + the network part of N.
- Logistic weights are trained on τ from 2006-2012 and tested on τ from 2015-2023.
- **Measures:** mean within-quarter AUC, and Brier skill against the training base rate.
- **Pass:**
  - (iii) beats (i) by ≥ 0.01 AUC;
  - (iv) beats (iii) by ≥ 0.005 AUC, and the network coefficient has the same sign in a test-period refit with |t| ≥ 2.

## Test 3 — is cascade risk priced?
- Universe: the study 40 price set (current listings only). This is biased against the strategy, because firms that failed are missing.
- Each month-end from 2015, rank firms by the model's expected severe count (N). Long the lowest fifth, short the highest fifth, equal weight.
- Report the monthly long-short return, and its alpha against French 5 factors plus momentum.
- Costs: 30 bps each way on turnover. Hold-out verdict under DECISIONS.md.
- Read as a check only: distress anomalies are published (Campbell, Hilscher & Szilagyi 2008).

## Amendment 1 (2026-12-22, from a simulation check, before any fit on real data)
- On simulated data with a planted cascade, the fit recovered the planted triggering matrix and half-life. But the Poisson variant's score on later years was dominated by event types a firm had never had in training, where the background rate was exactly zero.
- When parameters are carried forward to unseen years, each firm's background rate is now shrunk towards the population rate with one pseudo-year:
  - μ = (μ_firm × T + μ_population × 365) / (T + 365).
- The same shrinkage applies to all three variants. No other change.
