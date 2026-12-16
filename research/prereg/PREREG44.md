# PREREG44 — CFO style vs genuine concern, and what leaks out

Written 2026-12-15, before any of the data below is extracted. A probe found that the filings archive's 10-K text holds only the main document (no Exhibit 31 certifications). CFO names are therefore taken from the 10-K signature page.

## Questions
1. How much of an MD&A's wording is the CFO's personal style, and how much reflects the firm's situation?
2. When a CFO's language departs from their *own* norm, does it reveal trouble they haven't announced? Here, trouble means adverse 8-K events in the following year.

## Data
- **10-K text:** PleIAs/SEC, filing years 1997-2024.
  - The MD&A is the longest section starting at an "Item 7 … Management's Discussion" heading and running to the next "Item 7A" or "Item 8" heading.
  - The CFO is the name signed "/s/ …" with "Chief Financial Officer" or "Principal Financial Officer" in the following 200 characters, searched in the last 25% of the document.
  - Name key: first and last name, lower case; the middle initial is kept where present.
  - A name key signing as CFO for more than one firm in the same year is dropped as ambiguous.
- **Industry:** 2-digit SIC (ZipLime filers table).
- **Outcomes:** the 8-K item table (research/data/events_8k.csv.gz).

## Features (per MD&A, per 10,000 words unless stated)
- **Style:**
  - words per sentence; mean word length;
  - passive constructions per sentence;
  - uncertainty and hedging words;
  - first-person words (we, our, us);
  - numeric tokens per 100 words;
  - 20 function words, one rate each.
- **Concern:**
  - covenant, refinancing, revolver/credit facility, liquidity, going concern/substantial doubt, impairment, restructuring, material weakness, "no assurance", supplier finance/factoring, rating downgrade;
  - negative minus positive tone words.
  - **Concern index:** the mean of the z-scored items covenant, refinancing, going concern, impairment, restructuring, material weakness, "no assurance", and negative minus positive tone.
- **Adjustment:** every feature has its 2-digit SIC × year median subtracted. Firms with unknown SIC are pooled as one group.

## Test A — style transfer (CFO movers)
- **Mover:** a name key that is CFO at firm A in year y_a, then at firm B (B ≠ A) in year y_b, with 1 ≤ y_b − y_a ≤ 2.
  - B must have at least one filing in the 2 years before y_b under a different CFO name, and at least one from y_b to y_b + 1 under the mover.
- **Measures, for each feature:**
  - ΔB = mean(B, after) − mean(B, before);
  - G = mean(A, the mover's years) − mean(B, before);
  - λ = slope of ΔB on G across movers.
- **Placebo:** replace A with a random other firm in A's SIC2 and the same years, 500 draws. This removes mechanical regression to the mean.
- **Style share** = λ − mean(λ placebo), with a one-sided p-value from the placebo draws.
- **Phrase transport:** the share of A's distinctive 5-word phrases that appear in B after the CFO arrives, minus the same for the placebo firm. "Distinctive" means used in A's MD&A during the mover's years and not in B's MD&A before. Tested by paired t across movers.

**Reading.** A feature is "CFO style" if its style share is > 0 with placebo p < 0.05. Expected: style features transfer, and concern features transfer much less.

## Test B — leaks (all CFOs)
- For each filing with a known CFO who has at least 2 earlier filings, **deviation D = adjusted feature − the CFO's own mean of earlier adjusted values**, at any firm.
- Also measured:
  - the adjusted level L;
  - the firm change F = adjusted feature − the firm's own mean of earlier adjusted values.
- **Outcome:** any of 8-K items 1.03, 2.04, 2.05, 2.06, 3.01 or 4.02 filed by the firm in calendar year (filing year + 1). Each item is also reported on its own.
- **Model:** logistic regression with year dummies.
  - Train on filing years 2004-2013. Test on 2014-2023.
  - Out-of-sample AUC and coefficients for:
    - (i) L for the concern index;
    - (ii) L + F;
    - (iii) L + F + D (concern);
    - (iv) (iii) + D on the style features (hedging, sentence length, passive, word length, first person).
- **A "leak":**
  - adding the CFO-norm deviations (iii → iv, or ii → iii) raises out-of-sample AUC by ≥ 0.01;
  - and the deviation coefficients keep their training-period sign with |t| ≥ 2 when the model is refitted on the test period.

## Not tested here
Prices. A trading test on any leak found would need its own pre-registration.

## Amendment 1 (2026-12-16, after reading the build's name sample, before any analysis)
- The signature regex sometimes ran on into the next word: a repeated first name, a month, or "Vice"/"Senior". That turned "Paul J. Milano March" into "paul march".
- Name keys are now rebuilt from the raw match:
  - drop months, titles and suffixes;
  - take the first name, skip initials (keeping the first as the middle initial), then take the next full word as the surname;
  - stop at a repeat of the first name.
- Coverage: CFO names were found in 70,578 of 208,889 filings. No other change.
