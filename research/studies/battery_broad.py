"""Banks and smaller companies, from the SEC bulk file. Rules: research/prereg/PREREG09.md.

    python research/studies/battery_broad.py --facts-zip companyfacts.zip --tickers-json company_tickers.json
    python research/studies/battery_broad.py --use-cache          (after a first run has saved its data)

Long run: about an hour the first time (reads every listed company from the zip, then downloads prices).
"""
import argparse
import json
import os
import pickle
import sys
import traceback
import zipfile

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
import battery_fund as bf  # noqa: E402
from battery import Data, report  # noqa: E402

OUT = os.path.join(HERE, "out")
BANK = {
    "dep": ("I", "USD", ["Deposits"]),
    "dep_nib": ("I", "USD", ["NoninterestBearingDepositLiabilities", "NoninterestBearingDepositLiabilitiesDomestic"]),
    "dep_time": ("I", "USD", ["TimeDeposits", "TimeDepositsAtOrAboveFDICInsuranceLimit", "TimeDeposits100000OrMore"]),
    "fhlb": ("I", "USD", ["AdvancesFromFederalHomeLoanBanks", "FederalHomeLoanBankAdvancesLongTerm"]),
    "oborrow": ("I", "USD", ["OtherBorrowings", "ShortTermBorrowings", "OtherShortTermBorrowings"]),
    "loans": ("I", "USD", ["LoansAndLeasesReceivableNetReportedAmount", "LoansAndLeasesReceivableNetOfDeferredIncome",
                            "FinancingReceivableExcludingAccruedInterestAfterAllowanceForCreditLoss", "NotesReceivableNet"]),
    "aoci": ("I", "USD", ["AccumulatedOtherComprehensiveIncomeLossNetOfTax"]),
    "htm": ("I", "USD", ["HeldToMaturitySecurities", "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLoss",
                          "DebtSecuritiesHeldToMaturityExcludingAccruedInterestAfterAllowanceForCreditLoss"]),
    "cashdue": ("I", "USD", ["CashAndDueFromBanks", "CashAndCashEquivalentsAtCarryingValue"]),
    "int_dep": ("A", "USD", ["InterestExpenseDeposits"]),
    "nii": ("A", "USD", ["InterestIncomeExpenseNet", "InterestIncomeExpenseAfterProvisionForLoanLoss"]),
    "prov": ("A", "USD", ["ProvisionForLoanAndLeaseLosses", "ProvisionForLoanLeaseAndOtherLosses", "ProvisionForCreditLosses",
                           "ProvisionForLoanLossesExpensed"]),
    "nonint_exp": ("A", "USD", ["NoninterestExpense"]),
    "nonint_inc": ("A", "USD", ["NoninterestIncome"]),
}
bf.CONCEPTS.update(BANK)
bf.WANTED.update({t for _, _, tags in BANK.values() for t in tags})
PERIODS, MINY = bf.PERIODS, bf.MINY


class BroadData(Data):
    def __init__(self, O, C, V, lo, hi, minp, cost, borrow, allowed=None):
        O, C = O.mask(O <= 0), C.mask(C <= 0)
        adv = (C * V).rolling(60, min_periods=40).median().shift(1)
        hist = C.notna().cumsum().shift(1)
        uni = (C.shift(1) >= minp) & (adv >= lo) & (adv < hi) & (hist >= 250)
        if allowed is not None:
            uni = uni & pd.Series(True, index=[c for c in C.columns if c in allowed]).reindex(C.columns).fillna(False).astype(bool)
        keep = uni.any(axis=0)
        self.O, self.C, self.V, self.uni = O.loc[:, keep], C.loc[:, keep], V.loc[:, keep], uni.loc[:, keep]
        self.ret = self.C / self.C.shift(1) - 1
        self.ret = self.ret.mask((self.ret > 3) | (self.ret < -0.95))
        self.mkt = self.ret.where(self.uni).mean(axis=1)
        m = pd.Series(self.C.index.month, index=self.C.index)
        self.month_end = (m != m.shift(-1)).to_numpy().copy()
        self.month_end[-1] = False
        self.cost, self.borrow = cost, borrow

    def run_w(self, w, cost=None, borrow=True):
        h = w.shift(2).fillna(0.0)
        gross = (h * self.ret.fillna(0.0)).sum(axis=1)
        turn = (h - h.shift(1)).abs().sum(axis=1)
        net = gross - turn * self.cost - h.clip(upper=0).abs().sum(axis=1) * self.borrow
        return gross, net, turn


def scan_zip(zip_path, tickers_json, month_ends):
    m = json.load(open(tickers_json, encoding="utf-8"))
    first = {}
    for v in m.values():                                   # first ticker listed per company
        first.setdefault(int(v["cik_str"]), v["ticker"].upper().replace("-", "."))
    out, n = {}, 0
    with zipfile.ZipFile(zip_path) as z:
        names = set(z.namelist())
        todo = [(c, t) for c, t in first.items() if f"CIK{c:010d}.json" in names]
        print(f"companies with a ticker and a facts file: {len(todo)}", flush=True)
        for i, (c, t) in enumerate(todo):
            raw = z.read(f"CIK{c:010d}.json")
            if b'"us-gaap"' not in raw or b'"Assets"' not in raw:
                continue
            try:
                df = bf.parse_company(json.loads(raw))
            except Exception:  # noqa: BLE001
                continue
            if df is None or not (df["tag"] == "Assets").any():
                continue
            p = bf.asof_panel(df, month_ends)
            comp = {k: (x["val"].to_numpy("float32"), x["lag"].to_numpy("float32")) for k, x in p.items()}
            for k in ("ni", "ni_q"):
                if k in p:
                    comp[k + "_dates"] = (p[k]["end"].to_numpy("datetime64[ns]"), p[k]["filed"].to_numpy("datetime64[ns]"))
            out[t] = comp
            n += 1
            if i % 250 == 0:
                print(f"SEC bulk file {i}/{len(todo)}  kept {n}", flush=True)
    print(f"SEC: {len(out)} companies with US-GAAP balance sheets")
    return out


def stack(panels, month_ends, cols):
    P = {}
    nan = np.full(len(month_ends), np.nan, dtype="float32")
    for key in bf.CONCEPTS:
        for j, name in ((0, key), (1, key + "_l")):
            P[name] = pd.DataFrame({t: (panels[t][key][j] if t in panels and key in panels[t] else nan) for t in cols},
                                   index=month_ends).astype("float64")
    nat = np.full(len(month_ends), np.datetime64("NaT"), dtype="datetime64[ns]")
    for key in ("ni", "ni_q"):
        for j, f in ((0, "end"), (1, "filed")):
            P[f"{key}_{f}"] = pd.DataFrame({t: (panels[t][key + "_dates"][j] if t in panels and key + "_dates" in panels[t] else nat)
                                            for t in cols}, index=month_ends)
    return P


def build_banks(d, P, px_m, macro):
    C, ret = d.C, d.ret
    idx, me = C.index, d.month_end
    mends, uni_m = idx[me], d.uni[me]
    S = {}

    def Mm(sig):
        w_m = d.ls(sig.reindex(index=mends, columns=C.columns).where(uni_m))
        return d.run_w(w_m.reindex(idx, method="ffill", limit=25).fillna(0.0))

    def cond(res, c):
        g, n, t = res
        k = c.reindex(idx).shift(2).fillna(0)
        return g * k, n * k, t * k

    def rk(x):
        return x.reindex(index=mends, columns=C.columns).where(uni_m).rank(axis=1, pct=True)

    pos = lambda x: x.where(x > 0)
    g = lambda k: P[k]
    at, dep, eq = pos(g("at")), pos(g("dep")), g("eq")
    whole = (g("fhlb").fillna(0) + g("oborrow").fillna(0) + g("ltd").fillna(0)).where(g("at").notna())
    codep, codep_l = g("int_dep").abs() / dep, g("int_dep_l").abs() / pos(g("dep_l"))
    sh = g("shd_q").combine_first(g("shd")).combine_first(g("shc"))
    mcap = pos(px_m.reindex(index=mends, columns=C.columns) * sh)
    nim, nim_l = g("nii") / at, g("nii_l") / pos(g("at_l"))
    S["B01 high share of non-interest deposits"] = Mm(g("dep_nib") / dep)
    S["B02 low cost of deposits"] = Mm(-codep)
    S["B03 cost of deposits rising slowly"] = Mm(-(codep - codep_l))
    S["B04 low wholesale funding"] = Mm(-whole / at)
    S["B05 low loans to deposits"] = Mm(-g("loans") / dep)
    S["B06 high equity to assets"] = Mm(eq / at)
    S["B07 small unrealised bond losses (AOCI / equity)"] = Mm(g("aoci") / pos(eq))
    S["B08 few held-to-maturity bonds"] = Mm(-g("htm").fillna(0) / at)
    S["B09 deposit growth"] = Mm(g("dep") / pos(g("dep_l")) - 1)
    S["B10 few time deposits"] = Mm(-g("dep_time") / dep)
    S["B11 high net interest margin"] = Mm(nim)
    S["B12 net interest margin rising"] = Mm(nim - nim_l)
    S["B13 low loan-loss provisions"] = Mm(-g("prov") / pos(g("loans")))
    S["B14 return on assets"] = Mm(g("ni") / at)
    S["B15 low cost-to-income"] = Mm(-g("nonint_exp") / pos(g("nii") + g("nonint_inc").fillna(0)))
    S["B16 cash and due from banks / assets"] = Mm(g("cashdue") / at)
    S["B17 deposits fund the balance sheet"] = Mm(dep / at)
    frag = (rk(-g("dep_nib") / dep).fillna(0.5) + rk(codep).fillna(0.5) + rk(whole / at).fillna(0.5)
            + rk(-g("aoci") / pos(eq)).fillna(0.5) + rk(g("loans") / dep).fillna(0.5)).where(uni_m & g("dep").reindex(index=mends, columns=C.columns).notna())
    S["B18 avoid fragile funding (composite)"] = Mm(-frag)
    effr, vix = macro["effr"], macro["vix"]
    S["B19 avoid fragile funding, only while rates rise"] = cond(S["B18 avoid fragile funding (composite)"], (effr > effr.shift(252)).astype(float))
    S["B20 avoid fragile funding, only in stressed markets"] = cond(S["B18 avoid fragile funding (composite)"], (vix > vix.rolling(252).median()).astype(float))
    S["B21 low cost of deposits, only while rates rise"] = cond(S["B02 low cost of deposits"], (effr > effr.shift(252)).astype(float))
    tbv = (eq - g("gw").fillna(0) - g("intan").fillna(0))
    S["B22 tangible book to price"] = Mm(tbv / mcap)
    S["B23 earnings yield"] = Mm(g("ni") / mcap)
    S["B24 cheap and soundly funded"] = Mm(rk(tbv / mcap) + (1 - frag / 5))
    S["B25 bank momentum 12-1"] = Mm((C.shift(21) / C.shift(252) - 1)[me])
    cover = {k: float(g(k).reindex(index=mends, columns=C.columns).where(uni_m).notna().sum(axis=1).iloc[-24:].mean()) for k in BANK}
    print("bank data coverage (avg banks with the item, last 2 years): " + ", ".join(f"{k}:{v:.0f}" for k, v in cover.items()))
    return S


def run_set(label, S, d, pre):
    def run(stage, only=None):
        rows = [report(n, g, nn, t, d.mkt, PERIODS[stage], MINY[stage]) for n, (g, nn, t) in S.items()
                if only is None or n.split()[0] in only]
        df = pd.DataFrame(rows).drop(columns=["ok"])
        df.insert(0, "id", df["name"].str.split().str[0])
        return df
    s1, s2 = run("screen1"), run("screen2")
    s1.round(5).to_csv(os.path.join(OUT, f"{pre}_screen1.csv"), index=False)
    s2.round(5).to_csv(os.path.join(OUT, f"{pre}_screen2.csv"), index=False)
    u = d.uni.sum(axis=1)
    print(f"\n===== {label} =====\nuniverse per day by year: " + ", ".join(f"{y}:{int(v)}" for y, v in u.groupby(u.index.year).median().items() if y >= 2012))
    print(f"\nSCREEN 1  2012-2016  strategies {len(s1)}\n")
    bf.show(s1)
    print("\nSCREEN 2  2017-2022\n")
    bf.show(s2)
    a, b = s1.set_index("id"), s2.set_index("id")
    both = [i for i in a.index if a.loc[i, "t"] >= 1.5 and b.loc[i, "t"] >= 1.5 and a.loc[i, "alpha"] > 0 and b.loc[i, "alpha"] > 0]
    print(f"\nt >= 1.5: screen 1 {int((s1.t >= 1.5).sum())}, screen 2 {int((s2.t >= 1.5).sum())} of {len(s1)} (about {0.067 * len(s1):.0f} each by luck)")
    print(f"PROMOTED (both screens): {both or 'none'}\n")
    if both:
        cf = run("confirm", set(both))
        cf["passed"] = (cf.t >= 2.0) & (cf.pos >= 3)
        cf.round(5).to_csv(os.path.join(OUT, f"{pre}_confirm.csv"), index=False)
        print("CONFIRM  2023-2026 (promoted only)\n")
        bf.show(cf)
        for r in cf.itertuples():
            print(f"{'PASS' if r.passed else 'FAIL'}  {r.name}: alpha {r.alpha*100:+.1f}%/yr, t={r.t:.2f}, {r.pos}/{r.nyr} years positive; {r.years}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--facts-zip")
    ap.add_argument("--tickers-json")
    ap.add_argument("--use-cache", action="store_true")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    c_sec, c_px = os.path.join(HERE, "cache_broad_sec.pkl"), os.path.join(HERE, "cache_broad_px.pkl")
    if not (args.use_cache and os.path.isfile(c_sec)):
        for label, f in (("--facts-zip", args.facts_zip), ("--tickers-json", args.tickers_json)):
            if not f or not os.path.isfile(f):
                raise SystemExit(f"{label}: file not found: {f}")
    sys.stdout = bf.Tee(os.path.join(OUT, "battery_broad.txt"))
    try:
        if os.path.isfile(c_sec) and (args.use_cache or True):
            mends, panels = pickle.load(open(c_sec, "rb"))
            print(f"using saved filings: {len(panels)} companies")
        else:
            import yfinance as yf
            spy = yf.download("SPY", start=bf.PRICE_START, auto_adjust=True, progress=False)["Close"]
            idx = pd.to_datetime(spy.index).tz_localize(None)
            mm = pd.Series(idx.month, index=idx)
            me = (mm != mm.shift(-1)).to_numpy().copy()
            me[-1] = False
            mends = pd.DatetimeIndex(idx[me])
            panels = scan_zip(args.facts_zip, args.tickers_json, mends)
            pickle.dump((mends, panels), open(c_sec, "wb"))
        if os.path.isfile(c_px):
            O, C, V, px, missing, macro = pickle.load(open(c_px, "rb"))
            print(f"using saved prices: {C.shape[1]} tickers")
        else:
            O, C, V, px, missing = bf.fetch_yahoo(sorted(panels))
            macro = bf.fetch_macro(C.index)
            pickle.dump((O, C, V, px, missing, macro), open(c_px, "wb"))
        print(f"companies with filings {len(panels)}; with prices {C.shape[1]}")

        def prepare(d):
            mends_d = d.C.index[d.month_end]
            P = stack(panels, mends_d, list(d.C.columns))
            return P, px.reindex(index=mends_d)

        # banks: deposits at least half of assets
        isbank = [t for t, p in panels.items() if "dep" in p and "at" in p
                  and np.nanmedian(p["dep"][0] / np.where(p["at"][0] > 0, p["at"][0], np.nan)) >= 0.5]
        print(f"banks identified (deposits >= half of assets): {len(isbank)}")
        d = BroadData(O, C, V, lo=5e5, hi=np.inf, minp=2, cost=0.003, borrow=0.02 / 252, allowed=set(isbank))
        P, px_m = prepare(d)
        run_set("BANKS (25 strategies, 30 bps each way)", build_banks(d, P, px_m, macro), d, "bank")
        del d, P
        # smaller companies: $1M-$20M traded a day, banks excluded
        nonbank = set(panels) - set(isbank)
        d = BroadData(O, C, V, lo=1e6, hi=2e7, minp=2, cost=0.003, borrow=0.02 / 252, allowed=nonbank)
        P, px_m = prepare(d)
        run_set("SMALLER COMPANIES (119 strategies, 30 bps each way)", bf.build(d, P, px_m, macro), d, "small")
    except SystemExit:
        raise
    except Exception:
        print(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
