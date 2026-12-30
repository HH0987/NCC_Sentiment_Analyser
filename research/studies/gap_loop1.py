"""PREREG48: gap loop iteration 1 — survivorship-free filing signals aggregated to industries and the market.
    python research/studies/gap_loop1.py
"""
import math
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT, DATA = os.path.join(HERE, "out"), os.path.join(HERE, "data")
SUP = os.path.join(DATA, "supplier")
sys.path.insert(0, CODE)
MONTHS = pd.date_range("2005-01-31", "2025-06-30", freq="ME")
SCREEN = ("2007-01-31", "2015-12-31")
HOLD = ("2016-01-31", "2025-05-31")
LOG = []
ETF_SIC = {
    "XLE": [(13,), (29,)], "XLB": [(10,), (12,), (14,), (26,), (28, "not283"), (32,), (33,)], "XLF": [(s,) for s in range(60, 68)],
    "XLI": [(15,), (16,), (17,), (34,), (35, "not357"), (37, "not371")] + [(s,) for s in range(40, 48)] + [(50,)],
    "XLK": [("357",), ("366",), ("367",), ("737",)], "XLP": [(20,), (21,), (54,), ("284",)], "XLU": [(49,)],
    "XLV": [("283",), ("384",), ("385",), (80,)], "XLY": [(23,), (25,), (31,), ("371",), (52,), (53,), (55,), (56,), (57,), (58,), (59,), (70,), (78,), (79,)],
    "KRE": [("602",), ("603",)], "XHB": [("152",), ("153",)], "XRT": [(53,), (56,), (57,), (59,)], "XME": [(10,), (33,)],
    "XOP": [(13,)], "SMH": [("367",)], "IBB": [("283",)],
}
ETFS = list(ETF_SIC)


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


def groups_of(sic):
    if pd.isna(sic):
        return []
    s = int(sic)
    s2, s3 = s // 100, str(s // 10)
    out = []
    for etf, rules in ETF_SIC.items():
        for r in rules:
            if isinstance(r[0], str):
                if s3 == r[0]:
                    out.append(etf)
                    break
            elif s2 == r[0]:
                if len(r) == 2 and s3 == r[1][3:]:
                    continue
                out.append(etf)
                break
    return out


def nw_t(x, lags=3):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n < 12:
        return np.nan
    d = x - x.mean()
    v = d @ d / n
    for l in range(1, lags + 1):
        v += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / math.sqrt(max(v, 1e-20) / n)


def zscore(s, w):
    m = s.rolling(w, min_periods=int(w * 0.75)).mean().shift(1)
    sd = s.rolling(w, min_periods=int(w * 0.75)).std().shift(1)
    return (s - m) / sd


# ------------------------------------------------------------------ signals
def event_signals(sic, tickers):
    e = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["cik", "filed", "items", "cfo_leaving"], dtype=str)
    e["filed"] = pd.to_datetime(e["filed"], errors="coerce")
    e["cik"] = pd.to_numeric(e["cik"], errors="coerce")
    e = e.dropna(subset=["filed", "cik"])
    e = e[e.filed >= "2003-01-01"].sort_values("filed")
    it = e["items"].fillna("")
    has = lambda codes: it.str.contains(r"\b(?:" + "|".join(c.replace(".", r"\.") for c in codes) + r")\b").values
    cfo = (e["cfo_leaving"] == "True").values
    flags = {
        "adverse": has(["1.02", "1.03", "2.04", "2.05", "2.06", "3.01", "4.01", "4.02"]) | cfo,
        "severe": has(["1.03", "2.04", "3.01"]), "restatement/auditor": has(["4.01", "4.02"]), "impairment/restructuring": has(["2.05", "2.06"]),
        "CFO left": cfo, "new debt": has(["2.03"]), "agreement entered": has(["1.01"]), "other events (8.01)": has(["8.01"]),
        "Reg FD (7.01)": has(["7.01"]), "officer changes (5.02)": has(["5.02"]), "all 8-Ks": np.ones(len(e), bool)}
    gmap = {c: groups_of(s) for c, s in sic.items()}
    tickset = set(tickers)
    no_tick = ~e["cik"].isin(tickset).values
    dates = e["filed"].values
    ciks = e["cik"].values
    rows = []
    for m in MONTHS:
        mv = np.datetime64(m) + np.timedelta64(1, "D")
        a365 = np.searchsorted(dates, mv - np.timedelta64(365, "D"))
        a90 = np.searchsorted(dates, mv - np.timedelta64(90, "D"))
        b = np.searchsorted(dates, mv)
        active = set(ciks[a365:b])
        if not active:
            continue
        win = slice(a90, b)
        act_by_g = {"ALL": len(active)}
        for c in active:
            for g in gmap.get(c, []):
                act_by_g[g] = act_by_g.get(g, 0) + 1
        row = {"m": m}
        for name, fl in flags.items():
            hit = set(ciks[win][fl[win]])
            row[("ALL", name)] = len(hit) / act_by_g["ALL"]
            cnt = {}
            for c in hit:
                for g in gmap.get(c, []):
                    cnt[g] = cnt.get(g, 0) + 1
            for g in ETFS:
                if act_by_g.get(g, 0) >= 20:
                    row[(g, name)] = cnt.get(g, 0) / act_by_g[g]
        small_active = len([c for c in active if c not in tickset])
        sm_hit = set(ciks[win][flags["adverse"][win] & no_tick[win]])
        row[("ALL", "small-filer adverse")] = len(sm_hit) / max(small_active, 1)
        rows.append(row)
    S = pd.DataFrame(rows).set_index("m")
    S.columns = pd.MultiIndex.from_tuples(S.columns)
    note(f"8-K signals: {len(S)} months; filers with SIC mapped to an ETF: {sum(1 for v in gmap.values() if v):,}")
    return S


def account_signals(sic):
    from supplier_squeeze import excess, yoy
    F = pd.read_csv(os.path.join(SUP, "fund_q.csv.gz"), parse_dates=["period_end"])
    for c in ("acc_p", "acc_r"):
        F[c] = pd.to_datetime(F[c], utc=True, errors="coerce")
    F["acc"] = F[["acc_p", "acc_r"]].min(axis=1).dt.tz_convert("America/New_York").dt.tz_localize(None)
    F["sic2"] = pd.to_numeric(F["cik"].map(sic), errors="coerce") // 100
    F["sic1"] = pd.to_numeric(F["cik"].map(sic), errors="coerce") // 1000
    F = yoy(F)
    prev = F[["cik", "period_end", "cogs"]].copy()
    prev["key"] = prev["period_end"] + pd.Timedelta(days=365)
    F = pd.merge_asof(F.sort_values("period_end"), prev.rename(columns={"cogs": "cogs_l", "period_end": "pe_ll"}).sort_values("key"),
                      left_on="period_end", right_on="key", by="cik", tolerance=pd.Timedelta(days=20), direction="nearest", suffixes=("", "_c"))
    F["g_cogs"] = np.where(F.cogs_l > 0, F.cogs / F.cogs_l - 1, np.nan)
    for a_, b_ in (("d_dpo", "x_dpo"), ("d_dso", "x_dso"), ("g_rev", "x_rev"), ("g_cogs", "x_cogs")):
        F = excess(F, a_, b_)
    F = F.dropna(subset=["acc"]).sort_values("acc")
    F["groups"] = F["cik"].map(lambda c: groups_of(sic.get(c)))
    rows = []
    names = {"x_dpo": "payables days (excess)", "x_dso": "receivables days (excess)", "x_rev": "revenue growth (excess)", "x_cogs": "cost growth (excess)"}
    for m in MONTHS:
        w = F[(F.acc > m - pd.Timedelta(days=120)) & (F.acc <= m + pd.Timedelta(days=1))]
        if len(w) < 50:
            continue
        row = {"m": m}
        for col, nm in names.items():
            row[("ALL", nm)] = w[col].median()
        ex = w.explode("groups")
        for g, gg in ex.groupby("groups"):
            if len(gg) >= 15:
                for col, nm in names.items():
                    row[(g, nm)] = gg[col].median()
        rows.append(row)
    S = pd.DataFrame(rows).set_index("m")
    S.columns = pd.MultiIndex.from_tuples(S.columns)
    note(f"Account signals: {len(S)} months")
    return S


def language_signals(sic):
    import cfo_style as cs
    D = pd.read_csv(os.path.join(DATA, "cfo", "filings_features.csv.gz"))
    D = D.sort_values("words", ascending=False).drop_duplicates(["cik", "year"])
    kk = D["cfo_raw"].map(cs.rekey)
    D["cfo_key"] = kk.map(lambda x: x[0])
    D = cs.adjust(D, cs.STYLE + cs.CONCERN).sort_values(["cik", "year"]).dropna(subset=["words"])
    g = D.groupby("cik")
    D["d_concern"] = D["concern_index_a"] - g["concern_index_a"].shift(1)
    D["new_cfo"] = (D["cfo_key"].notna() & g["cfo_key"].shift(1).notna() & (D["cfo_key"] != g["cfo_key"].shift(1))).astype(float)
    D["groups"] = D["cik"].map(lambda c: groups_of(sic.get(c)))
    rows = {}
    for y, gy in D.groupby("year"):
        vals = {("ALL", "concern change (MD&A)"): gy["d_concern"].mean(), ("ALL", "new CFO share"): gy["new_cfo"].mean()}
        ex = gy.explode("groups")
        for gname, gg in ex.groupby("groups"):
            if len(gg) >= 15:
                vals[(gname, "concern change (MD&A)")] = gg["d_concern"].mean()
                vals[(gname, "new CFO share")] = gg["new_cfo"].mean()
        for m in MONTHS[MONTHS.year == int(y) + 1]:
            rows[m] = vals
    S = pd.DataFrame.from_dict(rows, orient="index")
    S.columns = pd.MultiIndex.from_tuples(S.columns)
    note(f"Language signals: {len(S)} months")
    return S


# ------------------------------------------------------------------ main
def main():
    from scipy.stats import norm, spearmanr
    import yfinance as yf
    sic = pd.read_csv(os.path.join(SUP, "sic.csv.gz"), index_col=0)["sic"]
    tickers = pd.read_csv(os.path.join(SUP, "tickers.csv.gz"))["cik"].dropna().astype(int).tolist()
    S = pd.concat([event_signals(sic, tickers), account_signals(sic), language_signals(sic)], axis=1).reindex(MONTHS)
    Z = pd.DataFrame({k: zscore(S[k], 36 if "CFO share" in k[1] or "MD&A" in k[1] else 24) for k in S.columns})
    Z.columns = pd.MultiIndex.from_tuples(Z.columns)
    px = yf.download(ETFS + ["SPY", "IWM", "HYG", "IEF", "TLT", "^IRX"], start="2004-01-01", progress=False, auto_adjust=True)["Close"]
    mp = px.resample("ME").last().reindex(MONTHS)
    rf = (mp["^IRX"] / 100 / 12).shift(0)
    nxt = mp.pct_change(fill_method=None).shift(-1)
    rel = nxt[ETFS].sub(nxt[ETFS].mean(axis=1), axis=0)
    targets = {"SPY excess": nxt["SPY"] - rf, "IWM excess": nxt["IWM"] - rf, "HYG - IEF": nxt["HYG"] - nxt["IEF"],
               "TLT excess": nxt["TLT"] - rf, "IWM - SPY": nxt["IWM"] - nxt["SPY"]}
    sc = (MONTHS >= SCREEN[0]) & (MONTHS <= SCREEN[1])
    ho = (MONTHS >= HOLD[0]) & (MONTHS <= HOLD[1])
    signals = sorted(set(k[1] for k in Z.columns))
    tests = []
    for sname in signals:
        cols = [g for g in ETFS if (g, sname) in Z.columns]
        if len(cols) >= 8:
            zz = Z.xs(sname, axis=1, level=1)[cols]
            ic = pd.Series(np.nan, index=MONTHS)
            for m in MONTHS:
                a, b = zz.loc[m], rel.loc[m, cols]
                ok = a.notna() & b.notna()
                if ok.sum() >= 8:
                    ic[m] = spearmanr(a[ok], b[ok]).correlation
            if ic[sc].notna().sum() < 24 or ic[ho].notna().sum() < 24:
                continue
            t_sc = nw_t(ic[sc].values)
            sgn = np.sign(np.nanmean(ic[sc].values)) or 1.0
            ls, prev = pd.Series(np.nan, index=MONTHS), None
            for m in MONTHS:
                a, b = zz.loc[m] * sgn, rel.loc[m, cols]
                ok = a.notna() & b.notna()
                if ok.sum() < 8:
                    continue
                r = a[ok].sort_values()
                lo, hi = set(r.index[:3]), set(r.index[-3:])
                turn = 1.0 if prev is None else (len(lo - prev[0]) + len(hi - prev[1])) / 6
                ls[m] = b[list(hi)].mean() - b[list(lo)].mean() - 2 * 0.0003 * turn * 2
                prev = (lo, hi)
            tests.append(dict(kind="cross-section", signal=sname, target="industry ETFs (relative)", t_sc=t_sc, mean_sc=np.nanmean(ic[sc].values),
                              t_ho_stat=nw_t(ic[ho].values * sgn), mean_ho=np.nanmean(ic[ho].values) * sgn, trade=ls, n_sc=int(ic[sc].notna().sum())))
        if ("ALL", sname) in Z.columns:
            x = Z[("ALL", sname)]
            for tname, y in targets.items():
                d = pd.concat([x.rename("x"), y.rename("y")], axis=1)
                ds, dh = d[sc].dropna(), d[ho].dropna()
                if len(ds) < 36 or len(dh) < 24:
                    continue
                b = np.polyfit(ds.x, ds.y, 1)[0]
                prod = (ds.x * ds.y)
                t_sc = nw_t((ds.x - ds.x.mean()) * (ds.y - ds.y.mean()) / ds.x.var())
                sgn = np.sign(b) or 1.0
                pos = np.sign(x * sgn)
                tr = pos * y - 0.0003 * pos.diff().abs().fillna(1)
                tests.append(dict(kind="time series", signal=sname, target=tname, t_sc=t_sc, mean_sc=b,
                                  t_ho_stat=nw_t(((dh.x - dh.x.mean()) * (dh.y - dh.y.mean()) / dh.x.var()).values * sgn),
                                  mean_ho=np.polyfit(dh.x, dh.y, 1)[0] * sgn, trade=tr, n_sc=len(ds)))
    T = pd.DataFrame(tests)
    T["p"] = 2 * (1 - norm.cdf(T.t_sc.abs()))
    o = np.argsort(T.p.values)
    m_ = len(T)
    ok = T.p.values[o] <= 0.10 * np.arange(1, m_ + 1) / m_
    k = np.max(np.where(ok)[0]) + 1 if ok.any() else 0
    T["bh"] = False
    T.loc[T.index[o[:k]], "bh"] = True
    T["surv"] = T.bh & (T.t_sc.abs() >= 2.5)
    rows = []
    for _, r in T.iterrows():
        tr = r.trade[ho].dropna()
        if len(tr) < 24:
            rows.append((np.nan, np.nan, np.nan, "too short", np.nan, np.nan))
            continue
        t = nw_t(tr.values)
        yrs = len(tr) / 12
        Sh, lo, hi = t / math.sqrt(yrs), (t - 1.645) / math.sqrt(yrs), (t + 1.645) / math.sqrt(yrs)
        vd = "REJECT" if hi < 0.5 else ("CONTINUE" if Sh >= 0.5 and lo > 0 else "UNDETERMINED")
        rows.append((Sh, lo, hi, vd, tr.mean() * 12, nw_t(r.trade[sc].dropna().values) / math.sqrt(max(r.trade[sc].notna().sum(), 1) / 12)))
    T[["sh_ho", "lo", "hi", "verdict", "ann_ho", "sh_sc"]] = pd.DataFrame(rows, index=T.index)
    T.drop(columns="trade").to_csv(os.path.join(OUT, "gap_loop1.csv"), index=False)
    f = lambda v: "n/a" if pd.isna(v) else f"{v:.2f}"
    L = ["# PREREG48 — Gap loop iteration 1", "", *[f"- {x}" for x in LOG], "",
         f"Tests: {len(T)} ({int((T.kind == 'cross-section').sum())} cross-sectional across 16 industry ETFs, {int((T.kind == 'time series').sum())} time-series). Screen 2007-2015; hold-out 2016-mid 2025.", "",
         f"## Survivors (10% FDR and |t| ≥ 2.5): {int(T.surv.sum())}", "",
         "| Kind | Signal | Target | Screen t | Hold-out t (same sign) | Trading Sharpe screen → hold-out (90% range) | Verdict |", "|---|---|---|---|---|---|---|"]
    for _, r in T[T.surv].sort_values("t_sc", key=abs, ascending=False).iterrows():
        L.append(f"| {r.kind} | {r.signal} | {r.target} | {r.t_sc:+.2f} | {f(r.t_ho_stat)} | {f(r.sh_sc)} → {f(r.sh_ho)} ({f(r.lo)} to {f(r.hi)}) | {r.verdict} |")
    L += ["", "## Strongest 15 on the screen (for the loop, survivors or not)", "",
          "| Kind | Signal | Target | Screen t | Hold-out t (same sign) | Hold-out trading Sharpe |", "|---|---|---|---|---|---|"]
    for _, r in T.reindex(T.t_sc.abs().sort_values(ascending=False).index).head(15).iterrows():
        L.append(f"| {r.kind} | {r.signal} | {r.target} | {r.t_sc:+.2f} | {f(r.t_ho_stat)} | {f(r.sh_ho)} |")
    L += ["", "## Hold-out only, all tests: how many keep the screen sign with hold-out t ≥ 2", "",
          f"- {int((T.t_ho_stat >= 2).sum())} of {len(T)} (≈ {0.023 * len(T):.1f} expected by chance)"]
    open(os.path.join(OUT, "gap_loop1.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
