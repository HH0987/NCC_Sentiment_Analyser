# Market model: why prices move, and who is on the other side

This is the explanatory frame behind the strategy library (`docs/STRATEGY_LIBRARY.md`). Every strategy there has a **human driver**: the human need, or the institutional rule, that creates the mispricing. That driver tells us who is paying us, and why they keep doing it.

Figures quoted from the December 2026 discussion that produced this frame are marked *discussion*. They have not been reproduced in this repo, so treat them as hypotheses.

## 1. Layers of human drives

From the slowest-changing layer to the fastest.

| Layer | Why it is wired in | Behaviour it drives | Where it shows in markets | Library driver |
|---|---|---|---|---|
| Survival: air, water, food, warmth, sleep | Missing any of them kills you | Work for income, live near resources, daily routines | Food, energy, water, housing. Inelastic, steady demand | Survival |
| Safety and control | A loss could be fatal; a gain was only a bonus | Loss aversion (losses hurt about twice as much), insurance, hoarding, dislike of uncertainty | Gold, Treasuries, the volatility premium; falls come faster than rises | Safety |
| Belonging | Alone you died; in a group you survived | Tribes, reciprocity, gifts, conformity, imitation | Herding, momentum, brand loyalty, home bias | Belonging |
| Status | Rank decided access to food, mates and protection | Relative comparison, signalling, competitive generosity, guarding reputation | Luxury (Veblen goods), empire building, reputational contagion | Status, Reputation, Costly signal |
| Meaning and ritual | Shared stories bind groups and make sense of mortality | Feasts, holidays, gifting seasons, legacy, identity | Seasonal spending, narrative valuations and bubbles | Ritual, Narrative |
| Curiosity and novelty | Exploring found new resources | Chasing the new, play, lottery-like bets | Tech hype, lottery stocks | Novelty |

Two more drivers are not human needs but come from how people and institutions process information and follow rules:
- **Updating and attention.**
  - People underreact to new evidence, then overreact once a streak forms. This gives momentum first and reversal later (Barberis, Shleifer & Vishny 1998).
  - Attention is scarce, so neglected firms and slow-to-read filings stay mispriced longer.
  - Library drivers: Updating, Attention, Information.
- **Constraint.**
  - Institutions must act on fixed rules, whatever the price: index changes, rebalancing, tax dates, leverage limits, auctions, dealer balance sheets.
  - Corporate treasuries belong here. Their mantra is "do the job, risk the least, cost the least", so they hedge at the benchmark fix, pay on fixed days and park cash in money-market funds. They are predictable and price-insensitive, but they act mainly in funding markets (repo, commercial paper, FX swaps), not in equities.

## 2. Mechanics that cut across all layers

- **We act first and explain afterwards.** People's stated reasons are unreliable, so watch what they do, not what they say (Nisbett & Wilson 1977).
- **Costly signals build trust.** Anything cheap to fake is discounted: gifts, commitment, company guidance.
- **Reciprocity keeps a ledger.** Networks run on favours owed.
- **Updating is slow, then too fast.**
- **Reputation is slow to build and quick to lose.** This holds for people and for groups: one firm's scandal reprices its peers.

## 3. The market machine

- **Humans light the fire; systematic flows are the accelerant.** These flows trade mechanically against the move: trend followers, volatility-targeting funds and options dealers hedging all sell into falls and buy into rallies. Example: the August 2024 yen-carry unwind. *(Discussion: algorithms carry about 60-75% of US equity volume and passive funds hold more than half of US fund assets. Not verified here.)*
- **Price discovery is concentrated.** Passive money does not judge value, so prices are set by a shrinking group of active traders and by the rules written into algorithms.
- **Reflexivity (Soros 1987).** A move caused by flows changes beliefs, and can change the fundamentals themselves: a high share price means cheap capital, which funds acquisitions, which leads to upgrades. Booms feed on themselves until flows or credit stop growing.
- **Inelastic markets (Gabaix & Koijen 2021).** Few holders absorb flows, so money moves prices far more than value models expect. *(Discussion: about $5 of market value per $1 of flow.)*

## 4. Regimes as a hidden Markov chain

The market, and each company's treasury (T03), moves between states we cannot see directly. We only see their symptoms.

- **States:** for markets, trending vs choppy, or calm vs stressed. For a company: comfortable → stretched → refinancing pressure → stressed → distressed.
- **Transition matrix:** the chance of staying or switching each period.
  - A stay probability p gives an expected stay of 1 / (1 − p) periods; for example, p = 0.95 gives 20 days.
  - Duration and switching are where trend followers lose money.
- **Emissions:** what each state produces. For markets, a return distribution per state. For companies, filed events and annual-report language.
- **Daily update (Hamilton filter):**
  1. Push yesterday's state probabilities through the matrix.
  2. Multiply each by how likely today's observation is in that state.
  3. Normalise. The result is tomorrow's prior.
- **Fitting:** Baum-Welch (expectation-maximisation) learns the matrix and the emissions from history. Run it from several starting points, because it can get stuck.
- **Change points:** Bayesian online change-point detection (Adams & MacKay 2007) tracks how long the current regime has lasted.
- **The edge:** detecting a switch faster than other traders, not labelling regimes afterwards. People are poor at this kind of updating, which is the BSV result above.

**Trend vs crashes.** Trend following reacts only after a move. It hedges slow, grinding declines (2008, 2022) and loses in fast V-shaped crashes (February 2018, March 2020). Short volatility loses in both. Selling volatility is selling crash insurance: it looks uncorrelated in calm markets and moves with equities in a crash, together with credit, FX carry and merger arbitrage.

## 5. What our own tests say about this model

| Finding | Study | What it means for the model |
|---|---|---|
| Published strategies lose about 74% of their returns after publication; a placebo split shows no such fall | 37 | Once a driver is widely known, the people on the other side are crowded out. Unpublished drivers matter most. |
| A calendar of scheduled events explains none of the factor or trend P&L | 38 | Ritual and constraint dates are priced in. |
| Only shock days (VIX +20%) concentrate P&L; same-day moves in other markets explain 61% of the market | 38, 39 | Safety layer: fear moves everything together. |
| Market-wide information can't explain long-short P&L, because exposures rotate | 39 | Attribution must be done holding by holding. |
| Treasury flows hit funding markets; the supplier squeeze does not reach supplier receivables | 40-42 | Supply-chain finance and quarter-end window dressing break the transmission. |
| Revenue does pass from customers to suppliers in medians (exploratory) | 41 | A real business link, but priced within days. |

## 6. How to turn a driver into a test

For every new idea, fill in five lines before writing any code:

1. **Driver:** which layer or rule.
2. **Signal:** what we measure, and when it is public.
3. **Who is on the other side:** who pays us, and why they can't stop.
4. **Why it isn't arbitraged away:** limits to capital, mandates, attention.
5. **Crowding clock:** when it was first published.

Then pre-register it and test it under `research/reports/DECISIONS.md`.

**Tests ready to design from this frame**
- **Reflexivity (H07):** using our 8-K and fundamentals tables, check:
  - whether price moves predict later equity issuance, acquisitions and analyst revisions;
  - index additions as a natural experiment: price moves without news, then does the business change?
  - whether the loop reverses when issuance stops.
- **Flows vs fundamentals (H12):** split each stock's move into market, sector and stock-specific parts, and tag the stock-specific shocks as results-day (8-K 2.02) or not. Then check whether the shock keeps going (a real business change) or reverses (flow noise).
- **Regime filter (H03):** fit a two-state hidden Markov model on held-out years and test whether it switches trend positions earlier than a moving-average rule, net of whipsaw.
- **Status (H09):** test whether luxury share returns follow equity and property wealth growth more than incomes.

## Sources

- Barberis, Shleifer & Vishny (1998)
- Hamilton (1989)
- Soros, *The Alchemy of Finance* (1987)
- Gabaix & Koijen (2021)
- Coval & Stafford (2007)
- Carr & Wu (2009); Bollerslev, Tauchen & Zhou (2009)
- Adams & MacKay (2007)
- Nisbett & Wilson (1977)
- Dunbar, Mauss, Tajfel, Greif (background on groups and reputation)

The publication years follow standard citations and were not checked online.
