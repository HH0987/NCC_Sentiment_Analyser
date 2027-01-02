"""Coverage loop: every catalogued strategy (academic and practitioner) against what this project has tested.

Inputs (all public, saved alongside):
  cz_signaldoc.csv        Chen & Zimmermann, Open Source Asset Pricing (331 stock signals)
  hxz_jkp_factors.csv     Hou, Xue & Zhang anomalies as documented by Jensen, Kelly & Pedersen (255)
  practitioner_lists.csv  Quantpedia free list (82), Kakushadze & Serur "151 Trading Strategies" contents (175),
                          Goyal & Welch (2008) market-timing predictors (18)
Each entry is mapped to a mechanism concept; the concept carries our test record, test quality, data access and a power check.
"""
import math
import re

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- concept map
# quality: strong = survivorship-free data and a real hold-out; weak = tested, but on survivors-only or S&P-500-only
# data, short windows or t >= 1.5 screens (power too low to reject); none = not tested.
# data: have = already in the repo or reachable from GitHub Actions; free = public but needs fetching/manual download;
# paid = needs a commercial dataset; na = not something an individual can trade or test.
C = [
 # --- equity cross-section: price based
 ("mom_price", "Price momentum (12-1, 6-1, etc.)", r"momentum|mom12|mom6|\bmom\b|price-momentum|winners|intermediate", "S1-S3, A01-A06, A15, 37 (French factor, post-publication)", "strong", "have", "UNDETERMINED after publication; cross-section variants weak"),
 ("mom_resid", "Residual / consistent / smooth momentum", r"residual momentum|resid|consistent momentum|frog|smooth", "A07, A08", "weak", "have", "survivors-only and S&P screens, nothing passed"),
 ("hi52", "52-week high", r"52.?week|52-weeks|high52|52wk", "A09, S10, E05-E07", "weak", "have", "nothing passed"),
 ("ind_mom", "Industry / sector momentum", r"industry momentum|indmom|sector momentum|sector picking|industry rotation|riding industry", "none (engine used industries but not their own momentum)", "none", "have", "French 49 industries are survivorship-free"),
 ("factor_mom", "Factor momentum / style rotation", r"factor momentum|style rotation|smart factors", "none", "none", "have", "French factors are free"),
 ("lead_lag", "Lead-lag: customer, industry, conglomerate, peer momentum", r"lead.?lag|price delay|customer|supplier|conglomerate|peer|linked|economic links|industry lead|iomom|compustat segment", "40-42 (accounts channel), 46 (contagion); return channel not tested", "weak", "free", "needs survivorship-free firm returns; links table built (5.2k)"),
 ("rev_short", "Short-term reversal (week, month)", r"reversal effect in international|short.?term reversal|reversal 1|strev|\brev\b|mean-reversion|one-week reversal|contrarian|rsi|mrreversal", "S4, S5, B01-B13, 23, 37", "strong", "have", "REJECT at realistic costs (23), after publication REJECT (37)"),
 ("rev_long", "Long-term reversal", r"long.?term reversal|lrreversal|ltrev|24-13|3-5 year", "B05, 37", "strong", "have", "REJECT after publication"),
 ("season", "Return seasonality (same month / weekday)", r"seasonality|same.?month|12 month cycle|moms|season|lagged returns, (non)?annual", "F01, F02", "weak", "have", "library wrongly says 'not tested'"),
 ("lowvol", "Low volatility / idiosyncratic volatility", r"volatility|idiosyncratic|\bivol|\bvol\b|ivff|realizedvol|ivolcapm|low-risk|low risk", "C01-C06, C11-C14, S6, S8, 37", "strong", "have", "REJECT after publication"),
 ("beta", "Low beta / betting against beta / beta variants", r"\bbeta\b|betting against|\bbab\b|downside beta|tail risk|betafp|betasq", "C03, C04, C09, C14, S7, 37", "strong", "have", "REJECT after publication"),
 ("lottery", "Lottery, skewness, co-skewness, MAX", r"max daily|maxret|lottery|skew|coskew|return asymmetry|maximum daily|highest 5 days", "C07, C08, C10, S9", "weak", "have", "library wrongly says 'not tested'"),
 ("liquidity", "Illiquidity, volume, turnover, bid-ask", r"illiquid|amihud|liquidity|dollar volume|volume|share turnover|turnover effect|std_turn|\bturnover\b(?! ratio)(?<!asset turnover)(?<!capital turnover)|bid.?ask|spread|zero trad|dolvol|std_turn", "D01-D12, S11", "weak", "have", "nothing passed"),
 ("size", "Size", r"\bsize\b|market value of equity|small cap|\bmve\b|small capitalization", "37", "strong", "have", "REJECT after publication"),
 ("price", "Price level / penny stocks", r"\bprice\b level|low price|share price|nominal price|price per share|^other \| price", "D09, 47", "weak", "have", "47 survivors were a survivorship artefact"),
 ("tech", "Technical rules on single names (MA, channels, breakouts)", r"moving average|support|resistance|channel|breakout|trend-following effect in stocks|three moving|two moving", "A13, A14, E01-E17", "weak", "have", "113-strategy battery: nothing cleared both screens"),
 # --- equity cross-section: accounting
 ("value", "Value: B/M, E/P, CF/P, S/P, EV multiples, yields", r"valuation|book.?to.?market|\bbm\b|earnings.?to.?price|\bep\b|cash.?flow.?to.?price|sales.?to.?price|enterprise|ebitda|dividend yield|payout yield|net current asset|\bvalue\b|\bcape\b|\bcfp\b|assets to market", "V01-V12, C01-C03, 37", "strong", "have", "REJECT after publication (37); S&P batteries weak"),
 ("profit", "Profitability: GP/A, ROA, ROE, operating, cash-based", r"profitab|gross profit|operating cash flow to assets|return on assets|\broa\b|return on equity|\broe\b|operating profit|cash-based|margin|\bgp\b|asset turnover|capital turnover|efficiency", "Q01-Q11, Q15, 37", "strong", "have", "UNDETERMINED after publication"),
 ("invest", "Investment: asset growth, capex, inventory, NOA", r"investment|asset growth|capex|capital expend|inventory|net operating assets|\bnoa\b|growth in|plant|ppe|hiring|employee growth", "G01-G06, G10-G13, 37", "strong", "have", "REJECT after publication"),
 ("accruals", "Accruals and earnings quality", r"accrual|earnings quality|working capital|\bwc\b|accrual quality", "Q12, C12, T21, 37", "strong", "have", "REJECT after publication"),
 ("issuance", "Net issuance, buybacks, external financing, payout", r"issu|repurchase|buyback|external financ|share count|net payout|dividend|payout|debt issuance|equity expansion|composite issuance", "G07-G09, V07-V09, E05, 19, 36, 37", "strong", "have", "REJECT after publication; payout-raise event REJECT (36)"),
 ("earn_mom", "Earnings momentum, SUE, PEAD, earnings growth", r"earnings surprise|\bsue\b|post-earnings|earnings.?momentum|earnings announcement drift|earnings growth|earnings streak|earnings consistency|revenue surprise|quarterly profit", "E01-E08; PEAD proper not tested", "weak", "free", "needs earnings dates and survivorship-free prices"),
 ("earn_event", "Earnings-announcement return, premium and reversal", r"announcement return|earnings announcement|announcement premium|earnings event|around earnings|reaction to", "E09, E10", "weak", "free", "8-K item 2.02 dates are in events_8k; needs firm prices"),
 ("composite", "Composite scores: F-score, quality, magic formula, multifactor", r"f-?score|piotroski|quality|composite|magic formula|multifactor|alpha combo|qmj", "Q13, C01-C16", "weak", "have", "S&P 500 2012-22 only"),
 ("distress", "Distress: O-score, Z-score, failure probability, credit", r"distress|o-score|z-score|bankrupt|failure prob|default|credit rating|downgrade|altman|ohlson|chs", "46 (no price test), E06 headlines", "none", "free", "the classic distress puzzle needs delisted prices; our 8-K/MD&A distress data is built"),
 ("leverage", "Leverage and balance-sheet strength", r"leverage|financing constraint|whited|kaplan|pension|debt|liabilit|interest cover|current ratio|quick ratio|cash.?rich|net cash", "Q14, T01-T40", "weak", "have", "survivors-only results biased against conservative balance sheets"),
 ("intang", "R&D, intangibles, advertising, organisation capital", r"r&d|research and development|intangible|advertis|organization capital|goodwill|brand|patent|innovation", "Q16, Q18, 27", "weak", "have", "UNDETERMINED (27)"),
 ("asset_comp", "Asset composition: cash, tangibility, capital intensity", r"asset composition|cash holdings|cash to assets|tangib|capital intensity|restricted cash", "T01, T33, Q19", "weak", "have", "nothing promoted"),
 ("sales", "Sales growth", r"sales growth|revenue growth|\bsgr\b", "E03, E04, G06, G13", "weak", "have", "nothing promoted"),
 ("cflow_risk", "Cash-flow and earnings volatility / risk", r"cash flow risk|earnings volatility|cash flow volatility|roa volatility|varcf", "none", "none", "free", "needs firm prices"),
 ("tax", "Tax (book-tax difference, tax expense)", r"\btax", "T34", "weak", "have", "one battery item"),
 ("age", "Firm age, IPO, listing", r"firm age|\bipo\b|initial public|listing|years since", "none", "none", "free", "IPO dates from EDGAR; needs firm prices"),
 ("analyst", "Analyst forecasts, revisions, dispersion, recommendations", r"analyst|forecast|revision|dispersion in|recommendation|i/b/e/s|ibes|coverage|long-term growth|\bltg\b|earnings forecast|fgr5", "none", "none", "paid", "needs IBES-type data"),
 ("shortint", "Short interest, lending fees, short-sale constraints", r"short interest|short sale|short-sale|lending|borrow|days to cover|shortint|synthetic lending", "none", "none", "free", "FINRA short interest is public for recent years; long histories are paid"),
 ("options", "Option-implied signals (IV spread, skew, volume)", r"option|implied vol|put-call|\biv\b|smirk|optionrisk|volatility spread|call-put", "none", "none", "paid", "needs OptionMetrics-type data"),
 ("inst13f", "13F institutional holdings, breadth, activism", r"13f|institutional|ownership|breadth of own|activism|alpha cloning|fund holdings", "none", "none", "free", "SEC 13F data sets are public (manual bulk download)"),
 ("insider", "Insider trading (Form 4)", r"insider", "none", "none", "free", "SEC insider transaction data sets are public (manual bulk download)"),
 ("informed", "Informed trading (PIN, order imbalance)", r"informed|\bpin\b|order imbalance|probability of informed|information-based trading", "none", "none", "paid", "needs trade-level data"),
 ("text", "Filing text: similarity, changes, tone, lexical density", r"similarity|lazy|10-k changes|annual-report changes|lexical|filing text|textual|\btext\b|readability", "44 (CFO style), 48, 49 (counts only); similarity/change signal not tested at firm level", "weak", "have", "text is in hand; firm prices are the gap"),
 ("news", "News and social sentiment", r"news|sentiment|twitter|headline|\bmedia\b", "33-35", "strong", "have", "too small to trade after costs (34, 35)"),
 ("events", "Corporate events: M&A, spin-offs, index changes", r"m&a|merger|acquisition|spin.?off|index addition|index deletion|event-driven|s&p 500 inclusion", "11, 24 (index changes); M&A and spin-offs not tested", "weak", "free", "8-K 2.01/1.01 events are in hand"),
 ("esg", "ESG", r"\besg\b|sustainab|carbon|emission", "none", "none", "paid", "ESG ratings are commercial"),
 ("funds", "Mutual-fund / hedge-fund selection", r"mutual fund|fund picking|fund returns|hedge fund", "none", "none", "paid", "needs fund return data"),
 ("ml_stock", "Machine learning on single names", r"machine learning|knn|neural|random forest|boosting|\bann\b", "12, 13, 25, 31", "strong", "have", "REJECT on new data (ML trees)"),
 ("pairs", "Pairs trading / statistical arbitrage", r"pairs|statistical arbitrage|stat.?arb|cointegrat|dollar-neutrality|cluster", "none", "none", "free", "ETF pairs are free; stock pairs need survivorship-free prices"),
 ("mm", "Market making / HFT / intraday arbitrage", r"market-making|market making|intraday arbitrage|triangular|high.?frequency|cash-and-carry", "none", "none", "na", "needs speed and exchange access"),
 ("overnight", "Overnight vs intraday returns", r"overnight|intraday|daytime|opening gap", "F10, F11, M1, S13, S14, E03, E04, B08, B09", "weak", "have", "gap fade t 2.8, all in 2007-08 and assumes trading at the opening print"),
 # --- market timing and calendar
 ("cal_tom", "Turn of the month / quarter", r"turn of the month|turn-of-the-month|turn of the quarter|first day of the month|month-end|second half of the month", "F03, F07, F09, F12, M2, 10, 37", "strong", "have", "UNDETERMINED after publication; month-end flow re-graded UNDETERMINED"),
 ("cal_hol", "Holiday, weekday, January, Halloween", r"holiday|monday|weekend|january|halloween|sell in may|november|ramadan|payday|soccer|january barometer", "F04-F06, F13, 37", "strong", "have", "REJECT or UNDETERMINED after publication; payday, Ramadan, January barometer untested"),
 ("cal_opex", "Option-expiration week", r"expiration|expiry", "F08", "weak", "have", "nothing passed"),
 ("fomc", "FOMC / central-bank meeting drift", r"fomc|federal open market|central bank meeting|pre-fomc", "none", "none", "have", "Fed calendar and daily index data are in hand"),
 ("macro_ann", "Trading on economic announcements", r"economic announcement|macro announcement|cpi release|payroll", "none (rates/inflation cause calendar offered, not built)", "none", "free", "release dates public; daily yields from Treasury"),
 ("timing_val", "Valuation timing: CAPE, D/P, E/P, Fed model, B/M", r"dividend-price|dividend yield \(dy\)|earnings-price|dividend payout ratio|book-to-market \(bm\)|fed model|\bcape\b|cyclically adjusted", "H01 (43)", "weak", "have", "re-graded: raw allocation Sharpe, no edge over holding"),
 ("timing_rates", "Rates and spreads timing: T-bill, term, default spreads, inflation", r"treasury bill rate|long-term yield|long-term return|term spread|default yield|default return|inflation \(infl\)|tbl|tms", "05 (risk-on), 22 (scarcity), theory loop G4-G5", "weak", "have", "scarcity REJECT on 2018-26; Goyal-Welch list not run as such"),
 ("timing_other", "Other predictors: variance, issuance, cay, investment ratio", r"stock variance|cross-sectional beta premium|net equity expansion|percent equity issuing|investment-capital|consumption-wealth", "G04 partly", "none", "free", "Goyal-Welch-Zafirov 2024: most fail out of sample"),
 ("oil_eq", "Oil predicts equities", r"crude oil predicts|oil predicts", "theory loop G5 (oil → 10y, not equities)", "none", "have", "EIA oil and French returns in hand"),
 ("trend", "Time-series momentum / trend (cross-asset)", r"time series momentum|trend-following|trend following|asset class trend|multi-asset trend|dual-momentum|paired switching|momentum asset allocation|moving averages with hp", "14, G01-G03, M3", "strong", "have", "re-graded UNDETERMINED: no better than holding"),
 ("volmanaged", "Volatility targeting / managed", r"volatility targeting|volatility-managed|vol.?target|constant risk", "G04, M4, S3", "weak", "have", "t 1.65 in one screen"),
 ("regime", "Regime switching, risk-on/off", r"regime|risk-on|risk on|markov", "05, 22, H03", "weak", "have", "re-graded: no edge"),
 ("alloc", "Allocation / diversification constructions (not an edge)", r"diversification|1/n|immuniz|ladder|bullet|barbell|hedging risk|cross-hedging|interest rate risk hedging|liquidity management|inflation hedg|risk parity|leveraged etf|r-squared|alpha rotation", "M07 (sizing)", "none", "na", "portfolio construction, not a return edge"),
 # --- other asset classes
 ("fx_carry", "FX carry (incl. dollar carry)", r"carry trade|high-minus-low carry|dollar carry|fx carry|momentum and carry", "none (FX loop was spot only)", "none", "free", "needs interest differentials or forward points"),
 ("fx_value", "FX value (PPP)", r"currency value|ppp", "none", "none", "free", "PPP data public (OECD)"),
 ("fx_mom", "FX momentum and flow anomalies", r"currency momentum|fx anomaly|forex", "FX loop H1-H7", "strong", "have", "all BIN (Fed H.10 1990-2018)"),
 ("bond_carry", "Bond carry, roll-down, curve value", r"carry factor|rolling down|roll-down|yield curve spread|steepener|flattener|value factor bonds|low-risk factor bonds|global fixed-income", "none", "none", "have", "daily Treasury yields are public"),
 ("bond_rv", "Curve relative value (butterflies)", r"^fixed income .*butterfly", "none (butterflies on bonds)", "none", "have", "daily Treasury yields are public"),
 ("auction", "Treasury auction cycle, supply", r"auction", "20, 21, 22, 37", "strong", "have", "REJECT after 2018"),
 ("credit_rv", "Credit and swap relative value (CDS basis, swap spread, TIPS)", r"cds basis|swap-spread|swap spread|tips-treasury|convertible|option-adjusted|tranche|cdo|mortgage|mbs|structured", "none", "none", "paid", "needs dealer or CDS data"),
 ("cmdty_carry", "Commodity carry / term structure / roll", r"term structure effect in commodities|roll yield|calendar spread|term spread|backwardation", "theory loop (spot only; futures unavailable)", "none", "paid", "futures curves mostly paid; CFTC positions free"),
 ("cmdty_hp", "Commodity hedging pressure (COT)", r"hedging pressure|commitments of traders|\bcot\b", "none", "none", "free", "CFTC reports are public"),
 ("cmdty_other", "Commodity momentum, value, skewness, spreads", r"momentum effect in commodities|value commodities|skewness premium|skewness effect in commodities|wti|brent|spark spread|pricing models commodities", "theory loop G1-G8 (WTI-Brent G7 volatility pass, direction bin)", "weak", "have", "spot data only"),
 ("futures_other", "Futures trend / contrarian / reversal", r"futures|contrarian trading", "14 (trend)", "weak", "have", "ETF proxies"),
 ("vol_prem", "Volatility risk premium, VIX futures, variance", r"volatility risk premium|vix|variance swap|volatility carry|vxx|risk reversal|volatility skew|dispersion trading", "none", "none", "free", "VIX and VIX-futures settlements are public from CBOE; option-level data paid"),
 ("opt_struct", "Option payoff structures (spreads, straddles, condors)", r"^options ", "none", "none", "na", "payoff shapes, not edges; covered calls and put-writes are the volatility premium"),
 ("crypto", "Crypto strategies", r"crypto|bitcoin", "none", "none", "free", "exchange price data are public"),
 ("real_estate", "Real estate / REIT strategies", r"real estate|reit|property|fix-and-flip", "none", "none", "free", "REIT ETFs only; direct property not tradeable here"),
 ("distressed_debt", "Distressed debt, reorganisation, loan-to-own", r"distressed debt|distressed investing|reorganization|outstanding debt|loan-to-own", "none", "none", "na", "needs debt-market access"),
 ("tax_arb", "Tax arbitrage", r"tax arbitrage|municipal", "none", "none", "na", "not applicable to a UK individual"),
 ("illegal", "Illegal or not investing", r"money laundering|loan sharking|pawnbrok|repo", "none", "none", "na", "excluded"),
 ("weather", "Weather", r"weather", "none", "none", "na", "needs weather derivatives"),
 ("traits", "Other firm traits: governance, sin stocks, concentration, earnings-quality variants", r"governance|smoothness|persistence|backlog|sin stock|herf|concentration|conservatism|predictability|timeliness|market correlation|mispricing", "none", "none", "free", "mostly accounting-based; governance indices paid"),
 ("macro_mom", "Macro momentum (economic trend)", r"macro momentum|fundamental macro", "none", "none", "free", "release data public"),
]
CON = pd.DataFrame(C, columns=["cid", "concept", "rx", "ours", "quality", "data", "note"])


def load():
    cz = pd.read_csv("cz_signaldoc.csv")
    cz = pd.DataFrame({"source": "Chen-Zimmermann", "name": cz.Acronym, "asset": "equities",
                       "text": (cz["Cat.Economic"].fillna("") + " | " + cz.LongDescription.fillna("") + " | " + cz.Acronym).str.lower(),
                       "kind": cz["Cat.Signal"], "data_cat": cz["Cat.Data"], "t_paper": pd.to_numeric(cz["T-Stat"], errors="coerce"),
                       "years_paper": cz.SampleEndYear - cz.SampleStartYear + 1, "year_pub": cz.Year})
    hx = pd.read_csv("hxz_jkp_factors.csv")
    hx = pd.DataFrame({"source": "Hou-Xue-Zhang", "name": hx["name"].fillna(hx.abr_hxz), "asset": "equities",
                       "text": (hx["name"].fillna("") + " | " + hx.name_new.fillna("")).str.lower(), "group": hx.group.str.lower(),
                       "kind": "Predictor", "data_cat": hx.group, "t_paper": pd.to_numeric(hx["t-stat"], errors="coerce"),
                       "years_paper": np.nan, "year_pub": np.nan})
    pr = pd.read_csv("practitioner_lists.csv")
    pr = pr.assign(text=pr.text.str.lower(), kind="Strategy", data_cat=pr.asset, t_paper=np.nan, years_paper=np.nan, year_pub=np.nan)
    return pd.concat([cz, hx, pr], ignore_index=True)


# Chen-Zimmermann economic category -> concept (used first for CZ rows; text regex otherwise)
CZ_CAT = {"valuation": "value", "profitability": "profit", "profitability alt": "profit", "investment": "invest", "investment alt": "invest",
          "investment growth": "invest", "accruals": "accruals", "external financing": "issuance", "payout indicator": "issuance",
          "momentum": "mom_price", "long term reversal": "rev_long", "short-term reversal": "rev_short", "lead lag": "lead_lag",
          "earnings forecast": "analyst", "recommendation": "analyst", "liquidity": "liquidity", "volume": "liquidity", "turnover": "liquidity",
          "volatility": "lowvol", "risk": "beta", "market risk": "beta", "default risk": "distress", "leverage": "leverage", "R&D": "intang",
          "sales growth": "sales", "earnings growth": "earn_mom", "earnings event": "earn_event", "composite accounting": "composite",
          "asset composition": "asset_comp", "short sale constraints": "shortint", "optionrisk": "options", "ownership": "inst13f",
          "informed trading": "informed", "size": "size", "cash flow risk": "cflow_risk", "info proxy": "liquidity"}


def assign(row, rx):
    if row.source == "Chen-Zimmermann":
        cat = row.text.split(" | ")[0].strip()
        if cat == "risk" and re.search(r"skew|coskew|max", row.text):
            return "lottery"
        if cat == "momentum":
            if re.search(r"52|high52", row.text):
                return "hi52"
            if re.search(r"residual|consist|smooth|intermediate|frog", row.text):
                return "mom_resid"
            if re.search(r"industry", row.text):
                return "ind_mom"
        if cat in CZ_CAT:
            # some CZ 'other'/'valuation' rows are better placed by text (e.g. options-based value) -> text first for data-specific
            if row.data_cat == "Options":
                return "options"
            if row.data_cat == "Analyst":
                return "analyst"
            if row.data_cat == "13F":
                return "inst13f"
            return CZ_CAT[cat]
    if row.source == "Chen-Zimmermann":
        if row.data_cat == "Options":
            return "options"
        if row.data_cat == "Analyst":
            return "analyst"
        if row.data_cat == "13F":
            return "inst13f"
    for cid, r in rx:
        if r.search(row.text):
            return cid
    g = getattr(row, "group", None)
    if isinstance(g, str):
        return {"profitability": "profit", "value": "value", "investment": "invest", "momentum": "mom_price",
                "trading frictions": "liquidity", "intangibles": "intang", "new": "traits"}.get(g)
    return None


def main(log):
    E = load()
    # pass order matters: specific concepts first
    order = ["illegal", "tax_arb", "weather", "distressed_debt", "bond_rv", "fx_carry", "opt_struct", "vol_prem", "fomc", "macro_ann", "macro_mom", "oil_eq",
             "auction", "fx_value", "fx_mom", "bond_carry", "credit_rv", "cmdty_hp", "cmdty_carry", "cmdty_other",
             "crypto", "real_estate", "timing_val", "timing_rates", "timing_other", "trend", "volmanaged", "regime", "alloc", "mm", "pairs",
             "futures_other", "cal_opex", "cal_tom", "cal_hol", "overnight", "esg", "funds", "insider", "inst13f", "shortint", "options",
             "analyst", "informed", "text", "news", "events", "traits", "earn_event", "earn_mom", "ind_mom", "factor_mom", "mom_resid", "hi52",
             "lead_lag", "season", "rev_long", "rev_short", "lottery", "beta", "cflow_risk", "lowvol", "liquidity", "size", "price", "tech",
             "composite", "distress", "accruals", "issuance", "intang", "asset_comp", "sales", "tax", "age", "leverage",
             "invest", "profit", "value", "mom_price", "ml_stock"]
    assert set(order) == set(CON.cid), set(CON.cid) ^ set(order)
    rx = [(c, re.compile(CON.set_index("cid").rx[c])) for c in order]
    E["cid"] = [assign(r, rx) for r in E.itertuples()]
    log.append(f"entries {len(E)}, unmatched {E.cid.isna().sum()}")
    return E, CON


if __name__ == "__main__":
    log = []
    E, CON = main(log)
    print(log)
    print(E[E.cid.isna()][["source", "name", "text"]].head(80).to_string())
