"""Explore-only: how the liquid snap-back varies with VIX level, and a beta-matched hedge.
    python research/studies/liquid_gradient.py <cache_dir> <vix_csv>
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallcap_tests import Panel, SPLITS, nw_t, log
from liquid_snapback import build

p = Panel(sys.argv[1], sys.argv[2]); p.cache = sys.argv[1]
per = SPLITS["explore"]
uni, losers, fwd = build(p)
f, mk = fwd()
D = f.where(losers).loc[per[0]:per[1]].mean(axis=1).dropna()
v = p.vix.reindex(D.index)
print("VIX bucket      days   bps    t")
for lo, hi in ((0, 15), (15, 20), (20, 25), (25, 30), (30, 40), (40, 999)):
    d = D[(v >= lo) & (v < hi)]
    if len(d) > 10:
        print(f"  {lo:>3}-{hi:<4} {len(d):6d} {d.mean()*1e4:+6.0f} {nw_t(d.to_numpy(),5)[0]:5.2f}")
for thr in (20, 22):
    d = D[v >= thr]
    print(f"VIX>={thr}: {d.mean()*1e4:+.0f} bps, t={nw_t(d.to_numpy(),5)[0]:.2f}, days={len(d)}; "
          + "  ".join(f"{y}:{g.mean()*1e4:+.0f}({len(g)})" for y, g in d.groupby(d.index.year)))
    log("explore", "X4", f"liquid losers decile VIX>={thr} hold5", dict(n=len(d), mean=d.mean()*1e4, t=nw_t(d.to_numpy(),5)[0]), "exploratory")

# beta-matched hedge: each stock's beta to the universe from the prior 120 days
mret = p.ret.where(uni).mean(axis=1)
cov = p.ret.rolling(120, min_periods=80).cov(mret)
beta = cov.div(mret.rolling(120, min_periods=80).var(), axis=0).shift(1).clip(0, 3)
raw = (p.C.shift(-5) / p.O.shift(-1) - 1).where(uni)
fb = raw - beta.mul(raw.mean(axis=1), axis=0)
Db = fb.where(losers).loc[per[0]:per[1]].mean(axis=1).dropna()
bl = beta.where(losers).loc[per[0]:per[1]].mean(axis=1)
for thr in (20, 25):
    d = Db[v.reindex(Db.index) >= thr]
    m = mk.reindex(d.index)
    print(f"beta-matched hedge, VIX>={thr}: {d.mean()*1e4:+.0f} bps, t={nw_t(d.to_numpy(),5)[0]:.2f}, days={len(d)}; "
          f"mkt up {d[m>0].mean()*1e4:+.0f}, mkt down {d[m<=0].mean()*1e4:+.0f}; avg loser beta {bl.reindex(d.index).mean():.2f}; "
          + "  ".join(f"{y}:{g.mean()*1e4:+.0f}" for y, g in d.groupby(d.index.year)))
    log("explore", "X5", f"liquid losers decile beta-matched hedge VIX>={thr} hold5", dict(n=len(d), mean=d.mean()*1e4, t=nw_t(d.to_numpy(),5)[0]), "exploratory")
se390 = D[v >= 25].mean() / nw_t(D[v >= 25].to_numpy(), 5)[0]
for st in ("validate", "vault"):
    vv = p.vix.loc[SPLITS[st][0]:SPLITS[st][1]]
    for thr in (20, 25):
        k = int((vv >= thr).sum())
        print(f"{st} VIX>={thr}: {k} days; detectable at t=2 about {2*se390*np.sqrt(390/k)*1e4:.0f} bps")
