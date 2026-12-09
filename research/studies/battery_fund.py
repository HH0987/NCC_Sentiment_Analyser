"""Fundamental strategies from SEC filings. Rules: research/prereg/PREREG06.md.

Run:  python research/studies/battery_fund.py --facts-zip companyfacts.zip --tickers-json company_tickers.json
(both files downloaded by hand from sec.gov; no SEC requests are made by the script)

Point-in-time: a number is used only from the day after the filing that first reported it.
Universe: actual S&P 500 members on each date (spx_membership.csv.gz) that also pass the liquidity filter.
"""
import os
import sys
import time

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from battery import Data, report, C_INDEX  # noqa: E402

OUT = os.path.join(HERE, "out")
PERIODS = {"screen1": ("2012-01-01", "2016-12-31"), "screen2": ("2017-01-01", "2022-12-31"), "confirm": ("2023-01-01", "2026-12-31")}
MINY = {"screen1": 0, "screen2": 0, "confirm": 3}
PRICE_START = "2010-01-01"

# key: (kind, unit, tags in priority order).  I = balance-sheet point, A = full-year flow, Q = single-quarter flow
CONCEPTS = {
    "at": ("I", "USD", ["Assets"]), "lt": ("I", "USD", ["Liabilities"]),
    "eq": ("I", "USD", ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"]),
    "ca": ("I", "USD", ["AssetsCurrent"]), "cl": ("I", "USD", ["LiabilitiesCurrent"]),
    "cash": ("I", "USD", ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"]),
    "sti": ("I", "USD", ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesCurrent"]),
    "cashsti": ("I", "USD", ["CashCashEquivalentsAndShortTermInvestments"]),
    "rec": ("I", "USD", ["AccountsReceivableNetCurrent", "ReceivablesNetCurrent"]),
    "inv": ("I", "USD", ["InventoryNet"]),
    "ap": ("I", "USD", ["AccountsPayableCurrent", "AccountsPayableTradeCurrent"]),
    "ltd": ("I", "USD", ["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "LongTermDebt"]),
    "std": ("I", "USD", ["LongTermDebtCurrent", "DebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent", "ShortTermBorrowings"]),
    "cp": ("I", "USD", ["CommercialPaper"]), "gw": ("I", "USD", ["Goodwill"]),
    "intan": ("I", "USD", ["IntangibleAssetsNetExcludingGoodwill"]), "ppe": ("I", "USD", ["PropertyPlantAndEquipmentNet"]),
    "defrev": ("I", "USD", ["ContractWithCustomerLiabilityCurrent", "DeferredRevenueCurrent"]),
    "revolver": ("I", "USD", ["LineOfCreditFacilityRemainingBorrowingCapacity"]),
    "allow": ("I", "USD", ["AllowanceForDoubtfulAccountsReceivableCurrent"]),
    "rcash": ("I", "USD", ["RestrictedCashAndCashEquivalentsAtCarryingValue", "RestrictedCashCurrent", "RestrictedCash"]),
    "shc": ("I", "shares", ["CommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding"]),
    "rev": ("A", "USD", ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"]),
    "cogs": ("A", "USD", ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"]),
    "gp": ("A", "USD", ["GrossProfit"]), "opi": ("A", "USD", ["OperatingIncomeLoss"]), "ni": ("A", "USD", ["NetIncomeLoss"]),
    "ocf": ("A", "USD", ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]),
    "capex": ("A", "USD", ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"]),
    "intexp": ("A", "USD", ["InterestExpense", "InterestExpenseDebt", "InterestAndDebtExpense"]),
    "tax": ("A", "USD", ["IncomeTaxExpenseBenefit"]),
    "pretax": ("A", "USD", ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                             "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"]),
    "pretax_f": ("A", "USD", ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesForeign"]),
    "div": ("A", "USD", ["PaymentsOfDividends", "PaymentsOfDividendsCommonStock"]),
    "buyb": ("A", "USD", ["PaymentsForRepurchaseOfCommonStock"]), "isseq": ("A", "USD", ["ProceedsFromIssuanceOfCommonStock"]),
    "issd": ("A", "USD", ["ProceedsFromIssuanceOfLongTermDebt", "ProceedsFromIssuanceOfDebt"]),
    "repd": ("A", "USD", ["RepaymentsOfLongTermDebt", "RepaymentsOfDebt"]),
    "rd": ("A", "USD", ["ResearchAndDevelopmentExpense"]), "sga": ("A", "USD", ["SellingGeneralAndAdministrativeExpense"]),
    "da": ("A", "USD", ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "DepreciationAmortizationAndAccretionNet"]),
    "fxgl": ("A", "USD", ["ForeignCurrencyTransactionGainLossBeforeTax"]),
    "intpaid": ("A", "USD", ["InterestPaidNet", "InterestPaid"]), "taxpaid": ("A", "USD", ["IncomeTaxesPaidNet", "IncomeTaxesPaid"]),
    "shd": ("A", "shares", ["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]),
    "rev_q": ("Q", "USD", ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"]),
    "ni_q": ("Q", "USD", ["NetIncomeLoss"]), "opi_q": ("Q", "USD", ["OperatingIncomeLoss"]), "gp_q": ("Q", "USD", ["GrossProfit"]),
    "shd_q": ("Q", "shares", ["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]),
}
WANTED = {t for _, _, tags in CONCEPTS.values() for t in tags}
STALE = {"I": 280, "A": 550, "Q": 200}


# ------------------------------------------------------------------ SEC
def parse_company(js):
    rows = []
    for tax in ("us-gaap", "dei"):
        for tag, body in js.get("facts", {}).get(tax, {}).items():
            if tag not in WANTED:
                continue
            for unit, facts in body.get("units", {}).items():
                if unit not in ("USD", "shares"):
                    continue
                for f in facts:
                    if f.get("form") in ("10-K", "10-Q") and f.get("val") is not None and f.get("filed"):
                        rows.append((tag, unit, f.get("start"), f["end"], float(f["val"]), f["filed"]))
    if not rows:
        return None
    df = pd.DataFrame(rows, columns=["tag", "unit", "start", "end", "val", "filed"])
    for c in ("start", "end", "filed"):
        df[c] = pd.to_datetime(df[c], errors="coerce")
    df["dur"] = (df["end"] - df["start"]).dt.days
    return df


def asof_panel(df, month_ends):
    """For one company: {key: DataFrame(val, lag, end, filed) indexed by month end}."""
    out = {}
    left = pd.DataFrame({"date": month_ends})
    for key, (kind, unit, tags) in CONCEPTS.items():
        x = df[df["tag"].isin(tags) & (df["unit"] == unit)]
        if kind == "I":
            x = x[x["start"].isna()]
        elif kind == "A":
            x = x[(x["dur"] >= 350) & (x["dur"] <= 380)]
        else:
            x = x[(x["dur"] >= 80) & (x["dur"] <= 100)]
        if x.empty:
            continue
        x = x.assign(pri=x["tag"].map({t: i for i, t in enumerate(tags)}))
        x = x.sort_values(["end", "pri", "filed"]).drop_duplicates("end", keep="first")[["end", "val", "filed"]]
        prev = x[["end", "val"]].rename(columns={"end": "pend", "val": "lag"}).sort_values("pend")
        x = x.assign(target=x["end"] - pd.Timedelta(days=365)).sort_values("target")
        x = pd.merge_asof(x, prev, left_on="target", right_on="pend", direction="nearest", tolerance=pd.Timedelta(days=20))
        x["avail"] = x["filed"] + pd.Timedelta(days=1)
        x = x.sort_values(["avail", "end"])
        x = x[x["end"] >= x["end"].cummax()]
        m = pd.merge_asof(left, x[["avail", "val", "lag", "end", "filed"]], left_on="date", right_on="avail")
        stale = (m["date"] - m["end"]).dt.days > STALE[kind]
        m.loc[stale, ["val", "lag"]] = np.nan
        out[key] = m.set_index("date")[["val", "lag", "end", "filed"]]
    return out


def fetch_sec(tickers, contact, month_ends):
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": f"NCC research project {contact}", "Accept-Encoding": "gzip, deflate"})

    def get(url):
        for attempt in range(4):
            try:
                r = s.get(url, timeout=60)
                if r.status_code == 404:
                    return None
                if r.status_code == 403:
                    raise SystemExit(f"SEC refused the request (403) for {url}. Stopping; no workaround is attempted.")
                r.raise_for_status()
                return r.json()
            except SystemExit:
                raise
            except Exception as e:  # noqa: BLE001
                print("retry", url[-30:], e)
                time.sleep(3 * (attempt + 1))
        return None
    m = get("https://www.sec.gov/files/company_tickers.json")
    if not m:
        raise SystemExit("Could not load the SEC ticker list")
    cik = {v["ticker"].upper().replace("-", "."): int(v["cik_str"]) for v in m.values()}
    cik.update({v["ticker"].upper(): int(v["cik_str"]) for v in m.values()})
    panels, nomap, nodata = {}, [], []
    for i, t in enumerate(tickers):
        c = cik.get(t.upper()) or cik.get(t.upper().replace(".", "-"))
        if not c:
            nomap.append(t)
            continue
        js = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json")
        time.sleep(0.13)
        df = parse_company(js) if js else None
        if df is None:
            nodata.append(t)
            continue
        panels[t] = asof_panel(df, month_ends)
        if i % 100 == 0:
            print(f"SEC {i}/{len(tickers)}", flush=True)
    print(f"SEC: {len(panels)} companies with data, {len(nomap)} tickers not in the SEC list, {len(nodata)} without usable facts")
    return panels


def load_sec_local(tickers, zip_path, tickers_json, month_ends):
    """Read company facts from the SEC's own bulk file (companyfacts.zip), downloaded by hand in a browser. No requests are made."""
    import json
    import zipfile
    m = json.load(open(tickers_json, encoding="utf-8"))
    cik = {v["ticker"].upper().replace("-", "."): int(v["cik_str"]) for v in m.values()}
    cik.update({v["ticker"].upper(): int(v["cik_str"]) for v in m.values()})
    panels, nomap, nodata = {}, [], []
    with zipfile.ZipFile(zip_path) as z:
        names = set(z.namelist())
        for i, t in enumerate(tickers):
            c = cik.get(t.upper()) or cik.get(t.upper().replace(".", "-"))
            name = f"CIK{c:010d}.json" if c else None
            if not c:
                nomap.append(t)
                continue
            if name not in names:
                nodata.append(t)
                continue
            df = parse_company(json.loads(z.read(name)))
            if df is None:
                nodata.append(t)
                continue
            panels[t] = asof_panel(df, month_ends)
            if i % 100 == 0:
                print(f"SEC bulk file {i}/{len(tickers)}", flush=True)
    print(f"SEC: {len(panels)} companies with data, {len(nomap)} tickers not in the SEC list, {len(nodata)} without usable facts")
    return panels


class Tee:
    def __init__(self, path):
        self.f, self.o = open(path, "w", encoding="utf-8"), sys.stdout

    def write(self, x):
        self.f.write(x)
        self.o.write(x)

    def flush(self):
        self.f.flush()
        self.o.flush()


def stack(panels, month_ends, cols):
    P = {}
    for key in CONCEPTS:
        for f, name in (("val", key), ("lag", key + "_l")):
            P[name] = pd.DataFrame({t: p[key][f] for t, p in panels.items() if key in p}, index=month_ends).reindex(columns=cols)
    for key in ("ni", "ni_q"):
        for f in ("end", "filed"):
            x = pd.DataFrame({t: p[key][f] for t, p in panels.items() if key in p}, index=month_ends).reindex(columns=cols)
            P[f"{key}_{f}"] = x.apply(lambda c: pd.to_datetime(c, errors="coerce"))     # columns with no data become empty dates
    return P


# ------------------------------------------------------------------ prices
def fetch_yahoo(tickers):
    import yfinance as yf
    got, todo = {}, list(tickers)
    ys = {t: t.replace(".", "-") for t in tickers}
    for rnd in range(3):
        failed = []
        for i in range(0, len(todo), 60):
            chunk = todo[i:i + 60]
            try:
                d = yf.download([ys[t] for t in chunk], start=PRICE_START, auto_adjust=False, actions=True, progress=False,
                                group_by="ticker", threads=True)
            except Exception as e:  # noqa: BLE001
                print("chunk failed:", e)
                failed += chunk
                time.sleep(20)
                continue
            for t in chunk:
                try:
                    x = d[ys[t]].dropna(subset=["Close"])
                    (got.__setitem__(t, x) if len(x) >= 60 else failed.append(t))
                except Exception:  # noqa: BLE001
                    failed.append(t)
            time.sleep(2)
        todo = failed
        if not todo:
            break
        time.sleep(20)
    print(f"prices: {len(got)} tickers downloaded, {len(todo)} unavailable")
    f = lambda col: pd.DataFrame({t: x[col] for t, x in got.items() if col in x})
    Cl, Adj, Op, Vol, Sp = f("Close"), f("Adj Close"), f("Open"), f("Volume"), f("Stock Splits")
    if Adj.empty or Sp.empty:
        raise SystemExit(f"Yahoo columns not as expected: {list(next(iter(got.values())).columns)}")
    for x in (Cl, Adj, Op, Vol, Sp):
        x.index = pd.to_datetime(x.index).tz_localize(None)
    k = Adj / Cl
    fac = Sp.reindex_like(Cl).fillna(0).replace(0, 1.0)
    future = fac.iloc[::-1].cumprod().iloc[::-1].shift(-1).fillna(1.0)       # splits still to come after each date
    return Op * k, Adj, Vol.astype("float64"), Cl * future, sorted(todo)       # adj open, adj close, volume, price as traded then


def membership(index, cols):
    m = pd.read_csv(os.path.join(HERE, "data", "spx_membership.csv.gz"), parse_dates=["date"])
    rows = {r.date: set(r.tickers.split(",")) for r in m.itertuples()}
    M = pd.DataFrame(False, index=sorted(rows), columns=cols)
    for dt, s in rows.items():
        M.loc[dt, [c for c in cols if c in s]] = True
    return M.reindex(index, method="ffill").fillna(False).astype(bool)


def fetch_macro(index):
    import requests
    import yfinance as yf
    out = {}
    for name, sym in (("vix", "^VIX"), ("dxy", "DX-Y.NYB"), ("tnx", "^TNX")):
        try:
            v = yf.download(sym, start=PRICE_START, auto_adjust=False, progress=False)["Close"]
            v = v.iloc[:, 0] if isinstance(v, pd.DataFrame) else v
            v.index = pd.to_datetime(v.index).tz_localize(None)
            out[name] = v.reindex(index).ffill(limit=5)
        except Exception as e:  # noqa: BLE001
            print("macro failed", name, e)
            out[name] = pd.Series(np.nan, index=index)
    try:
        r = requests.get("https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate=2009-01-01&endDate="
                         + pd.Timestamp.today().strftime("%Y-%m-%d"), timeout=60, headers={"Accept": "application/json"})
        e = pd.DataFrame(r.json()["refRates"])
        s = pd.to_numeric(e.set_index(pd.to_datetime(e["effectiveDate"]))["percentRate"], errors="coerce").sort_index()
        out["effr"] = s.reindex(index).ffill(limit=5)
    except Exception as e:  # noqa: BLE001
        print("EFFR failed", e)
        out["effr"] = pd.Series(np.nan, index=index)
    return out


# ------------------------------------------------------------------ strategies
def build(d, P, px_m, macro, sectors=None):
    C, ret, mkt = d.C, d.ret, d.mkt
    idx = C.index
    me = d.month_end
    mends = idx[me]
    uni_m = d.uni[me]
    S = {}

    grp = None
    if sectors is not None:
        grp = sectors.reindex(C.columns).fillna("Other")

    def within(x):                          # rank inside each sector; sectors with under 5 names that month are skipped
        r = x.T.groupby(grp).rank(pct=True).T
        n = x.notna().T.groupby(grp).transform("sum").T
        return r.where(n >= 5)

    def Mm(sig, q=0.2):
        x = sig.reindex(index=mends, columns=C.columns).where(uni_m)
        w_m = d.ls(within(x) if grp is not None else x, q)
        return d.run_w(w_m.reindex(idx, method="ffill", limit=25).fillna(0.0))

    def cond(res, c):                       # c: daily 0/1 or +-1 known at the close; applied with the same 2-day lag
        g, n, t = res
        k = c.reindex(idx).shift(2).fillna(0)
        return g * k, n * k, t * k.abs()

    def rk(x):
        x = x.reindex(index=mends, columns=C.columns).where(uni_m)
        return within(x) if grp is not None else x.rank(axis=1, pct=True)

    def pos(x):
        return x.where(x > 0)

    g = lambda k: P[k]
    at, at_l, lt, lt_l, eq, eq_l = g("at"), g("at_l"), g("lt"), g("lt_l"), g("eq"), g("eq_l")
    ca, ca_l, cl, cl_l = g("ca"), g("ca_l"), g("cl"), g("cl_l")
    cash = g("cashsti").combine_first(g("cash") + g("sti").fillna(0))
    cash_l = g("cashsti_l").combine_first(g("cash_l") + g("sti_l").fillna(0))
    rec, rec_l, inv, inv_l, ap, ap_l = g("rec"), g("rec_l"), g("inv"), g("inv_l"), g("ap"), g("ap_l")
    rev, rev_l, cogs, cogs_l = g("rev"), g("rev_l"), g("cogs"), g("cogs_l")
    gp = g("gp").combine_first(rev - cogs)
    gp_l = g("gp_l").combine_first(rev_l - cogs_l)
    opi, opi_l, ni, ni_l, ocf, ocf_l = g("opi"), g("opi_l"), g("ni"), g("ni_l"), g("ocf"), g("ocf_l")
    capex, capex_l = g("capex").abs(), g("capex_l").abs()
    ltd, std = g("ltd"), g("std")
    debt = (ltd.fillna(0) + std.fillna(0)).where(ltd.notna() | std.notna())
    debt_l = (g("ltd_l").fillna(0) + g("std_l").fillna(0)).where(g("ltd_l").notna() | g("std_l").notna())
    da = g("da").fillna(0)
    ebitda = opi + da
    fcf = ocf - capex.fillna(0)
    intexp, div, buyb, isseq = g("intexp").abs(), g("div").abs().fillna(0), g("buyb").abs().fillna(0), g("isseq").abs().fillna(0)
    sh = g("shd_q").combine_first(g("shd")).combine_first(g("shc"))
    sh_l = g("shd_q_l").combine_first(g("shd_l")).combine_first(g("shc_l"))
    mcap = pos(px_m.reindex(index=mends, columns=C.columns) * sh)
    netdebt = debt.fillna(0) - cash.fillna(0)
    ev = pos(mcap + netdebt)
    A = pos(at)
    dso, dso_l = rec / pos(rev) * 365, rec_l / pos(rev_l) * 365
    dio, dio_l = inv / pos(cogs) * 365, inv_l / pos(cogs_l) * 365
    dpo, dpo_l = ap / pos(cogs) * 365, ap_l / pos(cogs_l) * 365
    ccc, ccc_l = dso + dio.fillna(0) - dpo.fillna(0), dso_l + dio_l.fillna(0) - dpo_l.fillna(0)
    nwc = (ca - cash.fillna(0)) - (cl - std.fillna(0))
    nwc_l = (ca_l - cash_l.fillna(0)) - (cl_l - g("std_l").fillna(0))
    gm, gm_l = gp / pos(rev), gp_l / pos(rev_l)
    om, om_l = opi / pos(rev), opi_l / pos(rev_l)
    turn, turn_l = rev / A, rev_l / pos(at_l)
    roa, roa_l = ni / A, ni_l / pos(at_l)
    accr = (ni - ocf) / A
    mom = (C.shift(21) / C.shift(252) - 1)[me]
    vol = ret.rolling(252, min_periods=120).std()[me]

    # ---- T: treasury, liquidity, working capital, funding
    S["T01 cash-rich (cash / assets)"] = Mm(cash / A)
    S["T02 building cash"] = Mm((cash - cash_l) / A)
    S["T03 net cash vs market value"] = Mm(-netdebt / mcap)
    S["T04 low net debt / EBITDA"] = Mm(-(netdebt / pos(ebitda)))
    S["T05 paying down net debt"] = Mm(-((debt.fillna(0) - cash.fillna(0)) - (debt_l.fillna(0) - cash_l.fillna(0))) / A)
    S["T06 high interest cover"] = Mm(opi / pos(intexp))
    S["T07 little debt due within a year"] = Mm(-(std / pos(debt)))
    S["T08 cash covers debt due within a year"] = Mm(cash / pos(std))
    S["T09 high current ratio"] = Mm(ca / pos(cl))
    S["T10 high quick ratio"] = Mm((cash.fillna(0) + rec.fillna(0)) / pos(cl))
    S["T11 short cash conversion cycle"] = Mm(-ccc)
    S["T12 cash conversion cycle shortening"] = Mm(-(ccc - ccc_l))
    S["T13 collecting faster (DSO falling)"] = Mm(-(dso - dso_l))
    S["T14 inventory days falling"] = Mm(-(dio - dio_l))
    S["T15 paying suppliers slower (DPO rising)"] = Mm(dpo - dpo_l)
    S["T16 long supplier payment terms (high DPO)"] = Mm(dpo)
    S["T17 profit backed by cash (OCF / (NI + D&A))"] = Mm(ocf / pos(ni + da))
    S["T18 free cash flow / assets"] = Mm(fcf / A)
    S["T19 free cash flow yield"] = Mm(fcf / mcap)
    S["T20 payouts covered by free cash flow"] = Mm((fcf - div - buyb) / A)
    S["T21 working capital shrinking"] = Mm(-(nwc - nwc_l) / A)
    S["T22 receivables not outgrowing sales"] = Mm(-((rec / pos(rec_l)) - (rev / pos(rev_l))))
    S["T23 inventory not outgrowing sales"] = Mm(-((inv / pos(inv_l)) - (rev / pos(rev_l))))
    S["T24 payables growing faster than costs"] = Mm((ap / pos(ap_l)) - (cogs / pos(cogs_l)))
    S["T25 customers paying upfront (deferred revenue up)"] = Mm((g("defrev") - g("defrev_l")) / A)
    S["T26 bad-debt allowance not rising"] = Mm(-((g("allow") / pos(rec)) - (g("allow_l") / pos(rec_l))))
    S["T27 unused credit line / assets"] = Mm(g("revolver") / A)
    S["T28 low reliance on commercial paper"] = Mm(-(g("cp").fillna(0) / pos(debt)))
    S["T29 cost of debt not rising"] = Mm(-((intexp / pos(debt)) - (g("intexp_l").abs() / pos(debt_l))))
    S["T30 small FX gains and losses (well hedged)"] = Mm(-(g("fxgl").abs() / pos(rev)))
    S["T31 FX losers rebound"] = Mm(-(g("fxgl") / pos(rev)))
    fshare = (g("pretax_f") / pos(g("pretax"))).clip(-1, 2)
    S["T32 high share of profit earned abroad"] = Mm(fshare)
    S["T33 little restricted cash"] = Mm(-(g("rcash").fillna(0) / pos(cash)))
    S["T34 pays real cash tax"] = Mm((g("taxpaid") / pos(g("pretax"))).clip(-1, 1))
    liq = rk(cash / A) + rk(cash / pos(std)).fillna(0.5) + rk(fcf / A) + rk(-(ccc - ccc_l)).fillna(0.5)
    S["T35 treasury strength score"] = Mm(liq)
    stress = rk(std / pos(debt)).fillna(0.5) + rk(-fcf / A) + rk(dso - dso_l).fillna(0.5) + rk(netdebt / pos(ebitda)).fillna(0.5)
    S["T36 avoid funding-stress score"] = Mm(-stress)
    S["T37 interest paid in cash below expense"] = Mm(-(g("intpaid").abs() / pos(intexp)))
    S["T38 net working capital light"] = Mm(-nwc / pos(rev))
    S["T39 cash covers a year of costs"] = Mm(cash / pos(cogs.fillna(0) + g("sga").fillna(0)))
    S["T40 debt falling vs assets"] = Mm(-(debt / A - debt_l / pos(at_l)))

    # ---- TM: treasury ideas switched by rates, the dollar and stress
    effr, dxy, vix, tnx = macro["effr"], macro["dxy"], macro["vix"], macro["tnx"]
    rates_up = (effr > effr.shift(252)).astype(float)
    S["TM1 cash-rich, only while rates are rising"] = cond(S["T01 cash-rich (cash / assets)"], rates_up)
    S["TM2 low net debt, only while rates are rising"] = cond(S["T04 low net debt / EBITDA"], rates_up)
    S["TM3 little short-term debt, only while rates are rising"] = cond(S["T07 little debt due within a year"], rates_up)
    S["TM4 foreign earners with a falling dollar, against with a rising one"] = cond(S["T32 high share of profit earned abroad"], -np.sign(dxy - dxy.shift(63)))
    S["TM5 treasury strength, only in stressed markets"] = cond(S["T35 treasury strength score"], (vix > vix.rolling(252).median()).astype(float))
    S["TM6 free cash flow yield, only while bond yields rise"] = cond(S["T19 free cash flow yield"], (tnx > tnx.shift(126)).astype(float))
    S["TM7 high interest cover, only while rates are rising"] = cond(S["T06 high interest cover"], rates_up)
    S["TM8 avoid funding stress, only in stressed markets"] = cond(S["T36 avoid funding-stress score"], (vix > vix.rolling(252).median()).astype(float))

    # ---- V: value
    S["V01 earnings yield"] = Mm(ni / mcap)
    S["V02 book to price"] = Mm(pos(eq) / mcap)
    S["V03 sales to price"] = Mm(rev / mcap)
    S["V04 operating cash flow to price"] = Mm(ocf / mcap)
    S["V05 EBITDA to enterprise value"] = Mm(ebitda / ev)
    S["V06 gross profit to enterprise value"] = Mm(gp / ev)
    S["V07 dividend yield"] = Mm(g("div").abs() / mcap)
    S["V08 net payout yield"] = Mm((div + buyb - isseq) / mcap)
    S["V09 buyback yield"] = Mm(g("buyb").abs() / mcap)
    S["V10 operating profit to enterprise value"] = Mm(opi / ev)
    S["V11 sales to enterprise value"] = Mm(rev / ev)
    S["V12 tangible book to price"] = Mm((eq - g("gw").fillna(0) - g("intan").fillna(0)) / mcap)

    # ---- Q: quality
    S["Q01 gross profit / assets"] = Mm(gp / A)
    S["Q02 return on assets"] = Mm(roa)
    S["Q03 return on equity"] = Mm(ni / pos(eq))
    S["Q04 operating profit / equity"] = Mm((gp - g("sga").fillna(0) - intexp.fillna(0)) / pos(eq))
    S["Q05 cash-based operating profit"] = Mm((opi + da - (nwc - nwc_l)) / A)
    S["Q06 high gross margin"] = Mm(gm)
    S["Q07 gross margin rising"] = Mm(gm - gm_l)
    S["Q08 high operating margin"] = Mm(om)
    S["Q09 operating margin rising"] = Mm(om - om_l)
    S["Q10 high asset turnover"] = Mm(turn)
    S["Q11 asset turnover rising"] = Mm(turn - turn_l)
    S["Q12 low accruals"] = Mm(-accr)
    lev, lev_l = ltd.fillna(0) / A, g("ltd_l").fillna(0) / pos(at_l)
    F = ((roa > 0).astype(float) + (ocf > 0) + (roa > roa_l) + (ocf > ni) + (lev < lev_l) + ((ca / pos(cl)) > (ca_l / pos(cl_l)))
         + (sh <= sh_l * 1.01) + (gm > gm_l) + (turn > turn_l)).where(at.notna() & ni.notna())
    S["Q13 Piotroski score"] = Mm(F + rk(roa) * 1e-3)
    S["Q14 low liabilities / assets"] = Mm(-lt / A)
    S["Q15 return on invested capital"] = Mm(opi / pos(debt.fillna(0) + eq - cash.fillna(0)))
    S["Q16 R&D vs market value"] = Mm(g("rd") / mcap)
    S["Q17 overheads falling vs sales"] = Mm(-(g("sga") / pos(rev) - g("sga_l") / pos(rev_l)))
    S["Q18 little goodwill"] = Mm(-g("gw").fillna(0) / A)
    S["Q19 low capital intensity"] = Mm(-g("ppe") / A)
    S["Q20 operating leverage"] = Mm((cogs.fillna(0) + g("sga").fillna(0)) / A)

    # ---- G: growth, investment, financing
    S["G01 low asset growth"] = Mm(-(at / pos(at_l) - 1))
    S["G02 low capex / assets"] = Mm(-capex / A)
    S["G03 low capex growth"] = Mm(-(capex / pos(capex_l) - 1))
    S["G04 low inventory growth"] = Mm(-(inv - inv_l) / A)
    noa = ((at - cash.fillna(0)) - (lt - debt.fillna(0))) / pos(at_l)
    S["G05 low net operating assets"] = Mm(-noa)
    S["G06 low sales growth"] = Mm(-(rev / pos(rev_l) - 1))
    S["G07 shrinking share count"] = Mm(-(sh / pos(sh_l) - 1))
    netd = (g("issd").abs().fillna(0) - g("repd").abs().fillna(0)).where(g("issd").notna() | g("repd").notna())
    S["G08 low net debt issuance"] = Mm(-netd / A)
    S["G09 low external financing"] = Mm(-(netd.fillna(0) + isseq - buyb - div) / A)
    S["G10 low goodwill growth (few acquisitions)"] = Mm(-(g("gw").fillna(0) - g("gw_l").fillna(0)) / A)
    S["G11 low growth in plant and inventory"] = Mm(-((g("ppe") - g("ppe_l")).fillna(0) + (inv - inv_l).fillna(0)) / pos(at_l))
    S["G12 low equity growth"] = Mm(-(eq / pos(eq_l) - 1))
    S["G13 high sales growth"] = Mm(rev / pos(rev_l) - 1)

    # ---- E: earnings news and filing behaviour
    S["E01 annual profit up vs assets"] = Mm((ni - ni_l) / A)
    S["E02 quarterly profit up vs a year ago"] = Mm((g("ni_q") - g("ni_q_l")) / A)
    qg = g("rev_q") / pos(g("rev_q_l")) - 1
    S["E03 quarterly sales growth"] = Mm(qg)
    S["E04 sales growth accelerating"] = Mm(qg - (rev / pos(rev_l) - 1))
    S["E05 quarterly operating margin up"] = Mm(g("opi_q") / pos(g("rev_q")) - g("opi_q_l") / pos(g("rev_q_l")))
    S["E06 quarterly gross margin up"] = Mm(g("gp_q") / pos(g("rev_q")) - g("gp_q_l") / pos(g("rev_q_l")))
    delay = (P["ni_filed"] - P["ni_end"]) / pd.Timedelta(days=1)
    S["E07 files annual report quickly"] = Mm(-delay.where((delay > 10) & (delay < 200)))
    S["E08 quarterly operating profit growth"] = Mm((g("opi_q") - g("opi_q_l")) / A)
    L = np.log1p(ret.fillna(0)).cumsum()
    filed = P["ni_q_filed"].where(P["ni_q_filed"] >= P["ni_filed"].fillna(pd.Timestamp("1900-01-01")), P["ni_filed"]).combine_first(P["ni_filed"])
    react = pd.DataFrame(np.nan, index=mends, columns=C.columns)
    pos_of = pd.Series(np.arange(len(idx)), index=idx)
    Lv, adjm = L.to_numpy(), np.log1p(mkt.fillna(0)).cumsum().to_numpy()
    for j, col in enumerate(C.columns):
        if col not in filed:
            continue
        f = filed[col]
        loc = idx.searchsorted(f.to_numpy(dtype="datetime64[ns]"))
        ok = f.notna().to_numpy() & (loc >= 1) & (loc + 1 < len(idx))
        r = np.full(len(f), np.nan)
        a, b = loc[ok] - 1, loc[ok] + 1
        r[ok] = (Lv[b, j] - Lv[a, j]) - (adjm[b] - adjm[a])
        me_loc = pos_of.reindex(mends).to_numpy()
        r[(loc + 1 >= me_loc)] = np.nan                           # reaction not yet complete at the month end
        react[col] = r
    S["E09 follow the reaction to the last filing"] = Mm(react)
    S["E10 fade the reaction to the last filing"] = Mm(-react)

    # ---- C: combinations
    S["C01 value + momentum"] = Mm(rk(ni / mcap) + rk(mom))
    S["C02 cheap and profitable (magic formula)"] = Mm(rk(opi / ev) + rk(opi / pos(debt.fillna(0) + eq - cash.fillna(0))))
    S["C03 gross profitability + book to price"] = Mm(rk(gp / A) + rk(pos(eq) / mcap))
    S["C04 free cash flow yield + buybacks"] = Mm(rk(fcf / mcap) + rk(buyb / mcap))
    qual = rk(gp / A) + rk(roa) + rk(-accr) + rk(-lt / A)
    S["C05 quality composite"] = Mm(qual)
    S["C06 quality + momentum"] = Mm(qual / 4 + rk(mom))
    S["C07 quality + low volatility"] = Mm(qual / 4 + rk(-vol))
    S["C08 net payout yield + momentum"] = Mm(rk((div + buyb - isseq) / mcap) + rk(mom))
    S["C09 treasury strength + cheap"] = Mm(liq / 4 + rk(ebitda / ev))
    S["C10 treasury strength + momentum"] = Mm(liq / 4 + rk(mom))
    S["C11 profitable with low asset growth"] = Mm(rk(gp / A) + rk(-(at / pos(at_l) - 1)))
    S["C12 low accruals + momentum"] = Mm(rk(-accr) + rk(mom))
    S["C13 Piotroski score among cheap stocks"] = Mm((F + rk(roa) * 1e-3).where(rk(pos(eq) / mcap) >= 0.5))
    S["C14 treasury strength among volatile stocks"] = Mm(liq.where(rk(vol) >= 0.5))
    S["C15 cheap + treasury strength + momentum"] = Mm(rk(ebitda / ev) + liq / 4 + rk(mom))
    S["C16 cash conversion improving + cheap"] = Mm(rk(-(ccc - ccc_l)) + rk(fcf / mcap))
    return S


def run(S, d, stage, only=None):
    rows = [report(n, g, nn, t, d.mkt, PERIODS[stage], MINY[stage]) for n, (g, nn, t) in S.items()
            if only is None or n.split()[0] in only]
    df = pd.DataFrame(rows).drop(columns=["ok"])
    df.insert(0, "id", df["name"].str.split().str[0])
    return df


def show(df):
    print(f"{'strategy':62s} {'gross':>6s} {'net':>6s} {'alpha':>6s} {'t':>6s} {'beta':>5s} {'yrs+':>5s} {'maxDD':>5s}")
    for r in df.sort_values("t", ascending=False).itertuples():
        print(f"{r.name:62s} {r.gross*100:+6.1f} {r.net*100:+6.1f} {r.alpha*100:+6.1f} {r.t:6.2f} {r.beta:+5.2f} {r.pos:>2d}/{r.nyr:<2d} {r.dd*100:5.0f}")


def pipeline(O, C, V, px, panels, macro, sectors=None):
    d = Data(O, C, V)
    mem = membership(d.C.index, d.C.columns)
    d.uni = d.uni & mem
    d.mkt = d.ret.where(d.uni).mean(axis=1)
    mends = d.C.index[d.month_end]
    P = stack(panels, mends, d.C.columns)
    S = build(d, P, px.reindex(index=mends), macro, sectors)
    if sectors is not None:
        known = sectors.reindex(d.C.columns).notna()
        print(f"sector-adjusted run: {int(known.sum())} of {len(known)} tickers have a sector; the rest are ranked together as 'Other'")
    cover = P["at"].where(d.uni[d.month_end]).notna().sum(axis=1) / d.uni[d.month_end].sum(axis=1).clip(lower=1)
    print(f"universe/day median {int(d.uni.loc['2012':].sum(axis=1).median())}; index members with prices by year: "
          + ", ".join(f"{y}:{int(v)}" for y, v in d.uni.sum(axis=1).groupby(d.uni.index.year).median().items() if y >= 2012))
    print("share of universe with SEC balance-sheet data by year: " + ", ".join(f"{y}:{v:.0%}" for y, v in cover.groupby(cover.index.year).mean().items() if y >= 2012))
    return d, S


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--facts-zip", help="companyfacts.zip downloaded by hand from the SEC bulk-data page")
    ap.add_argument("--tickers-json", help="company_tickers.json saved by hand from sec.gov")
    ap.add_argument("--use-cache", action="store_true", help="reuse prices and filings saved by the previous run")
    ap.add_argument("--sector-neutral", action="store_true", help="rank every signal inside its sector (PREREG7)")
    ap.add_argument("--confirm-only", default="", help="comma-separated strategy ids to run on 2023-26 only (PREREG8)")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    TAG = "battery_fund_sn" if args.sector_neutral else "battery_fund"
    if args.confirm_only:
        TAG += "_pre8"
    PRE = "fund_sn" if args.sector_neutral else "fund"
    contact = os.environ.get("SEC_CONTACT", "").strip()
    if args.use_cache:
        sys.stdout = Tee(os.path.join(OUT, TAG + ".txt"))
    elif args.facts_zip:
        if not args.tickers_json:
            raise SystemExit("--tickers-json is needed with --facts-zip")
        for label, f in (("--facts-zip", args.facts_zip), ("--tickers-json", args.tickers_json)):
            if not os.path.isfile(f):
                folder = os.path.dirname(f) or "."
                near = [n for n in os.listdir(folder) if n.lower().startswith("company")] if os.path.isdir(folder) else []
                raise SystemExit(f"{label}: file not found: {f}\nFiles in that folder starting with 'company': {near or 'none'}")
        import json as _json
        try:
            _json.load(open(args.tickers_json, encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            raise SystemExit(f"--tickers-json is not valid JSON ({e}). Open the link in a browser and save the page as plain text.")
        sys.stdout = Tee(os.path.join(OUT, TAG + ".txt"))
    elif "@" not in contact:
        raise SystemExit("SEC_CONTACT is not set. Add a repo secret SEC_CONTACT with a contact email; the SEC requires one in every request.")
    import pickle
    import traceback
    cache = os.path.join(HERE, "cache_fund.pkl")
    try:
        if args.use_cache and os.path.isfile(cache):
            O, C, V, px, missing, macro, panels = pickle.load(open(cache, "rb"))
            print(f"using saved prices and filings: {C.shape[1]} tickers, {len(panels)} companies with filings")
        else:
            tickers = [t.strip() for t in open(os.path.join(HERE, "data", "spx_members_2010_on.txt")) if t.strip()]
            O, C, V, px, missing = fetch_yahoo(tickers)
            if C.shape[1] < 400:
                raise SystemExit(f"Only {C.shape[1]} tickers downloaded")
            macro = fetch_macro(C.index)
            d0 = Data(O, C, V)
            mends = d0.C.index[d0.month_end]
            if args.facts_zip:
                panels = load_sec_local(list(d0.C.columns), args.facts_zip, args.tickers_json, pd.DatetimeIndex(mends))
            else:
                panels = fetch_sec(list(d0.C.columns), contact, pd.DatetimeIndex(mends))
            pickle.dump((O, C, V, px, missing, macro, panels), open(cache, "wb"))
        main_tail = True
    except SystemExit:
        raise
    except Exception:
        print(traceback.format_exc())
        raise
    try:
        sectors = pd.read_csv(os.path.join(HERE, "data", "spx_sectors.csv")).set_index("ticker")["sector"] if args.sector_neutral else None
        d, S = pipeline(O, C, V, px, panels, macro, sectors)
        if args.confirm_only:
            ids = set(args.confirm_only.split(","))
            cf = run(S, d, "confirm", only=ids)
            cf["passed"] = (cf.t >= 2.0) & (cf.pos >= 3)
            cf.round(5).to_csv(os.path.join(OUT, f"{PRE}_pre8_confirm.csv"), index=False)
            print("\nPREREG8 CONFIRM  2023-2026\n")
            show(cf)
            for r in cf.itertuples():
                print(f"{'PASS' if r.passed else 'FAIL'}  {r.name}: alpha {r.alpha*100:+.1f}%/yr, t={r.t:.2f}, {r.pos}/{r.nyr} years positive; {r.years}")
            raise SystemExit(0)
        s1, s2 = run(S, d, "screen1"), run(S, d, "screen2")
        s1.round(5).to_csv(os.path.join(OUT, f"{PRE}_screen1.csv"), index=False)
        s2.round(5).to_csv(os.path.join(OUT, f"{PRE}_screen2.csv"), index=False)
        print(f"\nSCREEN 1  2012-2016  strategies {len(s1)}; tickers with prices {C.shape[1]} (unavailable {len(missing)})\n")
        show(s1)
        print("\nSCREEN 2  2017-2022\n")
        show(s2)
        a, b = s1.set_index("id"), s2.set_index("id")
        both = [i for i in a.index if a.loc[i, "t"] >= 1.5 and b.loc[i, "t"] >= 1.5 and a.loc[i, "alpha"] > 0 and b.loc[i, "alpha"] > 0]
        print(f"\nt >= 1.5: screen 1 {int((s1.t >= 1.5).sum())}, screen 2 {int((s2.t >= 1.5).sum())} of {len(s1)} (about {0.067 * len(s1):.0f} each by luck)")
        print(f"PROMOTED (both screens): {both or 'none'}\n")
        if both:
            cf = run(S, d, "confirm", only=set(both))
            cf["passed"] = (cf.t >= 2.0) & (cf.pos >= 3)
            cf.round(5).to_csv(os.path.join(OUT, f"{PRE}_confirm.csv"), index=False)
            print("CONFIRM  2023-2026 (promoted only)\n")
            show(cf)
            for r in cf.itertuples():
                print(f"{'PASS' if r.passed else 'FAIL'}  {r.name}: alpha {r.alpha*100:+.1f}%/yr, t={r.t:.2f}, {r.pos}/{r.nyr} years positive; {r.years}")
    except Exception:
        print(traceback.format_exc())
        raise
