"""PREREG47: cross-domain conjunction engine — 45 conditions in 6 domains, every single/pair/triple across domains.
    python research/studies/conjunction_engine.py
"""
import io
import itertools
import math
import os
import sys
import zipfile

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT, DATA = os.path.join(HERE, "out"), os.path.join(HERE, "data")
SUP = os.path.join(DATA, "supplier")
sys.path.insert(0, CODE)
MONTHS = pd.date_range("2008-01-31", "2023-12-31", freq="ME")
LIVE0, SCREEN_END, HOLD0, LIVE1 = "2009-01-31", "2016-12-31", "2017-01-31", "2023-11-30"
ADVERSE = ["1.02", "1.03", "2.04", "2.05", "2.06", "3.01", "4.01", "4.02"]
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


# ------------------------------------------------------------------ prices
def prices():
    from huggingface_hub import hf_hub_download
    p = hf_hub_download("Zihan1004/FNSPID", "Stock_price/full_history.zip", repo_type="dataset")
    z = zipfile.ZipFile(p)
    names = [n for n in z.namelist() if n.startswith("full_history/") and n.endswith(".csv")]
    T = pd.read_csv(os.path.join(SUP, "tickers.csv.gz"))
    t2c = dict(zip(T.ticker.astype(str).str.upper(), T.cik))
    out = {k: {} for k in ("R", "mom", "r1", "vol", "nlow", "nhigh", "vshock", "px")}
    nlen = {}
    for n in names:
        tk = os.path.basename(n)[:-4].upper()
        cik = t2c.get(tk)
        if cik is None:
            continue
        try:
            d = pd.read_csv(io.BytesIO(z.read(n)), usecols=["date", "volume", "close", "adj close"])
        except Exception:  # noqa: BLE001
            continue
        d["date"] = pd.to_datetime(d["date"], errors="coerce")
        d = d.dropna(subset=["date"]).sort_values("date").drop_duplicates("date").set_index("date")
        d = d[d.index >= "2006-01-01"]
        if len(d) < 300:
            continue
        if cik in nlen and nlen[cik] >= len(d):
            continue
        nlen[cik] = len(d)
        adj, cl, vo = d["adj close"].astype(float), d["close"].astype(float), d["volume"].astype(float)
        me = adj.resample("ME").last().reindex(MONTHS)
        rm = me.pct_change(fill_method=None)
        dr = adj.pct_change(fill_method=None)
        out["R"][cik] = rm.shift(-1)
        out["mom"][cik] = me.shift(1) / me.shift(12) - 1
        out["r1"][cik] = rm
        out["vol"][cik] = dr.rolling(60, min_periods=40).std().resample("ME").last().reindex(MONTHS)
        lo = cl.rolling(252, min_periods=200).min().resample("ME").last().reindex(MONTHS)
        hi = cl.rolling(252, min_periods=200).max().resample("ME").last().reindex(MONTHS)
        c_me = cl.resample("ME").last().reindex(MONTHS)
        out["nlow"][cik] = c_me <= 1.05 * lo
        out["nhigh"][cik] = c_me >= 0.95 * hi
        v21 = vo.rolling(21, min_periods=15).mean()
        v252 = vo.rolling(252, min_periods=200).mean().shift(21)
        out["vshock"][cik] = ((v21 / v252) >= 2).resample("ME").last().reindex(MONTHS)
        out["px"][cik] = c_me
    P = {k: pd.DataFrame(v) for k, v in out.items()}
    note(f"Price panel: {P['R'].shape[1]:,} firms with CIKs (of {len(names):,} FNSPID tickers)")
    return P


# ------------------------------------------------------------------ helpers
def cover(cik, dates, days, months=MONTHS):
    """(month index, cik) pairs for month-ends m with event date d <= m < d + days."""
    d = pd.to_datetime(pd.Series(dates)).values.astype("datetime64[ns]")
    m = months.values.astype("datetime64[ns]")
    a = np.searchsorted(m, d, side="left")
    b = np.searchsorted(m, d + np.timedelta64(int(days), "D"), side="left")
    n = np.maximum(b - a, 0)
    k = np.repeat(a, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
    return k, np.repeat(np.asarray(cik), n)


def to_mask(rows, ciks):
    k, c = rows
    j = pd.Series(np.arange(len(ciks)), index=ciks).reindex(c).values
    ok = ~np.isnan(j)
    M = np.zeros((len(MONTHS), len(ciks)), bool)
    M[k[ok], j[ok].astype(int)] = True
    return M


def xdec(df, val, by, q):
    """Within-group quantile flag."""
    r = df.groupby(by)[val].rank(pct=True)
    return r >= q if q > 0.5 else r <= q


# ------------------------------------------------------------------ conditions
def build(P):
    ciks = np.array(P["R"].columns)
    C = {}
    nan_false = lambda df: df.reindex(index=MONTHS, columns=ciks).fillna(False).astype(bool).values
    rk = lambda df: df.rank(axis=1, pct=True)
    C["P mom top decile"] = (rk(P["mom"]) >= 0.9).values
    C["P mom bottom decile"] = (rk(P["mom"]) <= 0.1).values
    C["P 1m return top decile"] = (rk(P["r1"]) >= 0.9).values
    C["P 1m return bottom decile"] = (rk(P["r1"]) <= 0.1).values
    C["P volatility top decile"] = (rk(P["vol"]) >= 0.9).values
    C["P near 52w low"] = nan_false(P["nlow"])
    C["P near 52w high"] = nan_false(P["nhigh"])
    C["P volume shock"] = nan_false(P["vshock"])
    C["P price under $5"] = (P["px"] < 5).values

    # events
    e = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["cik", "filed", "items", "cfo_leaving"], dtype=str)
    e["filed"] = pd.to_datetime(e["filed"], errors="coerce")
    e["cik"] = pd.to_numeric(e["cik"], errors="coerce")
    e = e.dropna(subset=["filed", "cik"])
    e = e[e.filed >= "2006-01-01"]
    it = e["items"].fillna("")
    has = lambda codes: it.str.contains(r"\b(?:" + "|".join(c.replace(".", r"\.") for c in codes) + r")\b")
    adv = has(ADVERSE) | (e.cfo_leaving == "True")
    E = lambda m, d=90: to_mask(cover(e.loc[m, "cik"].values, e.loc[m, "filed"].values, d), ciks)
    C["E any adverse 90d"] = E(adv)
    C["E restatement or auditor change"] = E(has(["4.01", "4.02"]))
    C["E debt acceleration or delisting notice"] = E(has(["2.04", "3.01"]))
    C["E impairment or restructuring"] = E(has(["2.05", "2.06"]))
    C["E CFO left"] = E(e.cfo_leaving == "True")
    C["E new debt obligation"] = E(has(["2.03"]))
    C["E material agreement entered"] = E(has(["1.01"]))
    C["E results in last 30d"] = E(has(["2.02"]), 30)
    a = e[adv].sort_values(["cik", "filed"])
    prev = a.groupby("cik")["filed"].shift(1)
    onset = (prev.isna()) | ((a["filed"] - prev).dt.days > 730)
    casc = (a["filed"] - prev).dt.days.between(1, 34)
    C["E first adverse in 2 years"] = to_mask(cover(a.loc[onset, "cik"].values, a.loc[onset, "filed"].values, 90), ciks)
    C["E cascade active"] = to_mask(cover(a.loc[casc, "cik"].values, a.loc[casc, "filed"].values, 34), ciks)

    # language
    import cfo_style as cs
    D = pd.read_csv(os.path.join(DATA, "cfo", "filings_features.csv.gz"))
    D = D.sort_values("words", ascending=False).drop_duplicates(["cik", "year"])
    kk = D["cfo_raw"].map(cs.rekey)
    D["cfo_key"] = kk.map(lambda x: x[0])
    D = cs.adjust(D, cs.STYLE + cs.CONCERN).sort_values(["cik", "year"])
    D = D.dropna(subset=["words"])
    g = D.groupby("cik")
    D["d_concern"] = D["concern_index_a"] - g["concern_index_a"].shift(1)
    D["new_cfo"] = (D["cfo_key"].notna() & g["cfo_key"].shift(1).notna() & (D["cfo_key"] != g["cfo_key"].shift(1)))
    k_ = D.dropna(subset=["cfo_key"])
    prior = k_.groupby("cfo_key")["wps_a"].transform(lambda s: s.expanding().mean().shift(1))
    cntp = k_.groupby("cfo_key")["wps_a"].transform(lambda s: s.expanding().count().shift(1))
    D.loc[k_.index, "wps_D"] = (k_["wps_a"] - prior).where(cntp >= 2)
    D["g_words"] = D["words"] / g["words"].shift(1) - 1

    def lang(flag):
        sub = D[flag.fillna(False).astype(bool)]
        start = pd.to_datetime((sub.year.astype(int) + 1).astype(str) + "-01-01")
        return to_mask(cover(sub.cik.values, start.values, 365), ciks)
    C["T concern top fifth"] = lang(xdec(D, "concern_index_a", "year", 0.8))
    C["T concern rising (top fifth)"] = lang(xdec(D, "d_concern", "year", 0.8))
    C["T concern falling (bottom fifth)"] = lang(xdec(D, "d_concern", "year", 0.2))
    C["T sentences longer than CFO norm"] = lang(xdec(D, "wps_D", "year", 0.8))
    C["T new CFO"] = lang(D["new_cfo"])
    C["T uncertainty words top fifth"] = lang(xdec(D, "unc_a", "year", 0.8))
    C["T first-person words top fifth"] = lang(xdec(D, "first_a", "year", 0.8))
    C["T MD&A length growth top fifth"] = lang(xdec(D, "g_words", "year", 0.8))

    # accounts
    from supplier_squeeze import excess, yoy
    F = pd.read_csv(os.path.join(SUP, "fund_q.csv.gz"), parse_dates=["period_end"])
    for c in ("acc_p", "acc_r"):
        F[c] = pd.to_datetime(F[c], utc=True, errors="coerce")
    F["acc"] = F[["acc_p", "acc_r"]].min(axis=1).dt.tz_convert("America/New_York").dt.tz_localize(None)
    sic = pd.read_csv(os.path.join(SUP, "sic.csv.gz"), index_col=0)["sic"]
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
    F["cq"] = F["period_end"].dt.to_period("Q")
    F = F.dropna(subset=["acc"])

    def acct(flag):
        sub = F[flag.fillna(False).astype(bool)]
        return to_mask(cover(sub.cik.values, sub.acc.values, 120), ciks), sub
    C["A payables days up (top decile)"], _ = acct(xdec(F, "x_dpo", "cq", 0.9))
    C["A payables days down (bottom decile)"], _ = acct(xdec(F, "x_dpo", "cq", 0.1))
    C["A receivables days up (top decile)"], _ = acct(xdec(F, "x_dso", "cq", 0.9))
    C["A revenue growth top decile"], _ = acct(xdec(F, "x_rev", "cq", 0.9))
    C["A revenue growth bottom decile"], _ = acct(xdec(F, "x_rev", "cq", 0.1))
    C["A cost cut (bottom decile)"], cut = acct(xdec(F, "x_cogs", "cq", 0.1))
    C["A revenue and receivables both up"], _ = acct(xdec(F, "x_rev", "cq", 0.67) & xdec(F, "x_dso", "cq", 0.67))

    # network
    L = pd.read_csv(os.path.join(SUP, "links.csv.gz"), parse_dates=["known"])
    idx = {c: j for j, c in enumerate(ciks)}
    evE1 = to_mask(cover(e.loc[adv, "cik"].values, e.loc[adv, "filed"].values, 90), np.array(sorted(set(e.cik))))
    all_c = np.array(sorted(set(e.cik)))
    aidx = {c: j for j, c in enumerate(all_c)}
    cutm = to_mask(cover(cut.cik.values, cut.acc.values, 120), all_c)
    N1 = np.zeros((len(MONTHS), len(ciks)), bool)
    N2 = np.zeros_like(N1)
    N3 = np.zeros_like(N1)
    for s_, c_, kn in zip(L.supplier, L.customer, L.known):
        k0 = np.searchsorted(MONTHS.values, np.datetime64(kn))
        k1 = np.searchsorted(MONTHS.values, np.datetime64(kn + pd.DateOffset(months=15)))
        if s_ in idx and c_ in aidx:
            N1[k0:k1, idx[s_]] |= evE1[k0:k1, aidx[c_]]
            N2[k0:k1, idx[s_]] |= cutm[k0:k1, aidx[c_]]
        if c_ in idx and s_ in aidx:
            N3[k0:k1, idx[c_]] |= evE1[k0:k1, aidx[s_]]
    C["N customer had adverse event"], C["N customer cut purchases"], C["N supplier had adverse event"] = N1, N2, N3
    s2 = pd.to_numeric(pd.Series(all_c).map(sic), errors="coerce") // 100
    rate = pd.DataFrame(evE1, columns=all_c).T.groupby(s2.values).mean().T  # months x sic2
    hot = rate.ge(rate.quantile(0.9)) & (rate > 0)
    firm_s2 = pd.to_numeric(pd.Series(ciks).map(sic), errors="coerce") // 100
    N4 = np.zeros_like(N1)
    for j, v in enumerate(firm_s2):
        if pd.notna(v) and v in hot.columns:
            N4[:, j] = hot[v].values
    C["N industry stress (top decile of months)"] = N4
    bad = has(["4.02", "1.03"])
    peer = to_mask(cover(e.loc[bad, "cik"].values, e.loc[bad, "filed"].values, 30), all_c)
    pc = pd.DataFrame(peer, columns=all_c).T.groupby(s2.values).sum().T
    own = pd.DataFrame(peer, columns=all_c)
    N5 = np.zeros_like(N1)
    for j, (c, v) in enumerate(zip(ciks, firm_s2)):
        if pd.notna(v) and v in pc.columns:
            mine = own[c].values if c in own.columns else 0
            N5[:, j] = (pc[v].values - mine) > 0
    C["N industry peer restatement or bankruptcy"] = N5

    # macro and calendar
    import yfinance as yf
    mk = yf.download(["^VIX", "^GSPC", "^TNX", "^IRX", "HYG"], start="2006-01-01", progress=False, auto_adjust=True)["Close"].resample("ME").last().reindex(MONTHS)
    bc = lambda v: np.repeat(np.asarray(v, bool)[:, None], len(ciks), axis=1)
    C["M VIX above 25"] = bc(mk["^VIX"] > 25)
    C["M S&P down over 12 months"] = bc(mk["^GSPC"] / mk["^GSPC"].shift(12) < 1)
    C["M yield curve inverted"] = bc(mk["^TNX"] < mk["^IRX"])
    C["M January"] = bc(MONTHS.month == 12)  # formed at December month-end, held through January
    C["M results season next"] = bc(np.isin(MONTHS.month, [12, 3, 6, 9]))
    C["M credit stress"] = bc(mk["HYG"] / mk["HYG"].shift(3) - 1 < -0.03)
    for k, v in C.items():
        note(f"condition {k}: {v[(MONTHS >= LIVE0) & (MONTHS <= LIVE1)].mean():.2%} of firm-months")
    return ciks, C


# ------------------------------------------------------------------ engine
def nw_t(x, lags=3):
    x = np.asarray(x, float)
    n = len(x)
    d = x - x.mean()
    v = d @ d / n
    for l in range(1, lags + 1):
        v += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / math.sqrt(max(v, 1e-20) / n)


def run(R, C, names, rules, sc_rows, ho_rows):
    valid = ~np.isnan(R)
    R0 = np.nan_to_num(R)
    out = []
    for rule in rules:
        m = valid.copy()
        for i in rule:
            m &= C[names[i]]
        cnt = m.sum(1)
        act = cnt >= 5
        s = np.where(act, (m * R0).sum(1) / np.maximum(cnt, 1), 0.0)
        ov = np.r_[0, (m[1:] & m[:-1]).sum(1)] / np.maximum(cnt, 1)
        turn = np.where(act, 1 - ov, 0.0)
        a_sc, a_ho = act[sc_rows].sum(), act[ho_rows].sum()
        if a_sc < 36 or a_ho < 24:
            continue
        d = 1.0 if s[sc_rows][act[sc_rows]].mean() > 0 else -1.0
        net = np.where(act, d * s - 2 * 0.003 * turn - (0.03 / 12 if d < 0 else 0), 0.0)
        out.append((rule, d, a_sc, a_ho, nw_t(net[sc_rows]), net[sc_rows].mean() * 12, nw_t(net[ho_rows]), net[ho_rows].mean() * 12,
                    np.nanmean(cnt[act])))
    return out


def bh(p, q=0.10):
    p = np.asarray(p)
    o = np.argsort(p)
    m = len(p)
    ok = p[o] <= q * np.arange(1, m + 1) / m
    k = np.max(np.where(ok)[0]) + 1 if ok.any() else 0
    keep = np.zeros(m, bool)
    keep[o[:k]] = True
    return keep


def main():
    from scipy.stats import norm, spearmanr
    P = prices()
    ciks, C = build(P)
    R = P["R"].reindex(index=MONTHS, columns=ciks).values.astype(float)
    R = np.clip(R, -0.9, 3.0)
    R = R - np.nanmean(R, axis=1, keepdims=True)
    live = (MONTHS >= LIVE0) & (MONTHS <= LIVE1)
    R[~live] = np.nan
    names = list(C)
    dom = [n.split()[0] for n in names]
    rules = [(i,) for i in range(len(names))]
    rules += [(i, j) for i, j in itertools.combinations(range(len(names)), 2) if dom[i] != dom[j]]
    rules += [(i, j, k) for i, j, k in itertools.combinations(range(len(names)), 3) if len({dom[i], dom[j], dom[k]}) == 3]
    note(f"Rules: {len(rules):,}")
    sc_rows = np.where((MONTHS >= "2010-01-31") & (MONTHS <= SCREEN_END))[0]
    ho_rows = np.where((MONTHS >= HOLD0) & (MONTHS <= LIVE1))[0]
    res = run(R, C, names, rules, sc_rows, ho_rows)
    rng = np.random.default_rng(47)
    Rn = R.copy()
    for k in range(Rn.shape[0]):
        row = Rn[k]
        ok = ~np.isnan(row)
        row[ok] = rng.permutation(row[ok])
    null = run(Rn, C, names, rules, sc_rows, ho_rows)

    def frame(rs):
        D = pd.DataFrame(rs, columns=["rule", "dir", "act_sc", "act_ho", "t_sc", "ann_sc", "t_ho", "ann_ho", "avg_names"])
        D["p"] = 2 * (1 - norm.cdf(D.t_sc.abs()))
        D["surv"] = bh(D.p.values) & (D.t_sc.abs() >= 3)
        yrs = len(ho_rows) / 12
        D["sh_ho"] = D.t_ho / math.sqrt(yrs)
        D["lo"], D["hi"] = (D.t_ho - 1.645) / math.sqrt(yrs), (D.t_ho + 1.645) / math.sqrt(yrs)
        D["verdict"] = np.where(D.hi < 0.5, "REJECT", np.where((D.sh_ho >= 0.5) & (D.lo > 0), "CONTINUE", "UNDETERMINED"))
        D["label"] = D.rule.map(lambda r: " + ".join(names[i] for i in r))
        D["n"] = D.rule.map(len)
        return D
    D, Dn = frame(res), frame(null)
    D.drop(columns="rule").to_csv(os.path.join(OUT, "conjunction_results.csv.gz"), index=False)
    S = D[D.surv]
    q = D.t_sc.rank(pct=True)
    f = lambda v: "n/a" if pd.isna(v) else f"{v:.2f}"
    L = ["# PREREG47 — Cross-domain conjunction engine", "", *[f"- {x}" for x in LOG[-60:]], "",
         f"Eligible rules: {len(D):,} (singles {int((D.n == 1).sum())}, pairs {int((D.n == 2).sum()):,}, triples {int((D.n == 3).sum()):,}). Screen 2010-2016, hold-out 2017-2023. Net of 30 bps each way and 3%/yr borrow on shorts.", "",
         "## Luck control", "",
         f"- Survivors (10% FDR and |t| ≥ 3): **{len(S):,}**; on shuffled outcomes (empirical null): {int(Dn.surv.sum()):,}",
         f"- Screen |t| ≥ 3: {int((D.t_sc.abs() >= 3).sum()):,} real vs {int((Dn.t_sc.abs() >= 3).sum()):,} on shuffled outcomes", "",
         "## Persistence", "",
         f"- Rank correlation of screen and hold-out net returns (signed by screen direction): {spearmanr(D.ann_sc, D.ann_ho).correlation:.2f}",
         f"- Mean hold-out Sharpe: survivors {f(S.sh_ho.mean())}; top 1% by screen t {f(D[q >= 0.99].sh_ho.mean())}; top 10% {f(D[q >= 0.9].sh_ho.mean())}; all {f(D.sh_ho.mean())}",
         f"- Survivors keeping their sign on the hold-out: {(S.ann_ho > 0).mean():.0%}; verdicts {S.verdict.value_counts().to_dict()}", "",
         "## Survivors that are CONTINUE on the hold-out", "",
         "| Rule | Direction | Names per month | Screen t (annual) | Hold-out Sharpe (90% range), annual |", "|---|---|---|---|---|"]
    for _, x in S[S.verdict == "CONTINUE"].sort_values("sh_ho", ascending=False).head(40).iterrows():
        L.append(f"| {x.label} | {'long' if x.dir > 0 else 'short'} | {x.avg_names:.0f} | {x.t_sc:.1f} ({x.ann_sc:+.1%}) | {x.sh_ho:.2f} ({x.lo:.2f} to {x.hi:.2f}), {x.ann_ho:+.1%} |")
    L += ["", "## Which domains the survivors come from", ""]
    dcount = {}
    for _, x in S.iterrows():
        key = " + ".join(sorted({names[i].split()[0] for i in x.rule}))
        a_, b_ = dcount.get(key, (0, 0))
        dcount[key] = (a_ + 1, b_ + (x.verdict == "CONTINUE"))
    for k, (a_, b_) in sorted(dcount.items(), key=lambda kv: -kv[1][0])[:20]:
        L.append(f"- {k}: {a_} survivors, {b_} CONTINUE")
    L += ["", "## Bars", "",
          f"- Novel edge (CONTINUE, not a single price condition): {int(((S.verdict == 'CONTINUE') & ~((S.n == 1) & S.label.str.startswith('P'))).sum())}",
          f"- Hold-out 90% lower bound above 1.3: {int((S.lo > 1.3).sum())}"]
    open(os.path.join(OUT, "conjunction_engine.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
