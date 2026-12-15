"""PREREG43: human-drive strategies alone and on top of an S&P 500 total-return ISA proxy.
    python research/studies/human_drives.py
"""
import io
import math
import os
import sys

import numpy as np
import pandas as pd
import requests

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT, DATA = os.path.join(HERE, "out"), os.path.join(HERE, "data")
sys.path.insert(0, CODE)
from supplier_squeeze import french_inputs, ind_of, nw_t, verdict  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0"}
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


def yclose(tickers, start="1985-01-01"):
    import yfinance as yf
    px = yf.download(tickers, start=start, progress=False, auto_adjust=True)["Close"]
    return px if isinstance(px, pd.DataFrame) else px.to_frame(tickers if isinstance(tickers, str) else tickers[0])


def sharpe(x):
    x = pd.Series(x).dropna()
    return x.mean() / x.std() * math.sqrt(252) if len(x) > 20 and x.std() > 0 else np.nan


# ------------------------------------------------------------------ data
def base():
    px = yclose(["^SP500TR", "^IRX", "^VIX", "GC=F", "XRT", "SPY", "^GSPC"])
    rf = (px["^IRX"].ffill() / 100 / 252).shift(1)
    days = px["^SP500TR"].dropna().index
    rf = rf.reindex(days).ffill().fillna(0)
    r = px.reindex(days).pct_change(fill_method=None)
    return px.reindex(days), r, rf, days


def cape_series():
    try:
        t = pd.read_html(io.StringIO(requests.get("https://www.multpl.com/shiller-pe/table/by-month", headers=UA, timeout=60).text))[0]
        t.columns = ["date", "cape"]
        t["date"] = pd.to_datetime(t["date"], errors="coerce")
        t["cape"] = pd.to_numeric(t["cape"].astype(str).str.extract(r"([\d.]+)")[0], errors="coerce")
        s = t.dropna().set_index("date")["cape"].sort_index()
        note(f"CAPE: {len(s)} months, {s.index.min().date()} to {s.index.max().date()}, latest {s.iloc[-1]:.1f}")
        return s
    except Exception as e:  # noqa: BLE001
        note(f"CAPE from multpl failed ({type(e).__name__}); trying the Shiller data mirror on GitHub (datasets/s-and-p-500)")
    try:
        t = pd.read_csv("https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv")
        s = pd.to_numeric(t.set_index(pd.to_datetime(t["Date"]))["PE10"], errors="coerce").dropna().sort_index()
        s = s[s > 0]
        note(f"CAPE (Shiller mirror): {len(s)} months, {s.index.min().date()} to {s.index.max().date()}, latest {s.iloc[-1]:.1f}")
        return s
    except Exception as e:  # noqa: BLE001
        note(f"CAPE mirror failed: {e}")
        return None


def fred(series):
    import time
    for attempt in range(4):
        try:
            t = pd.read_csv(io.StringIO(requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}", headers=UA, timeout=180).text))
            t.columns = ["date", "v"]
            return pd.to_numeric(t.set_index(pd.to_datetime(t["date"]))["v"], errors="coerce").dropna()
        except Exception as e:  # noqa: BLE001
            note(f"FRED {series} attempt {attempt + 1} failed: {type(e).__name__}")
            time.sleep(30)
    return None


def monthly_weights_to_daily(w_month, days, lag_days=1):
    """Weights decided at month end apply from the (lag_days+1)-th trading day of the next month."""
    w = pd.Series(np.nan, index=days)
    for d, v in w_month.items():
        k = days.searchsorted(d, side="right") + lag_days
        if k < len(days):
            w.iloc[k] = v
    return w.ffill()


def alloc(w, r_asset, rf, cost_bps):
    w = w.reindex(r_asset.index).ffill().fillna(0)
    turn = w.diff().abs().fillna(0)
    return w * (r_asset - rf) - turn * cost_bps / 1e4  # excess return


# ------------------------------------------------------------------ H03 hidden Markov
def hmm_fit(x, starts=5, seed=0):
    import logging
    logging.getLogger("hmmlearn").setLevel(logging.ERROR)
    from hmmlearn.hmm import GaussianHMM
    best, ll = None, -np.inf
    for s in range(starts):
        m = GaussianHMM(n_components=2, covariance_type="diag", n_iter=300, random_state=seed + s)
        try:
            m.fit(x.reshape(-1, 1))
            v = m.score(x.reshape(-1, 1))
        except Exception:  # noqa: BLE001
            continue
        if v > ll:
            best, ll = m, v
    return best


def forward_filter(m, x):
    mu, var = m.means_.ravel(), np.array([c.ravel()[0] for c in m.covars_])
    A, p = m.transmat_, m.startprob_.copy()
    out = np.zeros((len(x), 2))
    for t, v in enumerate(x):
        p = p @ A if t else p
        lik = np.exp(-0.5 * (v - mu) ** 2 / var) / np.sqrt(2 * np.pi * var)
        p = p * lik
        p = p / p.sum() if p.sum() > 0 else np.array([0.5, 0.5])
        out[t] = p
    return out, int(np.argmin(var))


def h03(px, r, rf, days):
    wk = np.log(px["^SP500TR"].resample("W-FRI").last()).diff().dropna()
    sig = pd.Series(np.nan, index=wk.index)
    for Y in range(1995, wk.index.max().year + 1):
        train = wk[wk.index < f"{Y}-01-01"].values
        m = hmm_fit(train)
        if m is None:
            continue
        upto = wk[wk.index < f"{Y + 1}-01-01"]
        prob, calm = forward_filter(m, upto.values)
        sel = upto.index >= f"{Y}-01-01"
        sig.loc[upto.index[sel]] = (prob[sel, calm] >= 0.5).astype(float)
    w = pd.Series(np.nan, index=days)
    for d, v in sig.dropna().items():
        k = days.searchsorted(d, side="right") + 1
        if k < len(days):
            w.iloc[k] = v
    w = w.ffill()
    note(f"H03: equities held {w.mean():.0%} of days since 1995")
    # 10-month moving average comparison
    me = px["^GSPC"].resample("ME").last()
    sma = (me > me.rolling(10).mean()).astype(float)
    w_sma = monthly_weights_to_daily(sma, days)
    return alloc(w, r["^SP500TR"], rf, 2)["1995":], alloc(w_sma, r["^SP500TR"], rf, 2)["1995":]


# ------------------------------------------------------------------ stock-level books
def stock_books():
    S = os.path.join(DATA, "supplier")
    C = pd.read_parquet(os.path.join(S, "close.parquet")).astype("float64")
    C.index = pd.to_datetime(C.index)
    T = pd.read_csv(os.path.join(S, "tickers.csv.gz")).drop_duplicates("ticker").set_index("ticker")["cik"]
    sic = pd.read_csv(os.path.join(S, "sic.csv.gz"), index_col=0)["sic"]
    fac, ind, rng = french_inputs()
    days = C.index.intersection(fac.index)
    C, fac, ind = C.reindex(days), fac.reindex(days), ind.reindex(days)
    R = C.pct_change(fill_method=None).where(lambda x: x.abs() < 0.8)
    mkt, rfd = fac["Mkt-RF"], fac["RF"]
    idio = pd.DataFrame(index=days, columns=R.columns, dtype=float)
    months = pd.Series(days, index=days).groupby(days.to_period("M")).first().values
    for tk in R.columns:
        y = R[tk] - rfd
        ik = ind[ind_of(sic.get(T.get(tk)), rng)] - rfd
        X = pd.concat([mkt, ik], axis=1).values
        yv = y.values
        res = np.full(len(days), np.nan)
        for m0 in months:
            k = days.get_loc(m0)
            if k < 250:
                continue
            a, b_ = k - 250, k
            ok = ~np.isnan(yv[a:b_]) & ~np.isnan(X[a:b_]).any(1)
            if ok.sum() < 150:
                continue
            A = np.c_[np.ones(ok.sum()), X[a:b_][ok]]
            beta = np.linalg.lstsq(A, yv[a:b_][ok], rcond=None)[0]
            e = min(k + 23, len(days))
            nxt = days.searchsorted(m0) + 1
            seg = slice(k, e)
            res[seg] = yv[seg] - X[seg] @ beta[1:]
        idio[tk] = res
    idio = idio.astype(float)
    sd = idio.rolling(60, min_periods=40).std().shift(1)
    z = idio / sd
    ev = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["cik", "filed", "items"], dtype=str)
    ev["filed"] = pd.to_datetime(ev["filed"], errors="coerce")
    ev["cik"] = pd.to_numeric(ev["cik"], errors="coerce")
    tick_of = {int(c): t for t, c in T.items() if t in R.columns}
    ev = ev[ev.cik.isin(tick_of)]
    ev["tk"] = ev.cik.map(tick_of)
    ev["k"] = days.searchsorted(ev["filed"].values)
    it = ev["items"].fillna("")
    earn = np.zeros(idio.shape, bool)
    cols = {c: i for i, c in enumerate(idio.columns)}
    for k, tk in zip(ev.loc[it.str.contains(r"\b2\.02\b"), "k"], ev.loc[it.str.contains(r"\b2\.02\b"), "tk"]):
        for kk in (k, k + 1):
            if kk < len(days):
                earn[kk, cols[tk]] = True
    end8k = ev["filed"].max()
    note(f"Stock books: {R.shape[1]} stocks; 8-K table ends {end8k.date()}")
    Z, I = z.values, idio.values

    def run(select, sign_fn, label):
        pos = []
        for t in range(len(days) - 22):
            if days[t] > end8k:
                break
            for j in np.where(select(t))[0]:
                pos.append((t, j, sign_fn(Z[t, j])))
        book = np.zeros(len(days))
        cnt = np.zeros(len(days))
        for t, j, s in pos:
            seg = slice(t + 2, t + 22)
            v = s * np.nan_to_num(I[seg, j]) - (0.005 / 252 if s < 0 else 0)
            v[0] -= 0.002
            v[-1] -= 0.002
            book[seg] += v
            cnt[seg] += 1
        out = pd.Series(np.where(cnt > 0, book / np.maximum(cnt, 1), 0.0), index=days)
        note(f"{label}: {len(pos)} positions")
        return out[days >= pd.Timestamp("2009-01-01")][: end8k]

    shock = lambda t: (np.abs(np.nan_to_num(Z[t])) >= 3)
    drift = run(lambda t: shock(t) & earn[t], np.sign, "H12 drift book (follow earnings shocks)")
    flow = run(lambda t: shock(t) & ~earn[t], lambda v: -np.sign(v), "H12 flow book (fade non-earnings shocks)")
    # H08 contagion
    bad = ev[it.str.contains(r"\b(?:1\.03|2\.06|4\.02)\b")]
    sic3 = {tk: (int(sic.get(T.get(tk))) // 10 if pd.notna(sic.get(T.get(tk))) else None) for tk in idio.columns}
    sel = np.zeros(idio.shape, bool)
    n_ev = 0
    for k, tk in zip(bad["k"], bad["tk"]):
        if k >= len(days) or not (np.nan_to_num(I[k, cols[tk]]) <= -0.05):
            continue
        n_ev += 1
        for p, j in cols.items():
            if p != tk and sic3.get(p) is not None and sic3.get(p) == sic3.get(tk) and np.nan_to_num(I[k, j]) <= -0.015:
                sel[k, j] = True
    note(f"H08: {n_ev} bad-news events with a ≥5% idiosyncratic fall")
    cont = run(lambda t: sel[t], lambda v: 1.0, "H08 contagion fade (buy hit peers)")
    return drift, flow, cont


# ------------------------------------------------------------------ main
def main():
    px, r, rf, days = base()
    isa = (r["^SP500TR"] - rf).dropna()
    S, kind = {}, {}
    cape = cape_series()
    if cape is not None:
        cm = cape.resample("ME").last().dropna()
        pct = cm.expanding(120).apply(lambda s: (s[:-1] < s[-1]).mean() if len(s) > 1 else np.nan, raw=True).shift(1)
        w = monthly_weights_to_daily(1 - 0.75 * pct.dropna(), days)
        S["H01 CAPE allocation"], kind["H01 CAPE allocation"] = alloc(w, r["^SP500TR"], rf, 2), "portfolio"
    vix_me = px["^VIX"].resample("ME").last()
    lev = pd.Series(1.0, index=vix_me.index)
    hot = vix_me[vix_me >= 30].index
    for d in hot:
        lev[(lev.index > d) & (lev.index <= d + pd.DateOffset(months=12))] = 1.5
    wl = monthly_weights_to_daily(lev, days)
    h02 = alloc(wl, r["^SP500TR"], rf, 2) - (wl - 1).clip(lower=0) * 0.005 / 252
    S["H02 Panic overlay (vs ISA)"], kind["H02 Panic overlay (vs ISA)"] = (h02 - isa)["1990":], "overlay"
    note(f"H02: {len(hot)} month-ends with VIX ≥ 30")
    h3, sma = h03(px, r, rf, days)
    S["H03 Regime (hidden Markov)"], kind["H03 Regime (hidden Markov)"] = h3, "portfolio"
    S["10-month moving average (comparison)"], kind["10-month moving average (comparison)"] = sma, "portfolio"
    gm = px["GC=F"].resample("ME").last()
    gsig = (gm.shift(1) / gm.shift(12) - 1 > 0).astype(float)[gm.shift(12).notna()]
    S["H10 Gold trend"], kind["H10 Gold trend"] = alloc(monthly_weights_to_daily(gsig, days), r["GC=F"], rf, 3)["2001":], "portfolio"
    lux = yclose(["LVMUY", "HESAY", "CFRUY", "PPRUY", "TPR", "RL", "CPRI"], "2005-01-01").reindex(days)
    lr = lux.pct_change(fill_method=None).where(lambda x: x.abs() < 0.5).mean(axis=1)
    hp = fred("CSUSHPINSA")
    if hp is not None and lr.notna().sum() > 500:
        hpg = (hp / hp.shift(12) - 1).shift(2)
        spm = px["^GSPC"].resample("ME").last()
        ok = ((spm / spm.shift(12) - 1) > 0) & (hpg.reindex(spm.index, method="ffill") > 0)
        S["H09 Luxury when wealth rising"], kind["H09 Luxury when wealth rising"] = alloc(monthly_weights_to_daily(ok.astype(float), days), lr, rf, 5)[lr.first_valid_index():], "portfolio"
        S["Luxury basket held (comparison)"], kind["Luxury basket held (comparison)"] = (lr - rf)[lr.first_valid_index():].dropna(), "portfolio"
    xs = (r["XRT"] - r["SPY"]).dropna()
    on = pd.Series([(d.month == 11) or (d.month == 12 and d.day <= 24) for d in xs.index], index=xs.index)
    g = xs.where(on, 0.0)
    first = on & ~on.shift(1, fill_value=False)
    g[first] -= 0.0004
    S["H11 Gifting season (XRT − SPY)"], kind["H11 Gifting season (XRT − SPY)"] = g, "overlay"
    try:
        drift, flow, cont = stock_books()
        for k_, v in (("H12 Drift book (follow earnings shocks)", drift), ("H12 Flow book (fade non-earnings shocks)", flow), ("H08 Contagion fade", cont)):
            S[k_], kind[k_] = v, "overlay"
    except Exception as e:  # noqa: BLE001
        note(f"Stock-level books failed: {type(e).__name__}: {e}")

    rows = []
    stock = lambda n: n.startswith(("H12", "H08"))
    for n, s in S.items():
        s = s.dropna()
        if s.empty or s.abs().sum() == 0:
            continue
        cut = "2017-12-31" if stock(n) else "2012-12-31"
        ho_start = "2018-01-01" if stock(n) else "2013-01-01"
        sc, ho = s[:cut], s[ho_start:]
        b_sc, b_ho = isa.reindex(sc.index), isa.reindex(ho.index)
        if kind[n] == "portfolio":
            grid = np.round(np.arange(0, 1.01, 0.1), 2)
            mix = lambda w, a, b: (1 - w) * b + w * a
        else:
            grid = np.arange(0, 2.01, 0.25)
            mix = lambda w, a, b: b + w * a
        best = max(grid, key=lambda w: sharpe(mix(w, sc, b_sc))) if len(sc) > 250 else 0.0
        t = nw_t(ho.values) if len(ho) > 250 else np.nan
        yrs = len(ho) / 252
        Sv, lo, hi, vd = verdict(t, yrs) if len(ho) > 250 else (np.nan, np.nan, np.nan, "too short")
        rows.append(dict(strategy=n, kind=kind[n], start=s.index.min().year, sh_screen=sharpe(sc), sh_ho=sharpe(ho), lo=lo, hi=hi, verdict=vd,
                         corr=np.corrcoef(ho.values, b_ho.fillna(0).values)[0, 1] if len(ho) > 250 else np.nan,
                         w=best, isa_ho=sharpe(b_ho), blend_ho=sharpe(mix(best, ho, b_ho)), ann=ho.mean() * 252))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, "human_drives.csv"), index=False)
    f = lambda v, p=2: "n/a" if pd.isna(v) else f"{v:.{p}f}"
    L = ["# PREREG43 — Human-drive strategies vs an ISA proxy (S&P 500 total return)", "", *[f"- {x}" for x in LOG], "",
         "## The bar", "",
         f"ISA proxy Sharpe (excess of T-bills): 1988-2026 {f(sharpe(isa))}; 2013- {f(sharpe(isa['2013':]))}; 2018- {f(sharpe(isa['2018':]))}; 2023- {f(sharpe(isa['2023':]))}.", "",
         "## Results (hold-out: 2013- for index strategies, 2018 to mid-2025 for stock books)", "",
         "| Strategy | Type | Screen Sharpe | Hold-out Sharpe (90% range) | Hold-out annual (excess) | Correlation with ISA | Weight chosen on screen | ISA alone, same days | ISA + strategy | Verdict |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for _, x in R.iterrows():
        L.append(f"| {x.strategy} | {x.kind} | {f(x.sh_screen)} | {f(x.sh_ho)} ({f(x.lo)} to {f(x.hi)}) | {x.ann:+.1%} | {f(x["corr"])} | {x.w:g} | {f(x.isa_ho)} | {f(x.blend_ho)} | {x.verdict} |")
    L += ["", "Overlay rows show the overlay's own return (a self-financing book) and ISA + k × book. Portfolio rows show (1 − w) × ISA + w × strategy.", "",
          "## Decision", ""]
    for _, x in R.iterrows():
        beats = not pd.isna(x.lo) and x.lo > 1.3
        improves = x.w > 0 and not pd.isna(x.blend_ho) and x.blend_ho - x.isa_ho >= 0.10
        L.append(f"- {x.strategy}: beats the 1.3 bar alone: {'YES' if beats else 'no'}; improves the ISA: {'YES' if improves else 'no'} ({f(x.blend_ho - x.isa_ho)} Sharpe)")
    # descriptive: the window of Harry's ISA figure (December 2024 onward); not a decision
    W0 = "2024-12-01"
    prox = yclose(["^SP500TR", "SPY", "VWRL.L", "ISF.L", "GBPUSD=X", "^IRX"], "2024-01-01")
    gbp = prox["GBPUSD=X"].ffill()
    rf_w = rf[W0:]
    def rng90(x):
        x = pd.Series(x).dropna()
        yrs = len(x) / 252
        sh = sharpe(x)
        return sh, sh - 1.645 / math.sqrt(yrs), sh + 1.645 / math.sqrt(yrs), yrs
    rows_w = []
    for lab, ser in (("S&P 500 total return (USD)", prox["^SP500TR"].pct_change(fill_method=None) - rf.reindex(prox.index).ffill()),
                     ("S&P 500 (SPY) in GBP", (prox["SPY"] / gbp).pct_change(fill_method=None) - rf.reindex(prox.index).ffill()),
                     ("FTSE All-World (VWRL, GBP)", prox["VWRL.L"].pct_change(fill_method=None) - rf.reindex(prox.index).ffill()),
                     ("FTSE 100 (ISF, GBP)", prox["ISF.L"].pct_change(fill_method=None) - rf.reindex(prox.index).ffill())):
        rows_w.append((lab, *rng90(ser[W0:].where(lambda v: v.abs() < 0.2))))
    for n, s_ in S.items():
        s_ = s_.dropna()[W0:]
        if len(s_) > 120 and s_.abs().sum() > 0:
            rows_w.append((n, *rng90(s_)))
    L += ["", "## Since December 2024 (the ISA's window; descriptive only)", "",
          "UK funds use USD T-bills as the cash rate here, for comparability. A 2-year Sharpe has a 90% range of about ±1.2.", "",
          "| Series | Sharpe | 90% range | Years |", "|---|---|---|---|"]
    for lab, sh, lo, hi, yrs in rows_w:
        L.append(f"| {lab} | {f(sh)} | {f(lo)} to {f(hi)} | {yrs:.1f} |")
    open(os.path.join(OUT, "human_drives.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
