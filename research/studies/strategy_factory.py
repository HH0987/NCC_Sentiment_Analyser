"""PREREG45: generate and test 10,000 strategies from a fixed grammar, with multiple-testing control and a hold-out.
    python research/studies/strategy_factory.py
"""
import itertools
import math
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
N_TOTAL, SEED = 10000, 45
ETFS = ["SPY", "QQQ", "IWM", "DIA", "EFA", "EEM", "EWJ", "EWG", "EWU", "EWZ", "FXI", "EWA", "EWC", "EWH", "EWY", "EWT",
        "TLT", "IEF", "SHY", "LQD", "HYG", "TIP", "GLD", "SLV", "USO", "UNG", "DBA", "DBC", "UUP", "FXE", "FXY",
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "VNQ"]
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
EQ_ETF = ETFS[:16]
PERIODS = {"ff": ("1963-07-01", "2004-12-31", "2005-01-01"), "etf": ("1990-01-01", "2014-12-31", "2015-01-01")}
COST = {"ff": 5e-4, "etf": 3e-4}
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


# ------------------------------------------------------------------ data
class Source:
    def __init__(self, name, days, rx, px, rf, vix, opn=None, cls=None, vol=None):
        self.name, self.days, self.rx, self.px, self.rf, self.vix = name, days, rx, px, rf, vix
        self.opn, self.cls, self.vol = opn, cls, vol
        self.assets = list(rx.columns)


def load():
    from event_diary import french_daily
    import yfinance as yf
    f5 = french_daily("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip")
    mom = french_daily("F-F_Momentum_Factor_daily_CSV.zip").iloc[:, 0].rename("Mom")
    st = french_daily("F-F_ST_Reversal_Factor_daily_CSV.zip").iloc[:, 0].rename("ST_Rev")
    lt = french_daily("F-F_LT_Reversal_Factor_daily_CSV.zip").iloc[:, 0].rename("LT_Rev")
    ind = french_daily("49_Industry_Portfolios_Daily_CSV.zip").add_prefix("ind_")
    sbm = french_daily("25_Portfolios_5x5_Daily_CSV.zip").add_prefix("sbm_")
    days = f5.index[f5.index >= "1963-07-01"]
    rf = f5["RF"].reindex(days).fillna(0)
    fac = pd.concat([f5[["Mkt-RF", "SMB", "HML", "RMW", "CMA"]], mom, st, lt], axis=1).reindex(days)
    port = pd.concat([ind, sbm], axis=1).reindex(days)
    rx_ff = pd.concat([port.sub(rf, axis=0), fac], axis=1)
    tot = pd.concat([port, fac], axis=1)
    px_ff = (1 + tot.fillna(0)).cumprod().where(tot.notna().cumsum() > 0)
    raw = yf.download(ETFS + ["^VIX", "^IRX"], start="1990-01-01", progress=False, auto_adjust=True)
    C, O, V = raw["Close"], raw["Open"], raw["Volume"]
    edays = C["SPY"].dropna().index
    C, O, V = C.reindex(edays), O.reindex(edays), V.reindex(edays)
    vix = C["^VIX"].ffill()
    erf = (C["^IRX"].ffill() / 100 / 252).shift(1).fillna(0)
    E = C[ETFS]
    rx_e = E.pct_change(fill_method=None).where(lambda x: x.abs() < 0.5).sub(erf, axis=0)
    vix_ff = vix.reindex(days)
    ff = Source("ff", days, rx_ff, px_ff, rf, vix_ff)
    etf = Source("etf", edays, rx_e, E, erf, vix, O[ETFS], E, V[ETFS])
    note(f"Portfolio source: {len(days):,} days, {rx_ff.shape[1]} series. ETF source: {len(edays):,} days, {rx_e.shape[1]} ETFs.")
    return {"ff": ff, "etf": etf}


# ------------------------------------------------------------------ helpers
def hold_events(ev, H):
    if H <= 1:
        return np.nan_to_num(np.asarray(ev, float))
    s = pd.Series(np.where(ev == 0, np.nan, ev))
    return s.ffill(limit=H - 1).fillna(0).values


def rebalance(pos, k):
    if k <= 1:
        return pos
    s = pd.Series(pos)
    s[np.arange(len(s)) % k != 0] = np.nan
    return s.ffill().fillna(0).values


def single(rx, pos, cost):
    pos = np.nan_to_num(pos)
    d = np.abs(np.diff(np.r_[0.0, pos]))
    r = np.zeros(len(pos))
    r[1:] = pos[:-1] * np.nan_to_num(rx[1:]) - cost * d[:-1]
    r[np.isnan(rx)] = 0
    return r


def nw_t(x, lags=5):
    n = len(x)
    if n < 50:
        return np.nan
    d = x - x.mean()
    v = d @ d / n
    for l in range(1, lags + 1):
        v += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / math.sqrt(max(v, 1e-20) / n)


# ------------------------------------------------------------------ families
def f1(S, a, L, skip, mode, k):
    sp = S.px[a].reset_index(drop=True)
    m = (sp.shift(skip) / sp.shift(skip + L) - 1).values
    pos = np.sign(m) if mode == "ls" else (m > 0).astype(float)
    return single(S.rx[a].values, rebalance(np.nan_to_num(pos), k), COST[S.name])


def f2(S, a, fast, slow, mode):
    sp = S.px[a]
    d = (sp.rolling(fast).mean() - sp.rolling(slow).mean()).values
    pos = np.sign(d) if mode == "ls" else (d > 0).astype(float)
    return single(S.rx[a].values, np.nan_to_num(pos), COST[S.name])


def f3(S, a, L, e, H):
    lp = np.log(S.px[a])
    z = ((lp - lp.rolling(L).mean()) / lp.rolling(L).std()).values
    ev = np.where(z > e, -1.0, np.where(z < -e, 1.0, 0.0))
    return single(S.rx[a].values, hold_events(ev, H), COST[S.name])


def f4(S, a, N, H):
    sp = S.px[a]
    hi, lo = sp.shift(1).rolling(N).max().values, sp.shift(1).rolling(N).min().values
    p = sp.values
    ev = np.where(p >= hi, 1.0, np.where(p <= lo, -1.0, 0.0))
    return single(S.rx[a].values, hold_events(ev, H), COST[S.name])


def universe(S, u):
    cols = S.assets
    return {"ind49": [c for c in cols if c.startswith("ind_")], "sbm25": [c for c in cols if c.startswith("sbm_")],
            "sectors": SECTORS, "eq_etf": EQ_ETF, "all_etf": ETFS}[u]


def f5(S, u, L, skip, q, direction, H):
    cols = universe(S, u)
    P = S.px[cols]
    score = (P.shift(skip) / P.shift(skip + L) - 1).values
    R = S.rx[cols].values
    n, m = R.shape
    W = np.zeros((n, m))
    cur = np.zeros(m)
    for t in range(n):
        if t % H == 0:
            sc = score[t]
            ok = ~np.isnan(sc)
            cur = np.zeros(m)
            if ok.sum() >= 5:
                k = max(1, int(round(q * ok.sum())))
                idx = np.where(ok)[0][np.argsort(sc[ok])]
                lo_, hi_ = idx[:k], idx[-k:]
                sgn = 1 if direction == "mom" else -1
                cur[hi_] += sgn / k
                cur[lo_] -= sgn / k
        W[t] = cur
    r = np.zeros(n)
    r[1:] = np.nansum(W[:-1] * np.nan_to_num(R[1:]), axis=1)
    turn = np.abs(np.diff(np.vstack([np.zeros(m), W]), axis=0)).sum(1)
    r[1:] -= COST[S.name] * turn[:-1]
    return r


def calendar_mask(days, kind, arg):
    s = pd.Series(np.arange(len(days)), index=days)
    ym = days.to_period("M")
    pos = s.groupby(ym).cumcount().values
    size = s.groupby(ym).transform("size").values
    if kind == "weekday":
        return days.dayofweek == arg
    if kind == "tom":
        k, m = arg
        return (pos >= size - k) | (pos < m)
    if kind == "month":
        return days.month == arg
    if kind == "block":
        return (days.day > arg * 5) & (days.day <= (arg + 1) * 5 if arg < 5 else days.day <= 31)
    if kind == "preholiday":
        nxt = np.r_[days[1:].values, days[-1:].values + np.timedelta64(1, "D")]
        gap = np.busday_count(days.values.astype("datetime64[D]"), nxt.astype("datetime64[D]"))
        return gap > 1


def f6(S, a, kind, arg):
    mask = calendar_mask(S.days, kind, arg).astype(float)
    pos = np.r_[mask[1:], 0.0]  # decided at t for day t+1
    return single(S.rx[a].values, pos, COST[S.name])


def f7(S, x, y, L, H):
    px = S.px[x]
    sig = np.sign((px / px.shift(L) - 1).values)
    return single(S.rx[y].values, rebalance(np.nan_to_num(sig), H), COST[S.name])


def f8(S, x, y, L, e, H):
    s = np.log(S.px[x]) - np.log(S.px[y])
    z = ((s - s.rolling(L).mean()) / s.rolling(L).std()).values
    ev = np.where(z > e, -1.0, np.where(z < -e, 1.0, 0.0))
    pos = hold_events(ev, H)
    spread = (S.rx[x] - S.rx[y]).values
    return single(spread, pos, 2 * COST[S.name])


def f9(S, a, L, cap):
    r = S.rx[a]
    vol = (r.rolling(L).std() * math.sqrt(252)).values
    pos = np.minimum(cap, 0.10 / np.where(vol > 0, vol, np.nan))
    return single(r.values, np.nan_to_num(pos), COST[S.name])


def f10(S, a, src, thr, side):
    if src == "vix":
        v = S.vix
    else:
        v = S.rx[a].rolling(21).std()
    pct = v.rolling(252, min_periods=200).rank(pct=True).values * 100
    cond = (pct < thr) if side == "below" else (pct > thr)
    pos = np.where(np.isnan(pct), 0.0, cond.astype(float))
    return single(S.rx[a].values, pos, COST[S.name])


def f11(S, a, leg, cond):
    O, C = S.opn[a].values, S.cls[a].values
    on = np.r_[np.nan, O[1:] / C[:-1] - 1]
    intra = C / O - 1
    legr = on if leg == "overnight" else intra
    day = np.r_[np.nan, C[1:] / C[:-1] - 1]
    if cond == "always":
        c = np.ones(len(C))
    else:
        c = (day > 0).astype(float) if cond == "after_up" else (day < 0).astype(float)
    r = np.zeros(len(C))
    ok = ~np.isnan(legr)
    r[1:] = c[:-1] * np.where(ok[1:], legr[1:] - S.rf.values[1:] - 2 * COST["etf"], 0)
    return r


def f12(S, a, thr, direction, H):
    v = S.vol[a].replace(0, np.nan)
    z = ((v - v.rolling(63).mean()) / v.rolling(63).std()).values
    day = S.rx[a].values
    sgn = np.sign(day) * (1 if direction == "with" else -1)
    ev = np.where(z > thr, sgn, 0.0)
    return single(S.rx[a].values, hold_events(np.nan_to_num(ev), H), COST[S.name])


# ------------------------------------------------------------------ grammar
def grids(SRC):
    G = {}
    A = [(s, a) for s in ("ff", "etf") for a in SRC[s].assets]
    G["F1 time-series momentum"] = [(f1, s, (a, L, sk, m, k)) for s, a in A for L in (5, 10, 21, 42, 63, 126, 189, 252) for sk in (0, 5, 21) for m in ("ls", "lf") for k in (1, 5, 21)]
    G["F2 moving-average cross"] = [(f2, s, (a, fa, sl, m)) for s, a in A for fa in (5, 10, 20, 50) for sl in (50, 100, 150, 200, 250) if fa < sl for m in ("ls", "lf")]
    G["F3 mean reversion"] = [(f3, s, (a, L, e, H)) for s, a in A for L in (5, 10, 21, 63) for e in (1, 1.5, 2, 2.5) for H in (1, 3, 5, 10)]
    G["F4 breakout"] = [(f4, s, (a, N, H)) for s, a in A for N in (20, 55, 100, 250) for H in (5, 10, 21, 63)]
    U = [("ff", "ind49"), ("ff", "sbm25"), ("etf", "sectors"), ("etf", "eq_etf"), ("etf", "all_etf")]
    G["F5 cross-sectional"] = [(f5, s, (u, L, sk, q, d, H)) for s, u in U for L in (5, 21, 63, 126, 252) for sk in (0, 5, 21) for q in (0.1, 0.2, 0.3) for d in ("mom", "rev") for H in (1, 5, 21, 63)]
    cal = [("weekday", i) for i in range(5)] + [("tom", (k, m)) for k in (1, 2, 3) for m in (1, 2, 3, 4)] + [("month", i) for i in range(1, 13)] + [("block", i) for i in range(6)] + [("preholiday", 0)]
    G["F6 calendar"] = [(f6, s, (a, kd, ag)) for s, a in A for kd, ag in cal]
    P_ = [(s, x, y) for s in ("ff", "etf") for x, y in itertools.permutations(SRC[s].assets, 2)]
    G["F7 lead-lag"] = [(f7, s, (x, y, L, H)) for s, x, y in P_ for L in (1, 5, 21) for H in (1, 5, 21)]
    G["F8 pairs"] = [(f8, s, (x, y, L, e, H)) for s, x, y in P_ if x < y for L in (21, 63, 126) for e in (1.5, 2) for H in (5, 21)]
    G["F9 volatility-managed"] = [(f9, s, (a, L, c)) for s, a in A for L in (21, 63, 126) for c in (1, 2)]
    G["F10 regime filter"] = [(f10, s, (a, src, th, sd)) for s, a in A for src in ("vix", "own") for th in (20, 30, 50, 70, 80) for sd in ("below", "above")]
    G["F11 overnight / intraday"] = [(f11, "etf", (a, lg, c)) for a in ETFS for lg in ("overnight", "intraday") for c in ("always", "after_up", "after_down")]
    G["F12 volume shock"] = [(f12, "etf", (a, th, d, H)) for a in ETFS for th in (1.5, 2, 3) for d in ("with", "against") for H in (1, 5)]
    return G


def sample(G):
    rng = np.random.default_rng(SEED)
    fams = list(G)
    quota = {f: N_TOTAL // len(fams) for f in fams}
    quota[fams[-1]] = N_TOTAL - sum(quota[f] for f in fams[:-1])
    # families with small grids give their unused quota to the others in order
    spare = 0
    for f in fams:
        if len(G[f]) < quota[f]:
            spare += quota[f] - len(G[f])
            quota[f] = len(G[f])
    for f in fams:
        if spare <= 0:
            break
        room = len(G[f]) - quota[f]
        add = min(room, spare)
        quota[f] += add
        spare -= add
    out = []
    for f in fams:
        idx = rng.choice(len(G[f]), quota[f], replace=False)
        out += [(f, *G[f][i]) for i in sorted(idx)]
    return out


# ------------------------------------------------------------------ main
def bh(p, q=0.10):
    p = np.asarray(p)
    o = np.argsort(p)
    m = len(p)
    thr = q * np.arange(1, m + 1) / m
    ok = p[o] <= thr
    k = np.max(np.where(ok)[0]) + 1 if ok.any() else 0
    keep = np.zeros(m, bool)
    keep[o[:k]] = True
    return keep


def main(SRC=None):
    from scipy.stats import norm, spearmanr
    SRC = SRC or load()
    G = grids(SRC)
    note("Grid sizes: " + ", ".join(f"{k} {len(v):,}" for k, v in G.items()))
    todo = sample(G)
    note(f"Strategies drawn: {len(todo):,}")
    rows = []
    for i, (fam, fn, s, args) in enumerate(todo):
        S = SRC[s]
        try:
            r = fn(S, *args)
        except Exception as e:  # noqa: BLE001
            note(f"error {fam} {args}: {e}")
            continue
        r = pd.Series(r, index=S.days)
        a, b, c = PERIODS[s]
        sc, ho = r[a:b], r[c:]
        live = r.ne(0)
        sc, ho = sc[live[a:b].cumsum() > 0], ho
        if len(sc) < 1260 or len(ho) < 1260 or sc.abs().sum() == 0:
            continue
        ts, th = nw_t(sc.values), nw_t(ho.values)
        rows.append(dict(family=fam, source=s, params=str(args), n_sc=len(sc), sh_sc=sc.mean() / sc.std() * math.sqrt(252) if sc.std() > 0 else np.nan,
                         t_sc=ts, sh_ho=ho.mean() / ho.std() * math.sqrt(252) if ho.std() > 0 else np.nan, t_ho=th, yrs_ho=len(ho) / 252))
        if (i + 1) % 1000 == 0:
            note(f"{i + 1:,} evaluated")
    R = pd.DataFrame(rows).dropna(subset=["t_sc", "sh_ho"])
    R["p_sc"] = 1 - norm.cdf(R["t_sc"])
    R["bh"] = bh(R["p_sc"].values)
    R["surv"] = R["bh"] & (R["t_sc"] >= 3.0)
    yrs = R["yrs_ho"]
    R["lo_ho"] = (R["t_ho"] - 1.645) / np.sqrt(yrs)
    R["hi_ho"] = (R["t_ho"] + 1.645) / np.sqrt(yrs)
    R["sh_ho_t"] = R["t_ho"] / np.sqrt(yrs)
    R["verdict"] = np.where(R["hi_ho"] < 0.5, "REJECT", np.where((R["sh_ho_t"] >= 0.5) & (R["lo_ho"] > 0), "CONTINUE", "UNDETERMINED"))
    R.to_csv(os.path.join(OUT, "factory_results.csv.gz"), index=False)

    rho = spearmanr(R.sh_sc, R.sh_ho).correlation
    q = R.sh_sc.rank(pct=True)
    S_ = R[R.surv]
    f = lambda v: "n/a" if pd.isna(v) else f"{v:.2f}"
    L = ["# PREREG45 — 10,000 generated strategies", "", *[f"- {x}" for x in LOG], "",
         f"Evaluated: {len(R):,} strategies with ≥ 5 years in both periods. Costs included. Screen: 1963-2004 (portfolios), to 2014 (ETFs); hold-out: 2005- / 2015-.", "",
         "## Luck control", "",
         f"- Screen t ≥ 1.645 (one-sided 5%): {int((R.t_sc >= 1.645).sum()):,} ({(R.t_sc >= 1.645).mean():.1%}; about 5% expected by chance if nothing worked)",
         f"- Pass the 10% false-discovery control: {int(R.bh.sum()):,}; also screen t ≥ 3: **{len(S_):,} survivors**", "",
         "## Do screen winners persist?", "",
         f"- Rank correlation of screen and hold-out Sharpe, all strategies: {rho:.2f}; among strategies with screen Sharpe > 0 (removes the persistent drag of costs; descriptive, not pre-registered): {spearmanr(R[R.sh_sc > 0].sh_sc, R[R.sh_sc > 0].sh_ho).correlation:.2f}",
         f"- Mean hold-out Sharpe: top 1% by screen {f(R[q >= 0.99].sh_ho.mean())}; top 10% {f(R[q >= 0.9].sh_ho.mean())}; middle {f(R[(q > 0.45) & (q < 0.55)].sh_ho.mean())}; bottom 10% {f(R[q <= 0.1].sh_ho.mean())}",
         f"- Survivors: mean screen Sharpe {f(S_.sh_sc.mean())} → hold-out {f(S_.sh_ho.mean())}; hold-out verdicts {S_.verdict.value_counts().to_dict()}", "",
         "## By family", "", "| Family | Tested | Screen t ≥ 1.645 | Survivors | Mean screen Sharpe | Mean hold-out Sharpe | Survivors' hold-out Sharpe | Best survivor hold-out |", "|---|---|---|---|---|---|---|---|"]
    for fam, g in R.groupby("family"):
        sv = g[g.surv]
        L.append(f"| {fam} | {len(g):,} | {(g.t_sc >= 1.645).mean():.0%} | {len(sv)} | {f(g.sh_sc.mean())} | {f(g.sh_ho.mean())} | {f(sv.sh_ho.mean()) if len(sv) else '–'} | {f(sv.sh_ho.max()) if len(sv) else '–'} |")
    L += ["", "## Survivors that are CONTINUE on the hold-out", "",
          "| Family | Source | Parameters | Screen Sharpe (t) | Hold-out Sharpe (90% range) |", "|---|---|---|---|---|"]
    for _, x in S_[S_.verdict == "CONTINUE"].sort_values("sh_ho", ascending=False).head(40).iterrows():
        L.append(f"| {x.family} | {x.source} | `{x.params}` | {x.sh_sc:.2f} ({x.t_sc:.1f}) | {x.sh_ho_t:.2f} ({x.lo_ho:.2f} to {x.hi_ho:.2f}) |")
    best = R.sort_values("lo_ho", ascending=False).head(1)
    L += ["", "## The 1.3 bar", "",
          f"- Strategies whose hold-out 90% lower bound exceeds 1.3: {int((R.lo_ho > 1.3).sum())} (survivors: {int((S_.lo_ho > 1.3).sum())})",
          f"- Highest hold-out lower bound of any strategy (not a survivor test; pure hindsight): {f(best.lo_ho.iloc[0])} ({best.family.iloc[0]}, `{best.params.iloc[0]}`)"]
    open(os.path.join(OUT, "factory.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
