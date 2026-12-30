"""PREREG49: gap engine. Automated generate -> test -> steer loop over public filings signals.

Stages:
  run      build features, run 50 batches x 1,000 hypotheses on discovery (to 2014), validate passers on
           2015-2019, write the frozen shortlist and the engine decision. Returns after 2019 are never loaded.
  lockbox  open 2020-latest once for the frozen shortlist (refuses if the engine decision was BIN).
"""
import io
import json
import math
import os
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
FF = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
UA = {"User-Agent": "Mozilla/5.0 (research; public data)"}
DISC_END = pd.Timestamp("2014-12-31")
VAL_START, VAL_END = pd.Timestamp("2015-01-31"), pd.Timestamp("2019-12-31")
LOCK_START = pd.Timestamp("2020-01-31")
COST = 0.001
MIN_LIVE = 24  # set per window in loop(): 72 for discovery, 24 for validation
N_BATCH, BATCH, UNIFORM_BATCHES = 50, 1000, 5
TAU, EXPLORE = 2.0, 0.3
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


# ------------------------------------------------------------------ French data
def fetch(fname):
    p = os.path.join("/tmp", fname)
    if not os.path.exists(p):
        for i in range(4):
            try:
                r = requests.get(FF + fname, headers=UA, timeout=180)
                r.raise_for_status()
                open(p, "wb").write(r.content)
                break
            except Exception as ex:  # noqa: BLE001
                note(f"retry {fname}: {ex}")
                time.sleep(10 * (i + 1))
    z = zipfile.ZipFile(p)
    return z.read(z.namelist()[0]).decode("latin-1")


def monthly_tables(fname):
    lines = fetch(fname).splitlines()
    tables, rows, header = [], [], None
    for i, ln in enumerate(lines):
        cells = [c.strip() for c in ln.split(",")]
        if cells and len(cells[0]) == 6 and cells[0].isdigit():
            if not rows:
                header = [c.strip() for c in lines[i - 1].split(",")]
            rows.append(cells)
        elif rows:
            cols = header[1:] if len(header) == len(rows[0]) else [f"c{j}" for j in range(len(rows[0]) - 1)]
            df = pd.DataFrame([r[1:] for r in rows], columns=cols, index=[r[0] for r in rows]).apply(pd.to_numeric, errors="coerce")
            df = df.mask(df <= -99.99) / 100
            df.index = pd.to_datetime(df.index, format="%Y%m") + pd.offsets.MonthEnd(0)
            tables.append(df)
            rows = []
    return tables


def sic49_map():
    """Industry number (0-48) for each 4-digit SIC, from French's Siccodes49 definitions."""
    import re
    txt = fetch("Siccodes49.zip")
    ranges, cur = [], None
    for ln in txt.splitlines():
        m = re.match(r"^\s*(\d{1,2})\s+([A-Za-z]+)\s", ln)
        r = re.match(r"^\s+(\d{4})-(\d{4})", ln)
        if r and cur is not None:
            ranges.append((int(r.group(1)), int(r.group(2)), cur))
        elif m:
            cur = int(m.group(1)) - 1
    lut = np.full(10000, 48, dtype=np.int16)  # unmapped -> Other (49th)
    for lo, hi, k in ranges:
        lut[lo:hi + 1] = k
    note(f"Siccodes49: {len(ranges)} SIC ranges, {len(set(k for _, _, k in ranges))} industries")
    return lut


def load_targets(end):
    t49 = monthly_tables("49_Industry_Portfolios_CSV.zip")
    vw, ew = t49[0], t49[1]
    f5 = monthly_tables("F-F_Research_Data_5_Factors_2x3_CSV.zip")[0]
    mom = monthly_tables("F-F_Momentum_Factor_CSV.zip")[0]
    fac = f5.join(mom.rename(columns={mom.columns[0]: "Mom"}), how="inner")
    rf = fac["RF"]
    vw, ew, fac = (x.loc["1997-01-31":end] for x in (vw, ew, fac))
    note(f"Targets: 49 industries {vw.index[0]:%Y-%m}..{vw.index[-1]:%Y-%m}, factors {list(fac.columns)}")
    return vw.values, ew.values, fac, rf.loc[vw.index]


# ------------------------------------------------------------------ features
def roll_any(P, w):
    c = np.cumsum(P, axis=1, dtype=np.int32)
    out = c.copy()
    out[:, w:] -= c[:, :-w]
    return out > 0


def features_8k(months, ind_of):
    e = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["cik", "filed", "items", "cfo_leaving"], dtype=str)
    e["filed"] = pd.to_datetime(e["filed"], errors="coerce")
    e["cik"] = pd.to_numeric(e["cik"], errors="coerce")
    e = e.dropna(subset=["filed", "cik"])
    e = e[e.filed >= "2004-09-01"]
    e["m"] = (e.filed + pd.offsets.MonthEnd(0)).values
    e = e[e.m.isin(months)]
    mi = pd.Index(months).get_indexer(e.m)
    ciks, ci = np.unique(e.cik.astype(np.int64).values, return_inverse=True)
    ind = np.array([ind_of.get(int(c), -1) for c in ciks])
    onehot = np.zeros((len(ciks), 50), np.float32)
    onehot[ind >= 0, ind[ind >= 0]] = 1
    onehot[:, 49] = 1  # ALL
    T = len(months)

    def presence(mask):
        P = np.zeros((len(ciks), T), np.int8)
        P[ci[mask], mi[mask]] = 1
        return P

    allm = np.ones(len(e), bool)
    active = onehot.T @ roll_any(presence(allm), 12).astype(np.float32)  # 50 x T
    ok = active >= 20
    feats = {}
    items = e["items"].fillna("").str.replace(",", ";").str.split(";")
    codes = ["1.01", "1.02", "1.03", "1.04", "2.01", "2.02", "2.03", "2.04", "2.05", "2.06", "3.01", "3.02", "3.03", "4.01",
             "4.02", "5.01", "5.02", "5.03", "5.05", "5.07", "5.08", "7.01", "8.01"]
    sets = items.apply(lambda l: set(x.strip() for x in l))
    for c in codes:
        m = sets.apply(lambda s: c in s).values
        cnt = onehot.T @ roll_any(presence(m), 3).astype(np.float32)
        feats[f"8k_{c}"] = np.where(ok, cnt / np.maximum(active, 1), np.nan).T
    cfo = (e["cfo_leaving"] == "True").values
    feats["8k_cfo_left"] = np.where(ok, (onehot.T @ roll_any(presence(cfo), 3).astype(np.float32)) / np.maximum(active, 1), np.nan).T
    feats["8k_any"] = np.where(ok, (onehot.T @ roll_any(presence(allm), 3).astype(np.float32)) / np.maximum(active, 1), np.nan).T
    # filing intensity: 8-Ks in last 3 months per active filer
    C = np.zeros((len(ciks), T), np.float32)
    np.add.at(C, (ci, mi), 1)
    c3 = np.cumsum(C, axis=1)
    c3[:, 3:] -= np.cumsum(C, axis=1)[:, :-3]
    feats["8k_intensity"] = np.where(ok, (onehot.T @ c3) / np.maximum(active, 1), np.nan).T
    note(f"8-K features: {len(feats)} from {len(e):,} filings, {len(ciks):,} filers")
    return feats


def annual_to_monthly(df, months, cols, min_n=10):
    """df has cik-year rows with 'ind' and feature columns; value for year y is known from 30 Jun y+1 for 12 months."""
    out = {}
    g = df.groupby(["year", "ind"])[cols]
    mean, n = g.mean(), g.size()
    gall = df.groupby("year")[cols].mean()
    years = sorted(df.year.unique())
    midx = pd.Index(months)
    for c in cols:
        A = np.full((len(months), 50), np.nan)
        for y in years:
            lo = pd.Timestamp(f"{y + 1}-06-30")
            hi = pd.Timestamp(f"{y + 2}-05-31")
            rows = (midx >= lo) & (midx <= hi)
            if not rows.any():
                continue
            vals = np.full(50, np.nan)
            try:
                s = mean.loc[y, c]
                k = n.loc[y]
                s = s[k.reindex(s.index) >= min_n]
                idx = s.index.values.astype(int)
                vals[idx[(idx >= 0) & (idx < 49)]] = s.values[(idx >= 0) & (idx < 49)]
            except KeyError:
                pass
            vals[49] = gall.loc[y, c]
            A[rows] = vals
        out[c] = A
    return out


def features_mdna(months, ind_of):
    f = pd.read_csv(os.path.join(DATA, "cfo", "filings_features.csv.gz"))
    f["ind"] = f.cik.map(ind_of).fillna(-1).astype(int)
    f["logwords"] = np.log(f["words"].clip(lower=1))
    f = f.sort_values(["cik", "year"])
    prev = f.groupby("cik")["cfo_key"].shift(1)
    f["new_cfo"] = np.where(f.cfo_key.notna() & prev.notna(), (f.cfo_key != prev).astype(float), np.nan)
    cols = ["unc", "covenant", "refinance", "revolver", "liquidity", "going_concern", "impairment", "restructuring",
            "material_weakness", "no_assurance", "supplier_finance", "downgrade", "tone_negpos", "wps", "wlen", "passive_ps",
            "num_p100", "first", "logwords", "new_cfo"]
    cols = [c for c in cols if c in f.columns]
    feats = {f"mdna_{k}": v for k, v in annual_to_monthly(f, months, cols).items()}
    note(f"MD&A features: {len(feats)} from {len(f):,} filings")
    return feats


def features_tenk(months, ind_of):
    t = pd.read_csv(os.path.join(DATA, "tenk_language.csv.gz"))
    t["ind"] = t.cik.map(ind_of).fillna(-1).astype(int)
    cols = []
    for c in t.columns:
        if c.startswith("7_") or c.startswith("1A_"):
            base = "section_7_chars" if c.startswith("7_") else "section_1A_chars"
            t[c] = np.where(t[base] > 2000, t[c] / t[base] * 1e4, np.nan)
            cols.append(c)
    feats = {f"10k_{k}": v for k, v in annual_to_monthly(t, months, cols).items()}
    note(f"10-K features: {len(feats)} from {len(t):,} reports")
    return feats


def features_accounts(months, ind_of):
    q = pd.read_csv(os.path.join(DATA, "supplier", "fund_q.csv.gz"))
    q["period_end"] = pd.to_datetime(q.period_end, errors="coerce")
    q["avail"] = pd.to_datetime(q.acc_p.fillna(q.acc_r), errors="coerce", utc=True).dt.tz_localize(None)
    q = q.dropna(subset=["period_end", "avail"]).sort_values(["cik", "period_end"]).drop_duplicates(["cik", "period_end"], keep="last")
    g = q.groupby("cik")
    gap = (q.period_end - g.period_end.shift(4)).dt.days
    yr = gap.between(330, 400)
    lg = lambda c: np.where(yr & (q[c] > 0) & (g[c].shift(4) > 0), np.log(q[c].clip(lower=1e-9) / g[c].shift(4).clip(lower=1e-9)), np.nan)
    q["ap_yoy"], q["ar_yoy"], q["rev_yoy"], q["cogs_yoy"] = lg("accounts_payable"), lg("accounts_receivable"), lg("revenue"), lg("cogs")
    q["gm"] = np.where(q.revenue > 0, (q.revenue - q.cogs) / q.revenue, np.nan)
    q["gm_d"] = np.where(yr, q["gm"] - q.groupby("cik")["gm"].shift(4), np.nan)
    q["ccc"] = q.dso - q.dpo
    q["ap_x"] = q.ap_yoy - q.cogs_yoy
    q["ar_x"] = q.ar_yoy - q.rev_yoy
    cols = ["dpo", "dso", "ap_yoy", "ar_yoy", "rev_yoy", "cogs_yoy", "gm", "gm_d", "ccc", "ap_x", "ar_x"]
    for c in cols:
        lo, hi = q[c].quantile([0.01, 0.99])
        q[c] = q[c].clip(lo, hi)
    q["ind"] = q.cik.map(ind_of).fillna(-1).astype(int)
    q = q.sort_values("avail")
    av = q.avail.values
    feats = {f"acct_{c}": np.full((len(months), 50), np.nan) for c in cols}
    for i, m in enumerate(months):
        mv = np.datetime64(m) + np.timedelta64(1, "D")
        a, b = np.searchsorted(av, mv - np.timedelta64(120, "D")), np.searchsorted(av, mv)
        if b - a < 200:
            continue
        w = q.iloc[a:b].drop_duplicates("cik", keep="last")
        med = w.groupby("ind")[cols].median()
        cnt = w.groupby("ind").size()
        med = med[cnt.reindex(med.index) >= 10]
        allm = w[cols].median()
        for c in cols:
            row = feats[f"acct_{c}"][i]
            for k, v in med[c].items():
                if 0 <= k < 49:
                    row[k] = v
            row[49] = allm[c]
    note(f"Accounts features: {len(feats)} from {len(q):,} quarterly filings")
    return feats


# ------------------------------------------------------------------ transforms and signals
def transform(A, kind):
    df = pd.DataFrame(A)
    if kind == "lvl":
        return A
    if kind == "d3":
        return (df - df.shift(3)).values
    if kind == "d12":
        return (df - df.shift(12)).values
    if kind == "z36":
        m = df.rolling(36, min_periods=24).mean().shift(1)
        s = df.rolling(36, min_periods=24).std().shift(1)
        return ((df - m) / s.where(s > 0)).values
    raise ValueError(kind)


def xs_rank(A):
    """Percentile rank across the 49 industries each month, centred to mean 0; rows with < 25 values -> NaN."""
    X = A[:, :49]
    r = pd.DataFrame(X).rank(axis=1, pct=True).to_numpy(copy=True)
    good = np.isfinite(X).sum(1) >= 25
    r[~good] = np.nan
    return r - 0.5


def ts_z(a):
    s = pd.Series(a)
    m = s.expanding(36).mean().shift(1)
    sd = s.expanding(36).std().shift(1)
    return ((s - m) / sd).clip(-2, 2).values / 2


def neutralise(R, M):
    out = R.copy()
    for t in range(len(R)):
        r, m = R[t], M[t]
        ok = np.isfinite(r) & np.isfinite(m)
        if ok.sum() < 25:
            continue
        mm = m[ok] - m[ok].mean()
        v = mm @ mm
        if v > 0:
            out[t, ok] = r[ok] - (r[ok] @ mm) / v * mm
    return out


def nw_t(x, lags):
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 24:
        return np.nan
    d = x - x.mean()
    v = d @ d / n
    for l in range(1, lags + 1):
        if l < n:
            v += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / math.sqrt(max(v, 1e-20) / n)


class Engine:
    TARGETS = ["XS_VW", "XS_EW", "TS_Mkt-RF", "TS_SMB", "TS_HML", "TS_RMW", "TS_CMA", "TS_Mom"]
    COMBOS = ["single", "add", "sub", "gate"]
    NEUTRAL = ["none", "mom"]
    REGIMES = ["all", "hivol", "lovol", "down", "up"]
    HORIZONS = [1, 3, 6, 12]

    def __init__(self, months, feats, vw, ew, fac):
        self.months = months
        self.T = len(months)
        self.vw, self.ew, self.fac = vw, ew, fac
        self.Fx = fac[["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"]].values
        self.fam = {k: ("annual" if k.startswith(("mdna_", "10k_")) else "monthly") for k in feats}
        self.features = sorted(feats)
        self.trans = {k: (["lvl", "d12"] if self.fam[k] == "annual" else ["lvl", "d3", "d12", "z36"]) for k in feats}
        mkt = fac["Mkt-RF"].values
        vol6 = pd.Series(mkt).rolling(6).std()
        hiv = (vol6 > vol6.expanding(24).median()).values
        d12 = (pd.Series(mkt).rolling(12).sum() < 0).values
        self.regime = {"all": np.ones(self.T, bool), "hivol": hiv, "lovol": ~hiv & vol6.notna().values, "down": d12,
                       "up": ~d12 & pd.Series(mkt).rolling(12).sum().notna().values}
        gross = pd.DataFrame(1 + np.nan_to_num(vw))
        mom = (gross.shift(1).rolling(11).apply(np.prod, raw=True) - 1).values
        momr = xs_rank(np.c_[mom, np.zeros(self.T)])
        self.XS, self.TS = {}, {}
        for k, A in feats.items():
            for tr in self.trans[k]:
                B = transform(A, tr)
                r = xs_rank(B)
                self.XS[(k, tr, "none")] = r
                self.XS[(k, tr, "mom")] = neutralise(r, momr)
                self.TS[(k, tr)] = ts_z(B[:, 49])
        note(f"Base signals: {len(self.TS)} feature-transforms, {len(self.XS)} cross-sectional arrays")
        self.self_test()
        self.units = [f"{k}~{tr}~{cls}" for k in self.features for tr in self.trans[k] for cls in ("XS", "TS")]
        self.dims = {"target": self.TARGETS, "combo": self.COMBOS, "unit": self.units, "feature": self.features,
                     "trans": ["lvl", "d3", "d12", "z36"], "neutral": self.NEUTRAL, "regime": self.REGIMES, "horizon": self.HORIZONS}
        self.score = {d: {v: [0.0, 0] for v in vals} for d, vals in self.dims.items()}

    # ---- one hypothesis -> monthly net P&L for given sign (sign chosen on discovery)
    def weights(self, h):
        tgt, combo = h["target"], h["combo"]
        if tgt.startswith("XS"):
            a = self.XS[(h["fa"], h["ta"], h["neutral"])]
            if combo == "single":
                s = a
            else:
                b = self.XS[(h["fb"], h["tb"], h["neutral"])]
                if combo == "add":
                    s = a + b
                elif combo == "sub":
                    s = a - b
                else:
                    s = np.where(b > 0, a, np.nan)
            s = s - np.nanmean(s, axis=1, keepdims=True) if np.isfinite(s).any() else s
            g = np.nansum(np.abs(s), axis=1, keepdims=True)
            W = np.where(g > 0, s / np.where(g > 0, g, 1) * 2, 0)
            W = np.nan_to_num(W)
        else:
            a = self.TS[(h["fa"], h["ta"])]
            if combo == "single":
                s = a
            else:
                b = self.TS[(h["fb"], h["tb"])]
                s = {"add": (a + b) / 2, "sub": (a - b) / 2, "gate": np.where(b > 0, a, 0.0)}[combo]
            W = np.nan_to_num(s)[:, None]
        W = W * self.regime[h["regime"]][:, None]
        H = h["horizon"]
        if H > 1:
            c = np.cumsum(W, axis=0)
            c2 = c.copy()
            c2[H:] -= c[:-H]
            W = c2 / H
        return W

    def pnl(self, h, W):
        """P&L stored at the month it is earned: positions set at the end of month t earn month t+1 returns.
        Costs of the trade at t are charged in t+1. (Amendment 1: was stored at t, misaligned with the factors.)"""
        if h["target"].startswith("XS"):
            R = self.vw if h["target"] == "XS_VW" else self.ew
            gross = np.r_[np.nan, np.nansum(W[:-1] * np.nan_to_num(R[1:]), axis=1)]
        else:
            f = self.fac[h["target"][3:]].values
            gross = np.r_[np.nan, W[:-1, 0] * f[1:]]
        turn = np.r_[np.abs(W[0]).sum(), np.abs(np.diff(W, axis=0)).sum(1)]
        live = np.abs(W).sum(1) > 0
        return gross, np.r_[0.0, turn[:-1]] * COST, np.r_[False, live[:-1]]

    def self_test(self):
        """Always long the market, or a static industry tilt, must show zero alpha after the six factors."""
        T = self.T
        h = dict(target="TS_Mkt-RF", horizon=1)
        g, c, lv = self.pnl(h, np.ones((T, 1)))
        st = self.stats(g, np.zeros(T), lv, np.ones(T, bool), 1, 4)
        assert abs(st["t"]) < 1e-6, f"self-test failed: static market exposure shows alpha t {st['t']}"
        note(f"Self-test passed: static market exposure alpha t = {st['t']:.1e}")

    def stats(self, gross, cost, live, mask, sign, lags):
        """Alpha of the net P&L after the six factors (Mkt-RF, SMB, HML, RMW, CMA, Mom), Newey-West t.
        sign = 0 picks the sign of the gross alpha (discovery only); otherwise the sign is fixed."""
        g, c, lv, F = gross[mask], cost[mask], live[mask], self.Fx[mask]
        first = np.argmax(lv) if lv.any() else len(lv)
        g, c, lv, F = g[first:], c[first:], lv[first:], F[first:]
        ok = np.isfinite(g) & np.isfinite(F).all(1)
        g, c, lv, F = g[ok], c[ok], lv[ok], F[ok]
        if lv.sum() < MIN_LIVE or len(g) < 36:
            return None
        X = np.c_[np.ones(len(g)), F]
        XtXi = np.linalg.pinv(X.T @ X)
        if sign == 0:
            sign = 1 if (XtXi @ X.T @ g)[0] >= 0 else -1
        net = sign * g - c
        b = XtXi @ X.T @ net
        u = net - X @ b
        Xu = X * u[:, None]
        S = Xu.T @ Xu
        for l in range(1, lags + 1):
            G = Xu[l:].T @ Xu[:-l]
            S += (1 - l / (lags + 1)) * (G + G.T)
        V = XtXi @ S @ XtXi * len(g) / max(len(g) - X.shape[1], 1)
        t = b[0] / math.sqrt(max(V[0, 0], 1e-20))
        su = u.std()
        return {"sign": sign, "t": t, "sr": b[0] / su * math.sqrt(12) if su > 0 else np.nan,
                "raw_sr": net.mean() / net.std() * math.sqrt(12) if net.std() > 0 else np.nan,
                "n": int(len(net)), "live": int(lv.sum()), "net": net}

    # ---- sampling
    def draw(self, rng, steered):
        def pick(d, allowed=None):
            vals = allowed if allowed is not None else self.dims[d]
            if steered and rng.random() > EXPLORE:
                sc = np.array([self.score[d][v][0] / self.score[d][v][1] if self.score[d][v][1] else 0.0 for v in vals])
                p = np.exp((sc - sc.max()) / TAU)
                return vals[rng.choice(len(vals), p=p / p.sum())]
            return vals[rng.integers(len(vals))]
        h = {"target": pick("target"), "combo": pick("combo"), "regime": pick("regime"), "horizon": int(pick("horizon"))}
        cls = h["target"][:2]
        mine = [u for u in self.units if u.endswith(cls)]
        ua = pick("unit", mine)
        h["fa"], h["ta"] = ua.split("~")[:2]
        h["neutral"] = pick("neutral") if cls == "XS" else "none"
        if h["combo"] != "single":
            ub = pick("unit", mine)
            while ub.split("~")[0] == h["fa"]:
                ub = mine[rng.integers(len(mine))]
            h["fb"], h["tb"] = ub.split("~")[:2]
        else:
            h["fb"], h["tb"] = "", ""
        return h

    def update(self, h, d):
        cls = h["target"][:2]
        for dim, v in [("target", h["target"]), ("combo", h["combo"]), ("regime", h["regime"]), ("horizon", h["horizon"]),
                       ("feature", h["fa"]), ("trans", h["ta"]), ("neutral", h["neutral"]), ("unit", f"{h['fa']}~{h['ta']}~{cls}")] + (
                [("feature", h["fb"]), ("trans", h["tb"]), ("unit", f"{h['fb']}~{h['tb']}~{cls}")] if h["fb"] else []):
            s = self.score[dim][v]
            s[0] += d
            s[1] += 1


def key(h):
    return "|".join(str(h[k]) for k in ["target", "combo", "fa", "ta", "fb", "tb", "neutral", "regime", "horizon"])


def build_features(months):
    lut = sic49_map()
    sic = pd.read_csv(os.path.join(DATA, "supplier", "sic.csv.gz")).dropna()
    ind_of = {int(c): int(lut[int(s)]) if 0 <= int(s) < 10000 else 48 for c, s in zip(sic.cik, sic.sic)}
    feats = {}
    feats.update(features_8k(months, ind_of))
    feats.update(features_mdna(months, ind_of))
    feats.update(features_tenk(months, ind_of))
    feats.update(features_accounts(months, ind_of))
    keep = {k: v for k, v in feats.items() if (np.isfinite(v[:, :49]).sum(1) >= 25).sum() >= 60}
    note(f"Features kept: {len(keep)} of {len(feats)}")
    return keep


def build(end):
    vw, ew, fac, rf = load_targets(end)
    return Engine(fac.index, build_features(fac.index), vw, ew, fac)


def simulate(months, feats, rng, plant=None, k=0.0):
    """Returns with no relation to any signal; optionally plant k * cross-sectional rank of one base signal."""
    T = len(months)
    fac = pd.DataFrame(rng.normal([0.006, 0.002, 0.002, 0.003, 0.002, 0.0, 0.006], [0.045, 0.03, 0.03, 0.02, 0.02, 0.001, 0.045], (T, 7)),
                       index=months, columns=["Mkt-RF", "SMB", "HML", "RMW", "CMA", "RF", "Mom"])
    beta = rng.uniform(0.6, 1.4, 49)
    vw = fac["Mkt-RF"].values[:, None] * beta + rng.normal(0, 0.05, (T, 49))
    ew = vw + rng.normal(0, 0.02, (T, 49))
    if plant is not None:
        r = np.nan_to_num(xs_rank(transform(feats[plant[0]], plant[1])))
        bump = np.r_[np.zeros((1, 49)), k * r[:-1]]
        vw, ew = vw + bump, ew + bump
    return vw, ew, fac


def calibrate():
    """Before the real run: the whole loop on simulated returns. Pure noise must give BIN; planted signals show power."""
    vw, ew, fac, rf = load_targets(VAL_END)
    months = fac.index
    feats = build_features(months)
    out = ["# PREREG49 calibration (simulated returns, real features)", ""]
    cases = [("noise", None, 0.0), ("8-K 5.02 d12, k 0.011", ("8k_5.02", "d12"), 0.011), ("8-K 5.02 d12, k 0.033", ("8k_5.02", "d12"), 0.033),
             ("MD&A going concern lvl, k 0.011", ("mdna_going_concern", "lvl"), 0.011)]
    disc = np.asarray(months <= DISC_END)
    for name, plant, k in cases:
        rng = np.random.default_rng(7)
        v, e, f = simulate(months, feats, rng, plant, k)
        E = Engine(months, feats, v, e, f)
        D, decision, lines = loop(E, n_batch=10, seed=11)
        line = f"Decision: **{decision}**"
        if plant:
            vp = D.get("val_pass", pd.Series(False, index=D.index)).fillna(False).astype(bool)
            hit = D[((D.fa == plant[0]) | (D.fb == plant[0])) & vp]
            h = dict(target="XS_VW", combo="single", fa=plant[0], ta=plant[1], fb="", tb="", neutral="none", regime="all", horizon=1)
            g, c, lv = E.pnl(h, E.weights(h))
            st = E.stats(g, c, lv, disc, 0, 4)
            u = E.score["unit"][f"{plant[0]}~{plant[1]}~XS"]
            rank = sorted(((s_[0] / s_[1] if s_[1] else 0) for s_ in E.score["unit"].values()), reverse=True).index(u[0] / u[1] if u[1] else 0) + 1
            line += (f"; exact planted rule in discovery: alpha t {st['t']:.2f}, IR {st['sr']:.2f}; validation passers using the planted "
                     f"feature {len(hit)}; planted unit's steering rank {rank} of {len(E.units)}")
        out += [f"## {name}", line, *lines[:12], ""]
        note(f"calibration {name}: {line}")
    out += ["```", *LOG, "```"]
    open(os.path.join(OUT, "engine_calibration.md"), "w").write("\n".join(out))
    print("\n".join(out))


def run():
    cal = os.path.join(OUT, "engine_calibration.md")
    if not os.path.exists(cal) or "## noise\nDecision: **BIN**" not in open(cal).read():
        raise SystemExit("Calibration missing or noise did not give BIN: real run aborted (PREREG49).")
    E = build(VAL_END)
    D, decision, lines = loop(E, N_BATCH, 49, write=True)


def evaluate(E, h, W, odd, even, disc, val):
    """Odd discovery years choose the sign and feed the steering; even years and full discovery gate; validation checks."""
    g, c, lv = E.pnl(h, W)
    lags = 3 + h["horizon"]
    globals()["MIN_LIVE"] = 36
    o = E.stats(g, c, lv, odd, 0, lags)
    if o is None or not np.isfinite(o["t"]):
        return None
    e = E.stats(g, c, lv, even, o["sign"], lags)
    globals()["MIN_LIVE"] = 72
    d = E.stats(g, c, lv, disc, o["sign"], lags)
    if e is None or d is None or not np.isfinite(e["t"]):
        return None
    r = {"sign": o["sign"], "odd_t": o["t"], "even_t": e["t"], "disc_t": d["t"], "disc_sr": d["sr"], "disc_raw_sr": d["raw_sr"],
         "disc_n": d["n"], "odd_pass": o["t"] >= 2.0}
    r["disc_pass"] = bool(o["t"] >= 2.0 and e["t"] >= 2.0 and d["sr"] >= 0.5)
    globals()["MIN_LIVE"] = 24
    if r["disc_pass"]:
        v = E.stats(g, c, lv, val, o["sign"], lags)
        if v is not None:
            r.update(val_t=v["t"], val_sr=v["sr"], val_raw_sr=v["raw_sr"], val_n=v["n"], val_pass=bool(v["t"] >= 2.0 and v["sr"] >= 0.3))
            r["_val_net"] = v["net"]
    r["_disc_net"] = d["net"]
    return r


def loop(E, n_batch, seed, write=False):
    idx = E.months
    disc = np.asarray(idx <= DISC_END)
    odd = disc & np.asarray(idx.year % 2 == 1)
    even = disc & np.asarray(idx.year % 2 == 0)
    val = np.asarray((idx >= VAL_START) & (idx <= VAL_END))
    rng = np.random.default_rng(seed)
    seen, rows, keep_net, val_net = set(), [], {}, {}
    sample_ids = set(rng.choice(n_batch * BATCH, min(2000, n_batch * BATCH), replace=False).tolist())
    t0 = time.time()
    hid = 0
    for b in range(n_batch):
        steered = b >= UNIFORM_BATCHES
        made, tries = 0, 0
        while made < BATCH and tries < BATCH * 20:
            tries += 1
            h = E.draw(rng, steered)
            k = key(h)
            if k in seen:
                continue
            seen.add(k)
            W = E.weights(h)
            live_any = np.flatnonzero(np.abs(W).sum(1) > 0)
            if len(live_any) == 0 or len(W) - live_any[0] < 60:
                continue
            r = evaluate(E, h, W, odd, even, disc, val)
            if r is None:
                continue
            # null twin: same weights circularly shifted within their own live span (same length, same window)
            f0 = live_any[0]
            sh = int(rng.integers(12, len(W) - f0 - 12))
            Wn = W.copy()
            Wn[f0:] = np.roll(W[f0:], sh, axis=0)
            n = evaluate(E, h, Wn, odd, even, disc, val)
            if n is None:
                continue
            E.update(h, r["odd_t"] ** 2 - n["odd_t"] ** 2)  # steering sees odd discovery years only
            row = dict(h, id=hid, batch=b + 1, steered=steered, shift=sh)
            row.update({k2: v2 for k2, v2 in r.items() if not k2.startswith("_")})
            row.update({"null_" + k2: v2 for k2, v2 in n.items() if not k2.startswith("_")})
            if "_val_net" in r:
                val_net[hid] = (r["_val_net"], h, r["sign"])
            if hid in sample_ids:
                keep_net[hid] = r["_disc_net"]
            rows.append(row)
            hid += 1
            made += 1
        D = pd.DataFrame(rows)
        cur = D[D.batch == b + 1]
        note(f"batch {b + 1:2d} {'steered' if steered else 'uniform'}: {len(cur)} tested | odd-year pass {cur.odd_pass.mean():.1%} "
             f"(null {cur.null_odd_pass.mean():.1%}) | disc pass {cur.disc_pass.sum()} (null {cur.null_disc_pass.sum()}) | "
             f"val pass {int(cur.get('val_pass', pd.Series(dtype=object)).fillna(False).astype(bool).sum())} | {len(D):,} in {time.time() - t0:.0f}s")
    D = pd.DataFrame(rows)
    if write:
        D.to_csv(os.path.join(OUT, "engine_hypotheses.csv.gz"), index=False)
    decision, lines = summarise(D, keep_net, val_net, E, write)
    return D, decision, lines


def summarise(D, keep_net, val_net, E, write=True):
    from scipy.stats import binomtest, fisher_exact
    L = ["# PREREG49 gap engine: run stage results", ""]
    n = len(D)
    rp, npass = int(D.disc_pass.sum()), int(D.null_disc_pass.fillna(False).astype(bool).sum())
    L += [f"Hypotheses tested: {n:,} ({D.steered.eq(False).sum():,} uniform, {D.steered.sum():,} steered)",
          f"Discovery passes: real {rp:,}, null twins {npass:,}; estimated false share {npass / max(rp, 1):.2f}"]
    V = D[D.disc_pass & D.val_t.notna()] if "val_t" in D else D.iloc[:0]
    VN = D[D.null_disc_pass.fillna(False).astype(bool) & D.null_val_t.notna()] if "null_val_t" in D else D.iloc[:0]
    k, m = int(V.val_pass.sum()) if len(V) else 0, len(V)
    kn, mn = int(VN.null_val_pass.sum()) if len(VN) else 0, len(VN)
    null_rate = kn / mn if mn else 0.0
    bench = max(null_rate, 0.023)
    p = binomtest(k, m, bench, alternative="greater").pvalue if m else 1.0
    L += [f"Validated (discovery passers with 2015-19 data): {m:,}; validation passes {k} = {k / max(m, 1):.1%}",
          f"Null twins through the same gate: {kn} of {mn} = {null_rate:.1%}; theoretical 2.3%",
          f"Binomial p (real hit rate > max(null, 2.3%) = {bench:.1%}): {p:.4f}"]
    # Amendment 1: hypotheses share base signals, so compare real and null hit rates by bootstrapping base-signal clusters
    pb = 1.0
    if m and mn:
        cl = lambda X: (X.target.str[:2] + "~" + X.fa + "~" + X.ta).values
        rng = np.random.default_rng(1)
        rc, nc = cl(V), cl(VN)
        rv, nv = V.val_pass.astype(float).values, VN.null_val_pass.astype(float).values
        ru, nu = np.unique(rc), np.unique(nc)
        ri = {u: np.flatnonzero(rc == u) for u in ru}
        ni = {u: np.flatnonzero(nc == u) for u in nu}
        diffs = []
        for _ in range(2000):
            a = np.concatenate([ri[u] for u in rng.choice(ru, len(ru))])
            b = np.concatenate([ni[u] for u in rng.choice(nu, len(nu))])
            diffs.append(rv[a].mean() - nv[b].mean())
        pb = float(np.mean(np.array(diffs) <= 0))
        L.append(f"Cluster bootstrap over base signals ({len(ru)} real, {len(nu)} null clusters): P(real hit rate <= null) = {pb:.3f}")
    decision = "CONTINUE" if (m and pb < 0.05 and k / m > 0.023) else "BIN"
    if len(V) >= 10:
        L.append(f"Correlation of discovery t and validation t (sign-aligned): {np.corrcoef(V.disc_t.abs(), V.val_t)[0, 1]:.2f}; "
                 f"mean validation t {V.val_t.mean():.2f}")
    # did steering learn? among odd-year passers, how often do even years agree (steering never saw even years)
    for nm, sub in [("uniform", D[~D.steered & D.odd_pass]), ("steered", D[D.steered & D.odd_pass])]:
        L.append(f"Even-year confirmation of odd-year passers, {nm}: {(sub.even_t >= 2).mean():.1%} of {len(sub):,} "
                 f"(null twins {(D[(D.steered == (nm == 'steered')) & D.null_odd_pass.fillna(False).astype(bool)].null_even_t >= 2).mean():.1%})")
    a_, b_ = D[D.steered & D.odd_pass], D[~D.steered & D.odd_pass]
    if len(a_) and len(b_):
        tab = [[int((a_.even_t >= 2).sum()), int((a_.even_t < 2).sum())], [int((b_.even_t >= 2).sum()), int((b_.even_t < 2).sum())]]
        L.append(f"Steering learned something real (steered even-year confirmation higher), Fisher p: {fisher_exact(tab, alternative='greater')[1]:.4f}")
    U, S = V[~V.steered], V[V.steered]
    if len(U) and len(S):
        tab = [[int(S.val_pass.sum()), len(S) - int(S.val_pass.sum())], [int(U.val_pass.sum()), len(U) - int(U.val_pass.sum())]]
        L.append(f"Steered vs uniform validation hit rate: {S.val_pass.mean():.1%} ({len(S)}) vs {U.val_pass.mean():.1%} ({len(U)}); "
                 f"Fisher p (steered higher) {fisher_exact(tab, alternative='greater')[1]:.3f}")
    L.append(f"Discovery pass rate uniform {D[~D.steered].disc_pass.mean():.2%} vs steered {D[D.steered].disc_pass.mean():.2%} "
             f"(null twins {D[~D.steered].null_disc_pass.astype(float).mean():.2%} vs {D[D.steered].null_disc_pass.astype(float).mean():.2%})")
    # effective number of tests
    if keep_net:
        L_ = min(len(v) for v in keep_net.values())
        M = np.array([v[-L_:] for v in keep_net.values()])
        M = M[np.std(M, axis=1) > 0]
        ev = np.linalg.eigvalsh(np.corrcoef(M))
        neff = ev.sum() ** 2 / (ev ** 2).sum()
        L.append(f"Effective independent tests in a sample of {len(M):,}: {neff:.0f} (scale to all: about {neff / len(M) * n:,.0f})")
    # what the steering learned
    L += ["", "## Steering scores (mean t² real minus null twin, odd discovery years only)", ""]
    for dim in ["target", "combo", "regime", "horizon", "trans", "neutral"]:
        sc = {v: s[0] / s[1] for v, s in E.score[dim].items() if s[1] >= 50}
        L.append(f"- {dim}: " + ", ".join(f"{v} {x:+.2f}" for v, x in sorted(sc.items(), key=lambda z: -z[1])))
    us = sorted(((v, s[0] / s[1], s[1]) for v, s in E.score["unit"].items() if s[1] >= 30), key=lambda z: -z[1])
    L.append("- top base signals: " + ", ".join(f"{v} {x:+.2f} (n {c})" for v, x, c in us[:12]))
    fs = {v: (s[0] / s[1], s[1]) for v, s in E.score["feature"].items() if s[1] >= 100}
    top = sorted(fs.items(), key=lambda z: -z[1][0])
    L.append("- top features: " + ", ".join(f"{v} {x:+.2f} (n {c})" for v, (x, c) in top[:12]))
    L.append("- bottom features: " + ", ".join(f"{v} {x:+.2f}" for v, (x, c) in top[-6:]))
    # shortlist
    L += ["", f"## Engine decision: **{decision}**", ""]
    P = V[V.val_pass].sort_values("val_t", ascending=False)
    chosen = []
    for _, r in P.iterrows():
        net = val_net[r.id][0]
        if all(abs(np.corrcoef(net[-min(len(net), len(val_net[c][0])):], val_net[c][0][-min(len(net), len(val_net[c][0])):])[0, 1]) < 0.6 for c in chosen):
            chosen.append(int(r.id))
        if len(chosen) >= 10:
            break
    short = [dict(val_net[c][1], sign=int(val_net[c][2]), id=c) for c in chosen]
    if not write:
        return decision, L[2:]
    json.dump({"decision": decision, "shortlist": short, "written": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())},
              open(os.path.join(OUT, "engine_shortlist.json"), "w"), indent=1, default=int)
    cols = ["id", "batch", "target", "combo", "fa", "ta", "fb", "tb", "neutral", "regime", "horizon", "sign", "odd_t", "even_t", "disc_sr", "val_t", "val_sr"]
    if len(P):
        L += ["Validation passers (top 25 by validation t):", "", P[cols].head(25).round(2).to_markdown(index=False), ""]
        L.append(f"Frozen shortlist for the lockbox (de-correlated, max 10): ids {chosen}")
    L += ["", "## Log", "", "```", *LOG, "```"]
    open(os.path.join(OUT, "engine_summary.md"), "w").write("\n".join(L))
    print("\n".join(L[:40]))
    return decision, L[2:]


def lockbox():
    S = json.load(open(os.path.join(OUT, "engine_shortlist.json")))
    if S["decision"] != "CONTINUE":
        note("Engine decision was BIN: the lockbox stays closed (PREREG49).")
        open(os.path.join(OUT, "engine_lockbox.md"), "w").write("Lockbox not opened: engine decision BIN.\n")
        return
    E = build("2099-12-31")
    idx = E.months
    lock = np.asarray(idx >= LOCK_START)
    L = ["# PREREG49 lockbox (opened once)", "", f"Lockbox months: {idx[lock][0]:%Y-%m} to {idx[lock][-1]:%Y-%m}", ""]
    nets, res = [], []
    for h in S["shortlist"]:
        W = E.weights(h)
        g, c, lv = E.pnl(h, W)
        st = E.stats(g, c, lv, lock, h["sign"], 3 + h["horizon"])
        if st is None or st["n"] < 36:
            res.append(dict(id=h["id"], t=np.nan, years=np.nan, S=np.nan, verdict="UNDETERMINED (under 36 months)"))
            continue
        yrs = st["n"] / 12
        Sv, lo, hi = st["t"] / math.sqrt(yrs), (st["t"] - 1.645) / math.sqrt(yrs), (st["t"] + 1.645) / math.sqrt(yrs)
        # Amendment 1: empirical p from 500 shifts of the rule's own weights within its live span
        rng = np.random.default_rng(h["id"])
        f0 = np.flatnonzero(np.abs(W).sum(1) > 0)[0]
        nulls = []
        for _ in range(500):
            Wn = W.copy()
            Wn[f0:] = np.roll(W[f0:], int(rng.integers(12, len(W) - f0 - 12)), axis=0)
            gn, cn, ln = E.pnl(h, Wn)
            sn = E.stats(gn, cn, ln, lock, h["sign"], 3 + h["horizon"])
            if sn is not None and np.isfinite(sn["t"]):
                nulls.append(sn["t"])
        p_emp = (1 + sum(x >= st["t"] for x in nulls)) / (1 + len(nulls))
        verdict = "CONTINUE" if Sv >= 0.5 and lo > 0 and p_emp < 0.05 else ("REJECT" if hi < 0.5 else "UNDETERMINED")
        res.append(dict(id=h["id"], spec=key(h), t=st["t"], years=yrs, S=Sv, lo=lo, hi=hi, raw_sharpe=st["raw_sr"], p=p_emp,
                        null_t_95=np.percentile(nulls, 95) if nulls else np.nan, verdict=verdict))
        nets.append(pd.Series(st["net"]))
    R = pd.DataFrame(res)
    if "p" in R:
        order = R.p.fillna(1).sort_values().index
        k = len(order)
        R["holm_p"] = np.nan
        run_max = 0
        for j, i in enumerate(order):
            run_max = max(run_max, min(1, (k - j) * R.p.fillna(1)[i]))
            R.loc[i, "holm_p"] = run_max
    L += [R.round(3).to_markdown(index=False), ""]
    if nets:
        P = pd.concat(nets, axis=1).mean(axis=1)
        sr = P.mean() / P.std() * math.sqrt(12)
        L.append(f"Equal-weight shortlist portfolio, lockbox net Sharpe {sr:.2f} against the 1.3 benchmark.")
    open(os.path.join(OUT, "engine_lockbox.md"), "w").write("\n".join(L + ["", "```", *LOG, "```"]))
    print("\n".join(L))


if __name__ == "__main__":
    {"calibrate": calibrate, "run": run, "lockbox": lockbox, "all": lambda: (calibrate(), run())}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
