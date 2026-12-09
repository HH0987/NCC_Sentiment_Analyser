"""Battery of published strategies. Rules: research/prereg/PREREG03.md.

    python research/studies/battery.py <cache_dir> --stage explore
    python research/studies/battery.py <cache_dir> --stage validate --only S1,S7
"""
import argparse
import csv
import datetime
import os

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
SPLITS = {"explore": ("2005-01-01", "2010-12-31"), "validate": ("2011-01-01", "2014-12-31"),
          "fresh_screen": ("2018-01-01", "2022-12-31"), "fresh_confirm": ("2023-01-01", "2026-12-31")}
MIN_YEARS = {"explore": 4, "validate": 3, "fresh_screen": 3, "fresh_confirm": 3}
C_STOCK, C_INDEX, BORROW = 0.0010, 0.0001, 0.005 / 252


def nw_t(x, lags=5):
    x = np.asarray(x, dtype=float)
    n = len(x)
    d = x - x.mean()
    var = d @ d / n
    for l in range(1, lags + 1):
        var += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / np.sqrt(max(var, 1e-18) / n)


class Data:
    def __init__(self, O, C, V):
        O, C = O.mask(O <= 0), C.mask(C <= 0)
        adv = (C * V).rolling(60, min_periods=40).median().shift(1)
        hist = C.notna().cumsum().shift(1)
        uni = (C.shift(1) >= 5) & (adv >= 2e7) & (hist >= 250)
        keep = uni.any(axis=0)
        self.O, self.C, self.V, self.uni = O.loc[:, keep], C.loc[:, keep], V.loc[:, keep], uni.loc[:, keep]
        self.ret = self.C / self.C.shift(1) - 1
        self.ret = self.ret.mask(self.ret > 3)
        self.mkt = self.ret.where(self.uni).mean(axis=1)
        idx = self.C.index
        m = pd.Series(idx.month, index=idx)
        self.month_end = (m != m.shift(-1)).to_numpy().copy()
        self.month_end[-1] = False

    def monthly(self, sig):
        s = sig.where(self.uni)
        s = s[self.month_end]
        return s.reindex(sig.index, method="ffill", limit=25)

    def ls(self, sig, q=0.2):
        r = sig.rank(axis=1, pct=True)
        L, S = (r >= 1 - q).astype(float), (r <= q).astype(float)
        ok = (L.sum(axis=1) >= 10) & (S.sum(axis=1) >= 10)
        w = L.div(L.sum(axis=1), axis=0) - S.div(S.sum(axis=1), axis=0)
        return w.where(ok, 0.0).fillna(0.0)

    def run_w(self, w, cost=C_STOCK, borrow=True):
        """Weights known at close t are traded at close t+1 and earn from t+2."""
        h = w.shift(2).fillna(0.0)
        gross = (h * self.ret.fillna(0.0)).sum(axis=1)
        turn = (h - h.shift(1)).abs().sum(axis=1)
        net = gross - turn * cost - (h.clip(upper=0).abs().sum(axis=1) * BORROW if borrow else 0.0)
        return gross, net, turn


def strategies(d):
    out = {}
    C, O, V, ret, uni, mkt = d.C, d.O, d.V, d.ret, d.uni, d.mkt
    r = ret.where(uni | uni.shift(-1).fillna(False))

    def monthly_ls(sig):
        return d.run_w(d.ls(d.monthly(sig)))

    out["S1 momentum 12-1"] = monthly_ls(C.shift(21) / C.shift(252) - 1)
    out["S2 momentum 12-7"] = monthly_ls(C.shift(126) / C.shift(252) - 1)
    g, n, t = out["S1 momentum 12-1"]
    scale = (0.12 / (g.rolling(126, min_periods=60).std() * np.sqrt(252))).shift(2).clip(upper=3)
    out["S3 momentum, constant risk"] = (g * scale, n * scale, t * scale)
    out["S4 reversal 1 month"] = monthly_ls(-(C / C.shift(21) - 1))
    tgt = d.ls((-(C / C.shift(5) - 1)).where(uni))
    out["S5 reversal 1 week"] = d.run_w(tgt.rolling(5).mean())
    vol = ret.rolling(252, min_periods=120).std()
    out["S6 low volatility"] = monthly_ls(-vol)
    cov = ret.rolling(252, min_periods=120).cov(mkt)
    beta = cov.div(mkt.rolling(252, min_periods=120).var(), axis=0)
    bm = d.monthly(beta)
    rk = bm.rank(axis=1, pct=True)
    L, S = (rk <= 0.2), (rk >= 0.8)
    bl = bm.where(L).mean(axis=1).clip(lower=0.3)
    bs = bm.where(S).mean(axis=1).clip(lower=0.3)
    w = (L.astype(float).div(L.sum(axis=1), axis=0).div(bl, axis=0)
         - S.astype(float).div(S.sum(axis=1), axis=0).div(bs, axis=0)).fillna(0.0)
    out["S7 betting against beta"] = d.run_w(w)
    resid = ret - beta.shift(1).mul(mkt, axis=0)
    out["S8 low specific volatility"] = monthly_ls(-resid.rolling(21, min_periods=15).std())
    out["S9 avoid lottery stocks (MAX)"] = monthly_ls(-ret.rolling(21, min_periods=15).max())
    out["S10 near 52-week high"] = monthly_ls(C / C.rolling(252, min_periods=120).max())
    q9 = V.rolling(50, min_periods=30).quantile(0.9).shift(1)
    q1 = V.rolling(50, min_periods=30).quantile(0.1).shift(1)
    score = ((V > q9).astype(float) - (V < q1).astype(float)).rolling(20).sum()
    out["S11 high-volume premium"] = d.run_w(d.ls(score.where(uni) + ret.rank(axis=1, pct=True) * 1e-6))
    adj = ret.sub(mkt, axis=0)
    z = adj / adj.rolling(60, min_periods=40).std().shift(1)
    news = (z.abs() >= 3) & (V >= 3 * V.rolling(50, min_periods=30).mean().shift(1)) & uni
    sc = (np.sign(adj).where(news, 0.0)).rolling(20).sum()
    L, S = (sc > 0).astype(float), (sc < 0).astype(float)
    ok = (L.sum(axis=1) >= 5) & (S.sum(axis=1) >= 5)
    w = (L.div(L.sum(axis=1), axis=0) - S.div(S.sum(axis=1), axis=0)).where(ok, 0.0).fillna(0.0)
    out["S12 drift after news-like days"] = d.run_w(w)

    # S13: overnight winners, bought at the close, sold at the next open (signal uses overnight returns up to today)
    on = (O / C.shift(1) - 1).mask(lambda x: x.abs() > 0.5)
    w = d.ls(on.rolling(21, min_periods=15).mean().where(uni), q=0.1)
    nxt = on.shift(-1)
    g = (w * nxt.fillna(0.0)).sum(axis=1)
    t = w.abs().sum(axis=1) * 2
    out["S13 overnight winners overnight"] = (g, g - t * C_STOCK, t)
    # S14: fade the opening gap, open to close
    gz = on / adj.rolling(60, min_periods=40).std().shift(1)
    intr = (C / O - 1)
    L, S = ((gz <= -2) & uni).astype(float), ((gz >= 2) & uni).astype(float)
    ok = (L.sum(axis=1) >= 5) & (S.sum(axis=1) >= 5)
    w = (L.div(L.sum(axis=1), axis=0) - S.div(S.sum(axis=1), axis=0)).where(ok, 0.0).fillna(0.0)
    g = (w * intr.fillna(0.0)).sum(axis=1)
    t = w.abs().sum(axis=1) * 2
    out["S14 fade opening gap (optimistic)"] = (g, g - t * C_STOCK, t)

    # market timing
    mon = on.where(uni).mean(axis=1)
    pos = pd.Series(1.0, index=mkt.index)
    out["M1 market overnight only"] = (mon, mon - 2 * C_INDEX, pos * 2)
    idx = mkt.index
    m = pd.Series(idx.month, index=idx)
    tom = ((m != m.shift(-1)) | (m != m.shift(1)) | (m != m.shift(2)) | (m != m.shift(3))).astype(float)
    g = mkt * tom
    t = (tom - tom.shift(1)).abs().fillna(0)
    out["M2 turn of the month"] = (g, g - t * C_INDEX, t)
    level = (1 + mkt.fillna(0)).cumprod()
    p = (level > level.rolling(200).mean()).astype(float).shift(2).fillna(0)
    t = (p - p.shift(1)).abs().fillna(0)
    out["M3 200-day trend filter"] = (mkt * p, mkt * p - t * C_INDEX, t)
    iv = 1 / mkt.rolling(21).var()
    p = (iv / iv.expanding(250).mean()).shift(2).clip(upper=3).fillna(0)
    t = (p - p.shift(1)).abs().fillna(0)
    out["M4 volatility-managed market"] = (mkt * p, mkt * p - t * C_INDEX, t)
    return out


def report(name, g, n, turn, mkt, period, min_years):
    g, n, turn, mk = (s.loc[period[0]:period[1]].fillna(0.0) for s in (g, n, turn, mkt))
    X = np.column_stack([np.ones(len(mk)), mk.fillna(0).to_numpy()])
    b = np.linalg.lstsq(X, n.to_numpy(), rcond=None)[0]
    alpha = n.to_numpy() - b[1] * mk.fillna(0).to_numpy()
    ta = nw_t(alpha)
    yr = n.groupby(n.index.year).sum()
    cum = (1 + n).cumprod()
    dd = (cum / cum.cummax() - 1).min()
    sh = lambda x: x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan
    ok = bool(ta >= 2.0 and (yr > 0).sum() >= min_years)
    return dict(name=name, gross=g.mean() * 252, net=n.mean() * 252, alpha=alpha.mean() * 252, t=ta, beta=b[1],
                sharpe_g=sh(g), sharpe_n=sh(n), pos=int((yr > 0).sum()), nyr=len(yr), dd=dd, turn=turn.mean(), ok=ok,
                years=" ".join(f"{y % 100:02d}:{v * 100:+.0f}" for y, v in yr.items()))


def main(cache, stage, only=None, frames=None):
    if frames is None:
        frames = [pd.read_pickle(os.path.join(cache, f"{c}.pkl")).astype("float64") for c in ("Open", "Close", "Volume")]
    d = Data(*frames)
    period = SPLITS[stage]
    res = []
    for name, (g, n, t) in strategies(d).items():
        if only and name.split()[0] not in only:
            continue
        res.append(report(name, g, n, t, d.mkt, period, MIN_YEARS[stage]))
    print(f"STAGE {stage} {period[0]}..{period[1]}  universe {int(d.uni.loc[period[0]:period[1]].sum(axis=1).median())}/day\n")
    print(f"{'strategy':36s} {'gross':>6s} {'net':>6s} {'alpha':>6s} {'t':>5s} {'beta':>5s} {'Sh.net':>6s} {'yrs+':>5s} {'maxDD':>6s} {'turn/d':>6s}  gate  net % by year")
    for r in res:
        print(f"{r['name']:36s} {r['gross']*100:+6.1f} {r['net']*100:+6.1f} {r['alpha']*100:+6.1f} {r['t']:5.2f} {r['beta']:+5.2f} "
              f"{r['sharpe_n']:6.2f} {r['pos']:>2d}/{r['nyr']:<2d} {r['dd']*100:6.0f} {r['turn']:6.2f}  {'PASS' if r['ok'] else 'fail'}  {r['years']}")
    with open(os.path.join(HERE, "reports", "attempts.csv"), "a", newline="") as f:
        w = csv.writer(f)
        now = datetime.datetime.utcnow().isoformat(timespec="seconds")
        for r in res:
            w.writerow([now, f"battery-{stage}", r["name"].split()[0], r["name"] + " (net alpha %/yr in mean_bps col)", "",
                        f"{r['alpha'] * 100:.1f}", f"{r['t']:.2f}", r["ok"]])
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache")
    ap.add_argument("--stage", choices=["explore", "validate"], default="explore")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    if a.stage == "validate" and not a.only:
        raise SystemExit("Validate runs only for strategies that cleared the explore gate: pass --only S1,S7,...")
    main(a.cache, a.stage, set(a.only.split(",")) if a.only else None)
