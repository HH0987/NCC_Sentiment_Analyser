# Stock-take, 8 December 2026

## What has been tested
About 1,900 strategy or feature tests under 32 written-down hypotheses (PREREG1-32), all on structured numbers.

| Family | What | Outcome |
|---|---|---|
| Price patterns | 131 share strategies, 150 ETF decision trees, one-week reversal at realistic costs | What chance produces. Reversal pays only in crises. |
| Accounting figures | 119 fundamentals (plain and within sector), 25 bank and 119 small-company rules, ML on 108 features, 12 themes, 800 filing figures, 400 random pairs | What chance produces. Good back-tests did not persist. |
| Forced flows | Month-end rebalancing, index additions, rand coupons and dividends, share dividends, Treasury auctions, dealer scarcity | Right sign, weak, faded since about 2018. |
| Reasoned chains | 4 five-step strategies, step 4 for 24 chains, refinancing beyond the forecast window | The business steps hold; prices already reflect them. |
| Trend | Ten asset-class ETFs | Protection in bad years, no extra return. |

Confirmed edges: none. Rejected with evidence: about 15 single ideas and roughly two thirds of the batteries. The rest: not shown to work.

Leads on file, none tradable yet: the run-up before index additions (needs announcement dates); late filers reacting worse at the annual report (weak); the unexplained month-end dollar pattern; the US long-bond ETF rebound (closed).

## What was learned
1. Standard public numbers in large liquid markets are competed away at our scale.
2. A step anyone can compute from a filing is already in the price. The profitable step is "investors have not noticed", and it must be tested directly.
3. Deep condition trees cannot be measured from one instrument's history: each condition halves the sample.
4. Searching wider produces more convincing luck, not more profit.
5. The method works: pre-registration, placebos, a hold-out and the three-way standard caught every false positive, including two that looked like passes.

## Where the work drifted
The project's design (README) is: scrape financial text (news and Reddit), score it, and predict next-day moves, with a dislocation detector for price moves that the text does not explain. The aim is one to five trades a day, with the information edge coming from treasury and settlement knowledge.
- Not one of the 32 hypotheses used text. The text source planned in the database design was never built.
- The work moved to numbers because they were at hand and quick to test, and because the SEC blocked scripted access to filings. Each null result suggested another nearby numbers test.
- It also moved away from one to five trades a day (to monthly portfolios of 200 shares, then multi-year holds) and away from the treasury angle (to generic quant factors).

## Getting back on track
Text is the one place lesson 2 leaves open: reading costs labour, so "investors have not noticed" can be true there.

Phase A, the original design, testable with free data:
- Data: FNSPID news archive (Hugging Face): dated headlines by ticker, 1999-2023. Prices we already hold.
- Chain: if a share moves sharply and there is no news, it was a liquidity shock and tends to reverse; if there is news, it was information and tends to continue. This is the README's dislocation detector with a real news archive behind it.
- Fits one to five trades a day. Thousands of events, so it can be accepted or rejected properly. The basic effect is published, so the first run is a baseline, not the edge.

Phase B, where the edge could be:
- Classify the text by treasury content: refinancing, covenant waivers, credit-line draws, dividend cuts, going-concern wording, supplier finance. Headlines from FNSPID; the liquidity sections of annual reports from EDGAR-CORPUS (1993-2020, already split by section, no SEC scraping).
- Test whether the market under-reacts to these specific events, using the four-gate method and the step-4 test.

Phase C:
- Anything that passes goes to a forward log on the existing live news feed, then small capital.

First step: download a sample of FNSPID on GitHub and describe it (coverage by year and ticker, whether items carry a time of day, duplicates). No back-test until that is known.

Rules that stay: write the rule first, placebo, hold-out, the three-way decision standard, no client data.
