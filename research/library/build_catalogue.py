"""The strategy library: every strategy family we know of, broken into components. Writes catalogue.csv and docs/STRATEGY_LIBRARY.md.
    python research/library/build_catalogue.py
Publication years are from memory unless marked 'checked'; they are to be verified before any study relies on them.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# id, family, name, mechanism, signal, instrument, construction, holding, year, first source, year_check, data, status
S = [
 # Equity cross-section
 ("F01", "Equity factors", "Size", "risk or neglect", "market value", "US shares", "cross-section", "month", 1981, "Banz", "memory", "French factor (1926-)", "After publication: REJECT (37)"),
 ("F02", "Equity factors", "Value (book to market)", "risk or over-extrapolation", "book / market value", "US shares", "cross-section", "month", 1985, "Rosenberg, Reid & Lanstein", "memory", "French factor (1926-)", "After publication: REJECT (37); theme lost 2015-19 (13)"),
 ("F03", "Equity factors", "Earnings yield", "over-extrapolation", "earnings / price", "US shares", "cross-section", "month", 1977, "Basu", "memory", "French sorts (1951-)", "After publication: REJECT (37)"),
 ("F04", "Equity factors", "Cash-flow yield", "over-extrapolation", "cash flow / price", "US shares", "cross-section", "month", 1994, "Lakonishok, Shleifer & Vishny", "memory", "French sorts (1951-)", "After publication: REJECT (37)"),
 ("F05", "Equity factors", "Momentum (12-1 months)", "under-reaction, herding", "past 12-month return", "US shares", "cross-section", "month", 1993, "Jegadeesh & Titman", "memory", "French factor (1927-)", "After publication: UNDETERMINED (37)"),
 ("F06", "Equity factors", "Short-term reversal", "liquidity provision", "last month's return", "US shares", "cross-section", "week to month", 1990, "Jegadeesh; Lehmann", "memory", "French factor (1926-)", "After publication: REJECT (37); rejected unseen (23)"),
 ("F07", "Equity factors", "Long-term reversal", "over-reaction", "past 3-5 year return", "US shares", "cross-section", "year", 1985, "De Bondt & Thaler", "memory", "French factor (1931-)", "After publication: REJECT (37)"),
 ("F08", "Equity factors", "Profitability", "quality mispriced", "gross or operating profit / assets", "US shares", "cross-section", "month", 2013, "Novy-Marx", "memory", "French factor (1963-)", "After publication: UNDETERMINED (37)"),
 ("F09", "Equity factors", "Investment / asset growth", "empire building, risk", "asset growth", "US shares", "cross-section", "month", 2004, "Titman, Wei & Xie", "memory", "French factor (1963-)", "After publication: REJECT (37)"),
 ("F10", "Equity factors", "Accruals", "earnings fixation", "profit minus cash flow", "US shares", "cross-section", "month", 1996, "Sloan", "memory", "French sorts (1963-)", "After publication: REJECT (37)"),
 ("F11", "Equity factors", "Net share issuance", "managers time the market", "change in shares outstanding", "US shares", "cross-section", "month", 2008, "Pontiff & Woodgate", "memory", "French sorts (1963-)", "After publication: REJECT (37)"),
 ("F12", "Equity factors", "Low volatility", "lottery preference, leverage limits", "past volatility", "US shares", "cross-section", "month", 2006, "Ang, Hodrick, Xing & Zhang", "memory", "French sorts (1963-)", "After publication: REJECT (37)"),
 ("F13", "Equity factors", "Low beta", "leverage constraints", "market beta", "US shares", "cross-section", "month", 1972, "Black, Jensen & Scholes", "memory", "French sorts (1963-)", "After publication: REJECT (37)"),
 ("F14", "Equity factors", "Quality minus junk", "quality mispriced", "profitability, growth, safety, payout", "US shares", "cross-section", "month", 2019, "Asness, Frazzini & Pedersen", "memory", "AQR data (not held)", "Not tested"),
 ("F15", "Equity factors", "52-week high", "anchoring", "price / 52-week high", "US shares", "cross-section", "month", 2004, "George & Hwang", "memory", "Prices (held)", "In ML features (12)"),
 ("F16", "Equity factors", "Lottery (max daily return)", "lottery preference", "largest daily return last month", "US shares", "cross-section", "month", 2011, "Bali, Cakici & Whitelaw", "memory", "Prices (held)", "Not tested"),
 ("F17", "Equity factors", "Industry momentum", "slow diffusion", "industry past return", "US industries", "cross-section", "month", 1999, "Moskowitz & Grinblatt", "memory", "French industry portfolios", "Not tested"),
 ("F18", "Equity factors", "Same-month seasonality", "recurring flows", "same calendar month's past returns", "US shares", "cross-section", "month", 2008, "Heston & Sadka", "memory", "Prices (held)", "Not tested"),
 ("F19", "Equity factors", "F-score", "under-reaction to fundamentals", "nine accounting checks", "US shares", "cross-section", "year", 2000, "Piotroski", "memory", "SEC company facts (held)", "Parts in batteries (06)"),
 ("F20", "Equity factors", "Distress risk", "mispriced failure risk", "failure probability", "US shares", "cross-section", "month", 2008, "Campbell, Hilscher & Szilagyi", "memory", "Needs delisted prices", "Not tested"),
 ("F21", "Equity factors", "R&D intensity", "intangibles undervalued", "R&D capital / market value", "US shares", "cross-section", "year", 2001, "Chan, Lakonishok & Sougiannis", "memory", "SEC company facts (held)", "Undetermined (27)"),
 ("F22", "Equity factors", "Short interest", "informed shorts", "shares shorted / float", "US shares", "cross-section", "month", 2005, "Asquith, Pathak & Ritter", "memory", "FINRA (partial, free)", "Not tested"),
 ("F23", "Equity factors", "Customer-supplier links", "limited attention", "major customers' returns", "US shares", "cross-section", "month", 2008, "Cohen & Frazzini", "memory", "Customer links built (40)", "Payables variant rejected (40); return-based version not tested"),
 # Information and text
 ("I01", "Information and text", "Earnings drift", "under-reaction", "earnings surprise", "US shares", "event", "60 days", 1989, "Bernard & Thomas", "memory", "Needs earnings surprises", "Not tested"),
 ("I02", "Information and text", "Analyst revisions", "slow updating", "forecast revisions", "US shares", "cross-section", "month", 1979, "Givoly & Lakonishok", "memory", "Paid data", "Not tested"),
 ("I03", "Information and text", "News tone", "under-reaction", "headline sentiment", "US shares", "event", "days", 2007, "Tetlock", "memory", "FNSPID (held)", "Too small to trade (34, 35)"),
 ("I04", "Information and text", "No-news reversal", "liquidity vs information", "sharp move with or without news", "US shares", "event", "days", 2007, "Chan; Tetlock", "memory", "FNSPID (held)", "Rejected (33)"),
 ("I05", "Information and text", "Annual-report changes", "inattention to filings", "year-on-year change in 10-K text", "US shares", "cross-section", "month", 2020, "Cohen, Malloy & Nguyen", "memory", "Annual-report language (built)", "Not tested"),
 ("I06", "Information and text", "Insider buying", "insiders know more", "open-market insider purchases", "US shares", "event", "months", 1986, "Seyhun", "memory", "SEC Form 4 in filings archive", "Not tested"),
 # Corporate events
 ("E01", "Corporate events", "Index additions and deletions", "forced index buying", "index change", "US shares", "event", "days", 1986, "Shleifer; Harris & Gurel", "memory", "Membership (held); needs announcement dates", "Run-up open lead (11, 24)"),
 ("E02", "Corporate events", "Merger arbitrage", "risk transfer", "announced deal spread", "US shares", "event", "months", 2001, "Mitchell & Pulvino", "memory", "8-K items (built); deal terms not", "Not tested"),
 ("E03", "Corporate events", "Spin-offs", "forced selling by index holders", "spin-off", "US shares", "event", "months", 1993, "Cusatis, Miles & Woolridge", "memory", "8-K items (built)", "Not tested"),
 ("E04", "Corporate events", "Share issues", "managers time the market", "equity offering", "US shares", "event", "months", 1995, "Loughran & Ritter", "memory", "8-K items (built)", "Headlines: no effect (34, 35)"),
 ("E05", "Corporate events", "Buybacks and dividend rises", "signalling", "payout announcement", "US shares", "event", "days to months", 1995, "Ikenberry, Lakonishok & Vermaelen; Michaely, Thaler & Womack", "memory", "Headlines (held)", "Did not carry into 2020-23 (35, 36)"),
 ("E06", "Corporate events", "Credit rating changes", "slow diffusion of credit news", "rating change", "US shares", "event", "months", 2001, "Dichev & Piotroski", "memory", "Headlines (held)", "No effect (34, 35)"),
 ("E07", "Corporate events", "Finance-function breakdown", "control failure precedes trouble", "CFO exit, auditor change, restatement, late filing", "US shares", "event", "months", 2004, "Palmrose, Richardson & Scholz (restatements)", "memory", "8-K items (built)", "Data built; not tested"),
 # Calendar and flows
 ("C01", "Calendar and flows", "Month-end rebalancing", "forced pension rebalancing", "month's stock-bond gap", "SPY / AGG", "calendar", "3 days", 2025, "Harvey, Mazzoleni & Melone", "checked", "ETFs (held)", "Faded after 2018 (10)"),
 ("C02", "Calendar and flows", "Turn of the month", "salary and pension inflows", "last and first days of month", "S&P 500", "calendar", "4 days", 1987, "Ariel", "memory", "Index (Yahoo, 1950-)", "After publication: UNDETERMINED (37)"),
 ("C03", "Calendar and flows", "January (small caps)", "tax-loss selling", "January", "small caps", "calendar", "1 month", 1976, "Rozeff & Kinney", "memory", "French size factor", "After publication: REJECT (37)"),
 ("C04", "Calendar and flows", "Weekend effect", "information timing", "Mondays", "S&P 500", "calendar", "1 day", 1980, "French", "memory", "Index (Yahoo, 1950-)", "After publication: REJECT (37)"),
 ("C05", "Calendar and flows", "Pre-holiday", "mood, short covering", "day before a market holiday", "S&P 500", "calendar", "1 day", 1990, "Ariel", "memory", "Index (Yahoo, 1950-)", "After publication: REJECT (37)"),
 ("C06", "Calendar and flows", "Halloween (sell in May)", "seasonal risk appetite", "November to April", "S&P 500", "calendar", "6 months", 2002, "Bouman & Jacobsen", "memory", "Index (Yahoo, 1950-)", "After publication: UNDETERMINED (37)"),
 ("C07", "Calendar and flows", "Pre-FOMC drift", "risk premium before policy news", "day before Fed decisions", "S&P 500", "calendar", "1 day", 2015, "Lucca & Moench", "memory", "Needs FOMC date history", "Not tested"),
 ("C08", "Calendar and flows", "Treasury auction cycle", "dealer balance-sheet limits", "auction dates", "Treasury ETFs", "calendar", "10 days", 2011, "Lou, Yan & Zhang", "checked", "Treasury auction data (free)", "After publication: REJECT (37); negative after 2018 (20, 22)"),
 ("C09", "Calendar and flows", "Dividend capture", "tax clienteles", "ex-dividend dates", "US shares", "event", "days", 1970, "Elton & Gruber", "memory", "Prices with dividends (held)", "No effect (19)"),
 ("C10", "Calendar and flows", "Currency flows around dividends and coupons", "forced conversion", "payment and fixing dates", "USD/ZAR, GBP/ZAR", "calendar", "3 days", None, "(our idea)", "", "Yahoo FX (held)", "Coupon story rejected (15-18)"),
 # Cross-asset and macro
 ("M01", "Cross-asset", "Trend (time-series momentum)", "slow adjustment, hedging demand", "own past 12-month return", "futures, ETFs", "time series", "month", 2012, "Moskowitz, Ooi & Pedersen", "memory", "ETFs (held)", "After publication: UNDETERMINED (37); no better than holding (14)"),
 ("M02", "Cross-asset", "Currency carry", "crash-risk premium", "interest-rate gap", "currencies", "cross-section", "month", 1984, "Fama", "memory", "Needs short rates per currency", "Not tested"),
 ("M03", "Cross-asset", "Currency value", "slow reversion to fair value", "real exchange rate", "currencies", "cross-section", "quarter", 1996, "Rogoff (PPP survey)", "memory", "Needs price indices", "Not tested"),
 ("M04", "Cross-asset", "Bond carry and curve", "term premium", "yield-curve slope", "government bonds", "time series", "month", 1987, "Fama & Bliss", "memory", "Treasury yields (free)", "Not tested"),
 ("M05", "Cross-asset", "Commodity carry", "hedging pressure", "futures curve shape", "commodities", "cross-section", "month", 2006, "Gorton & Rouwenhorst; Erb & Harvey", "memory", "Needs futures curves", "Not tested"),
 ("M06", "Cross-asset", "Volatility risk premium", "insurance selling", "implied minus realised volatility", "VIX futures, options", "time series", "month", 2003, "Bakshi & Kapadia", "memory", "VIX (held); options not", "Not tested"),
 ("M07", "Cross-asset", "Risk parity", "leverage aversion", "inverse volatility weights", "multi-asset", "allocation", "month", 2012, "Asness, Frazzini & Pedersen", "memory", "ETFs (held)", "Used as sizing in trend (14)"),
 ("M08", "Cross-asset", "Market-regime timing", "stress changes who can bear risk", "volatility, funding, dealer drawdown", "multi-asset", "regime", "month", None, "(our framing)", "", "Free", "Scarcity model rejected on 2018-26 (22)"),
 # Relative value and liquidity provision
 ("R01", "Relative value", "Pairs trading", "temporary divergence", "spread between similar shares", "US shares", "relative value", "weeks", 2006, "Gatev, Goetzmann & Rouwenhorst", "memory", "Prices (held)", "Not tested"),
 ("R02", "Relative value", "Dual listings", "segmented holders", "price gap between listings", "dual-listed shares", "relative value", "weeks", 1999, "Froot & Dabora", "memory", "Prices (Yahoo)", "Not tested"),
 ("R03", "Relative value", "Closed-end fund discounts", "investor sentiment", "discount to NAV", "closed-end funds", "relative value", "months", 1991, "Lee, Shleifer & Thaler", "memory", "Needs NAV history", "Not tested"),
 ("R04", "Relative value", "Snap-back after liquidity shocks", "liquidity provision", "sharp fall in liquid shares", "US shares", "event", "days", 1990, "(reversal literature)", "memory", "Prices (held)", "Crisis-only (01, 02)"),
 # Our treasury ideas (unpublished)
 ("T01", "Treasury (ours)", "Refinancing wall", "repricing of cheap debt", "debt due in 1-5 years, low rate paid", "US shares", "cross-section", "1-3 years", None, "(our idea)", "", "SEC company facts (held)", "Business link holds; no profit (27-30)"),
 ("T02", "Treasury (ours)", "Supplier-finance reliance", "hidden borrowing", "supplier finance / payables", "US shares", "cross-section", "year", None, "(our idea)", "", "SEC company facts 2022- (held)", "Described; gate 1 pending"),
 ("T03", "Treasury (ours)", "Treasury event chain", "CFO playbook is sequential", "filed events and annual-report language", "US shares", "hidden Markov states", "months", None, "(our idea)", "", "8-K items and 10-K language (built)", "Cascade model: transitions real (half-life 34 days), no contagion, no year-ahead forecast gain (46)"),
 ("T05", "Treasury (ours)", "Customer payables stretch → short suppliers", "customer squeezes suppliers' cash", "customer's excess change in payables days", "US shares", "event", "to supplier's next filing", None, "(our idea)", "", "10-K links and point-in-time fundamentals (built)", "Rejected: no business link, no profit (40)"),
 ("T04", "Treasury (ours)", "Profit backed by cash", "accrual variant", "cash flow / profit", "US shares", "cross-section", "month", None, "(variant of F10)", "", "SEC company facts (held)", "Failed on 2023-26 (06)"),
 ('H01', "Human drives", 'Narrative valuation (long-horizon CAPE)', 'stories run ahead of fundamentals, then revert', 'cyclically adjusted P/E', 'S&P 500', 'time series', '5-10 years', 1998, 'Campbell & Shiller', 'memory', 'Shiller data (free, 1881-)', 'Hold-out 2013-: Sharpe 0.80 vs ISA 0.75; CONTINUE, does not improve ISA (43)'),
 ('H02', "Human drives", 'Buy the panic (VIX 30 or more)', 'fearful and forced selling overshoots', 'VIX level', 'S&P 500', 'time series', '12 months', 2000, 'Whaley', 'memory', 'VIX (held)', 'Overlay Sharpe 0.40, blend lowers ISA Sharpe (43)'),
 ('H03', "Human drives", 'Regime switching (hidden Markov)', 'trending and choppy states persist', 'filtered state probability', 'multi-asset', 'regime', 'weeks', 1989, 'Hamilton', 'memory', 'Prices (held)', 'Hold-out 2013-: Sharpe 0.81 vs ISA 0.75; CONTINUE, +0.06 on ISA (43)'),
 ('H04', "Human drives", 'Under- then over-reaction', 'people update too slowly, then too fast', 'streaks of same-sign news', 'US shares', 'event', 'months to years', 1998, 'Barberis, Shleifer & Vishny', 'memory', 'Prices and headlines (held)', 'Explains F05 and F07; not tested on its own'),
 ('H05', "Human drives", 'Fade forced selling (fire sales)', 'flow without news reverses', 'fund outflow pressure on holdings', 'US shares', 'event', 'months', 2007, 'Coval & Stafford', 'memory', 'Needs fund holdings (13F in filings archive)', 'Not tested; nearest is I04 (rejected)'),
 ('H06', "Human drives", 'Inelastic markets (flow multiplier)', 'few holders absorb flows, so prices move a lot', 'aggregate fund flows', 'US equity market', 'time series', 'quarters', 2021, 'Gabaix & Koijen', 'memory', 'Needs flow data (ICI monthly, free)', 'Not tested'),
 ('H07', "Human drives", 'Reflexivity loop', 'price moves change fundamentals: cheap capital, analysts chase', 'price move then issuance, M&A, revisions', 'US shares', 'event', 'quarters', 1987, 'Soros', 'memory', '8-K items and fundamentals (built)', 'Not tested; design in docs/MARKET_MODEL.md'),
 ('H08', "Human drives", 'Fade contagion in innocent peers', 'group reputation: one scandal reprices the group', "peer falls on another firm's bad news", 'US shares', 'event', 'weeks', 1992, 'Lang & Stulz', 'memory', 'Prices and 8-K items (built)', 'Hold-out 2018-25: Sharpe −0.08 (43)'),
 ('H09', "Human drives", 'Status spending follows top-decile wealth', 'rank is relative; luxury is a Veblen good', 'equity and property wealth growth', 'luxury shares', 'time series', 'quarters', None, '(our framing; Veblen 1899)', '', 'Prices (Yahoo)', 'Not run: FRED blocked from GitHub (43)'),
 ('H10', "Human drives", 'Fear-asset trend (gold)', 'belief-driven assets herd, supply-driven ones revert', 'gold 12-month return', 'gold', 'time series', 'month', None, '(discussion)', '', 'Gold prices (free)', 'Hold-out 2013-: Sharpe 0.34; UNDETERMINED (43)'),
 ('H11', "Human drives", 'Ritual and gifting seasons', 'feasts and gifting fix spending dates', "Christmas, Diwali, Lunar New Year, Valentine's", 'retail, luxury, gold', 'calendar', 'weeks', None, '(our idea)', '', 'Prices (Yahoo)', 'Hold-out 2013-: Sharpe 0.30; UNDETERMINED (43)'),
 ('H12', "Human drives", 'Flow vs fundamentals split', 'moves without business news reverse; with news they drift', 'stock-specific move, earnings day or not', 'US shares', 'event', '20-60 days', 2003, 'Chan', 'memory', 'Prices and 8-K 2.02 dates (built)', 'Drift −0.41, flow −0.57 Sharpe on 2018-25; REJECT (43)'),
 ('H13', "Human drives", 'CFO departs from own writing norm', 'stress shows in how a person writes before it is announced', 'MD&A wording minus the CFO\'s own past average', 'US shares', 'event', 'next year', None, '(our idea; Li 2008 on readability)', '', 'MD&A features and CFO names (built)', 'No useful leak: +0.004 AUC; longer-than-usual sentences a weak stable warning (44)'),
]
DRIVER = {'F01': 'Attention', 'F02': 'Narrative', 'F03': 'Narrative', 'F04': 'Narrative', 'F05': 'Updating', 'F06': 'Constraint', 'F07': 'Updating', 'F08': 'Attention', 'F09': 'Status', 'F10': 'Attention', 'F11': 'Reflexivity', 'F12': 'Novelty', 'F13': 'Constraint', 'F14': 'Attention', 'F15': 'Updating', 'F16': 'Novelty', 'F17': 'Attention', 'F18': 'Ritual', 'F19': 'Attention', 'F20': 'Safety', 'F21': 'Attention', 'F22': 'Information', 'F23': 'Attention', 'I01': 'Updating', 'I02': 'Updating', 'I03': 'Attention', 'I04': 'Constraint', 'I05': 'Attention', 'I06': 'Information', 'E01': 'Constraint', 'E02': 'Safety', 'E03': 'Constraint', 'E04': 'Reflexivity', 'E05': 'Costly signal', 'E06': 'Updating', 'E07': 'Reputation', 'C01': 'Constraint', 'C02': 'Ritual', 'C03': 'Constraint', 'C04': 'Attention', 'C05': 'Ritual', 'C06': 'Ritual', 'C07': 'Safety', 'C08': 'Constraint', 'C09': 'Constraint', 'C10': 'Constraint', 'M01': 'Updating', 'M02': 'Safety', 'M03': 'Updating', 'M04': 'Safety', 'M05': 'Survival', 'M06': 'Safety', 'M07': 'Constraint', 'M08': 'Safety', 'R01': 'Constraint', 'R02': 'Belonging', 'R03': 'Belonging', 'R04': 'Constraint', 'T01': 'Safety', 'T02': 'Safety', 'T03': 'Safety', 'T04': 'Attention', 'T05': 'Safety', 'H01': 'Narrative', 'H02': 'Safety', 'H03': 'Updating', 'H04': 'Updating', 'H05': 'Constraint', 'H06': 'Constraint', 'H07': 'Reflexivity', 'H08': 'Reputation', 'H09': 'Status', 'H10': 'Belonging', 'H11': 'Ritual', 'H12': 'Attention', 'H13': 'Updating'}
COLS = ["id", "family", "name", "human_driver", "mechanism", "signal", "instrument", "construction", "holding", "first_published", "first_source", "year_checked", "data", "our_status"]


def main():
    with open(os.path.join(HERE, "catalogue.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for r in S:
            v = [("" if x is None else x) for x in r]
            w.writerow(v[:3] + [DRIVER.get(r[0], "")] + v[3:])
    L = ["# Strategy library", "",
         f"{len(S)} strategy families, each broken into the same components so they can be understood one part at a time, then recombined and tuned. "
         "Machine-readable copy: `research/library/catalogue.csv` (rebuild with `python research/library/build_catalogue.py`).", "",
         "## Components every strategy is made of", "",
         "| Component | Question it answers | Examples |", "|---|---|---|",
         "| Mechanism | Why should this pay, and who is on the other side? | Risk premium, under-reaction, forced flow, liquidity provision, constraint |",
         "| Signal | What is measured? | Past return, accounting ratio, headline, calendar date, filed event |",
         "| Universe and instrument | What is traded? | Large US shares, small caps, ETFs, currencies, futures |",
         "| Construction | How is the position formed? | Cross-section (best minus worst), time series (long or short one asset), event window, calendar window, relative value |",
         "| Timing | When in, when out? | Next open after the signal; hold a fixed period; exit on target, stop or state change |",
         "| Sizing | How much of each? | Equal weight, volatility-scaled, capped per position |",
         "| Hedge | What risk is removed? | Market, sector, duration |",
         "| Regime | When is it switched on? | Trend up or down, volatility high or low, funding stress |",
         "| Costs and capacity | What does it cost, and how big can it get? | Spread, impact, borrow; break-even cost |",
         "| Human driver | Which human need or institutional rule creates the mispricing (see docs/MARKET_MODEL.md)? | Safety, status, belonging, updating, attention, constraint |",
         "| Crowding clock | How long has it been public? | Year first published; returns typically fall after publication |", "",
         "Study 37 (research/out/publication_split.md): across 16 strategies that worked before publication, returns after publication were 74% lower on average (gross, US data to 2026); a placebo split 10 years earlier shows no comparable fall. Publication date is therefore a real input when choosing strategies.", "",
         "Publication years are from memory unless the `year_checked` column says `checked`; they will be verified before any study relies on them.", ""]
    fams = []
    for r in S:
        if r[1] not in fams:
            fams.append(r[1])
    for f in fams:
        L += [f"## {f}", "", "| ID | Strategy | Human driver | Why it should pay | Signal | Built as | First published | Our status |", "|---|---|---|---|---|---|---|---|"]
        for r in S:
            if r[1] == f:
                yr = f"{r[8]} ({r[9]})" if r[8] else r[9]
                L.append(f"| {r[0]} | {r[2]} | {DRIVER.get(r[0], '')} | {r[3]} | {r[4]} | {r[6]}, {r[7]} | {yr} | {r[12]} |")
        L.append("")
    open(os.path.join(ROOT, "docs", "STRATEGY_LIBRARY.md"), "w").write("\n".join(L))
    print(len(S), "strategies written")


if __name__ == "__main__":
    main()
