# Strategy library

76 strategy families, each broken into the same components so they can be understood one part at a time, then recombined and tuned. Machine-readable copy: `research/library/catalogue.csv` (rebuild with `python research/library/build_catalogue.py`).

## Components every strategy is made of

| Component | Question it answers | Examples |
|---|---|---|
| Mechanism | Why should this pay, and who is on the other side? | Risk premium, under-reaction, forced flow, liquidity provision, constraint |
| Signal | What is measured? | Past return, accounting ratio, headline, calendar date, filed event |
| Universe and instrument | What is traded? | Large US shares, small caps, ETFs, currencies, futures |
| Construction | How is the position formed? | Cross-section (best minus worst), time series (long or short one asset), event window, calendar window, relative value |
| Timing | When in, when out? | Next open after the signal; hold a fixed period; exit on target, stop or state change |
| Sizing | How much of each? | Equal weight, volatility-scaled, capped per position |
| Hedge | What risk is removed? | Market, sector, duration |
| Regime | When is it switched on? | Trend up or down, volatility high or low, funding stress |
| Costs and capacity | What does it cost, and how big can it get? | Spread, impact, borrow; break-even cost |
| Human driver | Which human need or institutional rule creates the mispricing (see docs/MARKET_MODEL.md)? | Safety, status, belonging, updating, attention, constraint |
| Crowding clock | How long has it been public? | Year first published; returns typically fall after publication |

Study 37 (research/out/publication_split.md): across 16 strategies that worked before publication, returns after publication were 74% lower on average (gross, US data to 2026); a placebo split 10 years earlier shows no comparable fall. Publication date is therefore a real input when choosing strategies.

Publication years are from memory unless the `year_checked` column says `checked`; they will be verified before any study relies on them.

## Equity factors

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| F01 | Size | Attention | risk or neglect | market value | cross-section, month | 1981 (Banz) | After publication: REJECT (37) |
| F02 | Value (book to market) | Narrative | risk or over-extrapolation | book / market value | cross-section, month | 1985 (Rosenberg, Reid & Lanstein) | After publication: REJECT (37); theme lost 2015-19 (13) |
| F03 | Earnings yield | Narrative | over-extrapolation | earnings / price | cross-section, month | 1977 (Basu) | After publication: REJECT (37) |
| F04 | Cash-flow yield | Narrative | over-extrapolation | cash flow / price | cross-section, month | 1994 (Lakonishok, Shleifer & Vishny) | After publication: REJECT (37) |
| F05 | Momentum (12-1 months) | Updating | under-reaction, herding | past 12-month return | cross-section, month | 1993 (Jegadeesh & Titman) | After publication: UNDETERMINED (37) |
| F06 | Short-term reversal | Constraint | liquidity provision | last month's return | cross-section, week to month | 1990 (Jegadeesh; Lehmann) | After publication: REJECT (37); rejected unseen (23) |
| F07 | Long-term reversal | Updating | over-reaction | past 3-5 year return | cross-section, year | 1985 (De Bondt & Thaler) | After publication: REJECT (37) |
| F08 | Profitability | Attention | quality mispriced | gross or operating profit / assets | cross-section, month | 2013 (Novy-Marx) | After publication: UNDETERMINED (37) |
| F09 | Investment / asset growth | Status | empire building, risk | asset growth | cross-section, month | 2004 (Titman, Wei & Xie) | After publication: REJECT (37) |
| F10 | Accruals | Attention | earnings fixation | profit minus cash flow | cross-section, month | 1996 (Sloan) | After publication: REJECT (37) |
| F11 | Net share issuance | Reflexivity | managers time the market | change in shares outstanding | cross-section, month | 2008 (Pontiff & Woodgate) | After publication: REJECT (37) |
| F12 | Low volatility | Novelty | lottery preference, leverage limits | past volatility | cross-section, month | 2006 (Ang, Hodrick, Xing & Zhang) | After publication: REJECT (37) |
| F13 | Low beta | Constraint | leverage constraints | market beta | cross-section, month | 1972 (Black, Jensen & Scholes) | After publication: REJECT (37) |
| F14 | Quality minus junk | Attention | quality mispriced | profitability, growth, safety, payout | cross-section, month | 2019 (Asness, Frazzini & Pedersen) | Not tested |
| F15 | 52-week high | Updating | anchoring | price / 52-week high | cross-section, month | 2004 (George & Hwang) | In ML features (12) |
| F16 | Lottery (max daily return) | Novelty | lottery preference | largest daily return last month | cross-section, month | 2011 (Bali, Cakici & Whitelaw) | Not tested |
| F17 | Industry momentum | Attention | slow diffusion | industry past return | cross-section, month | 1999 (Moskowitz & Grinblatt) | Not tested |
| F18 | Same-month seasonality | Ritual | recurring flows | same calendar month's past returns | cross-section, month | 2008 (Heston & Sadka) | Not tested |
| F19 | F-score | Attention | under-reaction to fundamentals | nine accounting checks | cross-section, year | 2000 (Piotroski) | Parts in batteries (06) |
| F20 | Distress risk | Safety | mispriced failure risk | failure probability | cross-section, month | 2008 (Campbell, Hilscher & Szilagyi) | Not tested |
| F21 | R&D intensity | Attention | intangibles undervalued | R&D capital / market value | cross-section, year | 2001 (Chan, Lakonishok & Sougiannis) | Undetermined (27) |
| F22 | Short interest | Information | informed shorts | shares shorted / float | cross-section, month | 2005 (Asquith, Pathak & Ritter) | Not tested |
| F23 | Customer-supplier links | Attention | limited attention | major customers' returns | cross-section, month | 2008 (Cohen & Frazzini) | Payables variant rejected (40); return-based version not tested |

## Information and text

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| I01 | Earnings drift | Updating | under-reaction | earnings surprise | event, 60 days | 1989 (Bernard & Thomas) | Not tested |
| I02 | Analyst revisions | Updating | slow updating | forecast revisions | cross-section, month | 1979 (Givoly & Lakonishok) | Not tested |
| I03 | News tone | Attention | under-reaction | headline sentiment | event, days | 2007 (Tetlock) | Too small to trade (34, 35) |
| I04 | No-news reversal | Constraint | liquidity vs information | sharp move with or without news | event, days | 2007 (Chan; Tetlock) | Rejected (33) |
| I05 | Annual-report changes | Attention | inattention to filings | year-on-year change in 10-K text | cross-section, month | 2020 (Cohen, Malloy & Nguyen) | Not tested |
| I06 | Insider buying | Information | insiders know more | open-market insider purchases | event, months | 1986 (Seyhun) | Not tested |

## Corporate events

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| E01 | Index additions and deletions | Constraint | forced index buying | index change | event, days | 1986 (Shleifer; Harris & Gurel) | Run-up open lead (11, 24) |
| E02 | Merger arbitrage | Safety | risk transfer | announced deal spread | event, months | 2001 (Mitchell & Pulvino) | Not tested |
| E03 | Spin-offs | Constraint | forced selling by index holders | spin-off | event, months | 1993 (Cusatis, Miles & Woolridge) | Not tested |
| E04 | Share issues | Reflexivity | managers time the market | equity offering | event, months | 1995 (Loughran & Ritter) | Headlines: no effect (34, 35) |
| E05 | Buybacks and dividend rises | Costly signal | signalling | payout announcement | event, days to months | 1995 (Ikenberry, Lakonishok & Vermaelen; Michaely, Thaler & Womack) | Did not carry into 2020-23 (35, 36) |
| E06 | Credit rating changes | Updating | slow diffusion of credit news | rating change | event, months | 2001 (Dichev & Piotroski) | No effect (34, 35) |
| E07 | Finance-function breakdown | Reputation | control failure precedes trouble | CFO exit, auditor change, restatement, late filing | event, months | 2004 (Palmrose, Richardson & Scholz (restatements)) | Data built; not tested |

## Calendar and flows

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| C01 | Month-end rebalancing | Constraint | forced pension rebalancing | month's stock-bond gap | calendar, 3 days | 2025 (Harvey, Mazzoleni & Melone) | Faded after 2018 (10) |
| C02 | Turn of the month | Ritual | salary and pension inflows | last and first days of month | calendar, 4 days | 1987 (Ariel) | After publication: UNDETERMINED (37) |
| C03 | January (small caps) | Constraint | tax-loss selling | January | calendar, 1 month | 1976 (Rozeff & Kinney) | After publication: REJECT (37) |
| C04 | Weekend effect | Attention | information timing | Mondays | calendar, 1 day | 1980 (French) | After publication: REJECT (37) |
| C05 | Pre-holiday | Ritual | mood, short covering | day before a market holiday | calendar, 1 day | 1990 (Ariel) | After publication: REJECT (37) |
| C06 | Halloween (sell in May) | Ritual | seasonal risk appetite | November to April | calendar, 6 months | 2002 (Bouman & Jacobsen) | After publication: UNDETERMINED (37) |
| C07 | Pre-FOMC drift | Safety | risk premium before policy news | day before Fed decisions | calendar, 1 day | 2015 (Lucca & Moench) | Not tested |
| C08 | Treasury auction cycle | Constraint | dealer balance-sheet limits | auction dates | calendar, 10 days | 2011 (Lou, Yan & Zhang) | After publication: REJECT (37); negative after 2018 (20, 22) |
| C09 | Dividend capture | Constraint | tax clienteles | ex-dividend dates | event, days | 1970 (Elton & Gruber) | No effect (19) |
| C10 | Currency flows around dividends and coupons | Constraint | forced conversion | payment and fixing dates | calendar, 3 days | (our idea) | Coupon story rejected (15-18) |

## Cross-asset

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| M01 | Trend (time-series momentum) | Updating | slow adjustment, hedging demand | own past 12-month return | time series, month | 2012 (Moskowitz, Ooi & Pedersen) | After publication: UNDETERMINED (37); no better than holding (14) |
| M02 | Currency carry | Safety | crash-risk premium | interest-rate gap | cross-section, month | 1984 (Fama) | Not tested |
| M03 | Currency value | Updating | slow reversion to fair value | real exchange rate | cross-section, quarter | 1996 (Rogoff (PPP survey)) | Not tested |
| M04 | Bond carry and curve | Safety | term premium | yield-curve slope | time series, month | 1987 (Fama & Bliss) | Not tested |
| M05 | Commodity carry | Survival | hedging pressure | futures curve shape | cross-section, month | 2006 (Gorton & Rouwenhorst; Erb & Harvey) | Not tested |
| M06 | Volatility risk premium | Safety | insurance selling | implied minus realised volatility | time series, month | 2003 (Bakshi & Kapadia) | Not tested |
| M07 | Risk parity | Constraint | leverage aversion | inverse volatility weights | allocation, month | 2012 (Asness, Frazzini & Pedersen) | Used as sizing in trend (14) |
| M08 | Market-regime timing | Safety | stress changes who can bear risk | volatility, funding, dealer drawdown | regime, month | (our framing) | Scarcity model rejected on 2018-26 (22) |

## Relative value

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| R01 | Pairs trading | Constraint | temporary divergence | spread between similar shares | relative value, weeks | 2006 (Gatev, Goetzmann & Rouwenhorst) | Not tested |
| R02 | Dual listings | Belonging | segmented holders | price gap between listings | relative value, weeks | 1999 (Froot & Dabora) | Not tested |
| R03 | Closed-end fund discounts | Belonging | investor sentiment | discount to NAV | relative value, months | 1991 (Lee, Shleifer & Thaler) | Not tested |
| R04 | Snap-back after liquidity shocks | Constraint | liquidity provision | sharp fall in liquid shares | event, days | 1990 ((reversal literature)) | Crisis-only (01, 02) |

## Treasury (ours)

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| T01 | Refinancing wall | Safety | repricing of cheap debt | debt due in 1-5 years, low rate paid | cross-section, 1-3 years | (our idea) | Business link holds; no profit (27-30) |
| T02 | Supplier-finance reliance | Safety | hidden borrowing | supplier finance / payables | cross-section, year | (our idea) | Described; gate 1 pending |
| T03 | Treasury event chain | Safety | CFO playbook is sequential | filed events and annual-report language | hidden Markov states, months | (our idea) | Cascade model: transitions real (half-life 34 days), no contagion, no year-ahead forecast gain (46) |
| T05 | Customer payables stretch → short suppliers | Safety | customer squeezes suppliers' cash | customer's excess change in payables days | event, to supplier's next filing | (our idea) | Rejected: no business link, no profit (40) |
| T04 | Profit backed by cash | Attention | accrual variant | cash flow / profit | cross-section, month | (variant of F10) | Failed on 2023-26 (06) |

## Human drives

| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |
|---|---|---|---|---|---|---|---|
| H01 | Narrative valuation (long-horizon CAPE) | Narrative | stories run ahead of fundamentals, then revert | cyclically adjusted P/E | time series, 5-10 years | 1998 (Campbell & Shiller) | Hold-out 2013-: Sharpe 0.80 vs ISA 0.75; CONTINUE, does not improve ISA (43) |
| H02 | Buy the panic (VIX 30 or more) | Safety | fearful and forced selling overshoots | VIX level | time series, 12 months | 2000 (Whaley) | Overlay Sharpe 0.40, blend lowers ISA Sharpe (43) |
| H03 | Regime switching (hidden Markov) | Updating | trending and choppy states persist | filtered state probability | regime, weeks | 1989 (Hamilton) | Hold-out 2013-: Sharpe 0.81 vs ISA 0.75; CONTINUE, +0.06 on ISA (43) |
| H04 | Under- then over-reaction | Updating | people update too slowly, then too fast | streaks of same-sign news | event, months to years | 1998 (Barberis, Shleifer & Vishny) | Explains F05 and F07; not tested on its own |
| H05 | Fade forced selling (fire sales) | Constraint | flow without news reverses | fund outflow pressure on holdings | event, months | 2007 (Coval & Stafford) | Not tested; nearest is I04 (rejected) |
| H06 | Inelastic markets (flow multiplier) | Constraint | few holders absorb flows, so prices move a lot | aggregate fund flows | time series, quarters | 2021 (Gabaix & Koijen) | Not tested |
| H07 | Reflexivity loop | Reflexivity | price moves change fundamentals: cheap capital, analysts chase | price move then issuance, M&A, revisions | event, quarters | 1987 (Soros) | Not tested; design in docs/MARKET_MODEL.md |
| H08 | Fade contagion in innocent peers | Reputation | group reputation: one scandal reprices the group | peer falls on another firm's bad news | event, weeks | 1992 (Lang & Stulz) | Hold-out 2018-25: Sharpe −0.08 (43) |
| H09 | Status spending follows top-decile wealth | Status | rank is relative; luxury is a Veblen good | equity and property wealth growth | time series, quarters | (our framing; Veblen 1899) | Not run: FRED blocked from GitHub (43) |
| H10 | Fear-asset trend (gold) | Belonging | belief-driven assets herd, supply-driven ones revert | gold 12-month return | time series, month | (discussion) | Hold-out 2013-: Sharpe 0.34; UNDETERMINED (43) |
| H11 | Ritual and gifting seasons | Ritual | feasts and gifting fix spending dates | Christmas, Diwali, Lunar New Year, Valentine's | calendar, weeks | (our idea) | Hold-out 2013-: Sharpe 0.30; UNDETERMINED (43) |
| H12 | Flow vs fundamentals split | Attention | moves without business news reverse; with news they drift | stock-specific move, earnings day or not | event, 20-60 days | 2003 (Chan) | Drift −0.41, flow −0.57 Sharpe on 2018-25; REJECT (43) |
| H13 | CFO departs from own writing norm | Updating | stress shows in how a person writes before it is announced | MD&A wording minus the CFO's own past average | event, next year | (our idea; Li 2008 on readability) | No useful leak: +0.004 AUC; longer-than-usual sentences a weak stable warning (44) |
