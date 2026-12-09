"""Liquid-stock weekly snap-back: kill-tests on the explore set.

    python research/studies/liquid_snapback.py <cache_dir> <vix_csv>

Rule under test (found in exploration, see RESULTS.md):
  universe  : close >= $2, 60-day median $ volume >= $20M, >= 250 days history
  signal    : worst tenth of the universe by prior 5-day hedged move
  condition : VIX close >= 25 that day
  trade     : buy next open, sell close 5 days after signal, hedged vs universe mean
Only the explore period is touched here.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallcap_tests import Panel, SPLITS, nw_t, log  # noqa: E402

LO_ADV = 2e7


def build(p):
    C, O = p.C, p.O
    V = pd.read_pickle(os.path.join(p.cache, "Volume.pkl")).astype("float64")
    adv = (C * V).rolling(60, min_periods=40).median().shift(1)
    hist = C.notna().cumsum().shift(1)
    uni = (C.shift(1) >= 2) & (adv >= LO_ADV) & (hist >= 250)
    r5 = C / C.shift(5) - 1
    r5 = r5.where(uni & (p.ret.abs().rolling(5).max() <= 0.2 * 5))
    r5h = r5.sub(r5.mean(axis=1), axis=0)
    rank = r5h.rank(axis=1, pct=True)
    losers = rank <= 0.10

    def fwd(k=5, delay=0):
        f = C.shift(-(k + delay)) / O.shift(-(1 + delay)) - 1
        f = f.where(uni)
        mk = f.mean(axis=1)
        return f.sub(mk, axis=0), mk
    return uni, losers, fwd


def daily(x, mask, period):
    return x.where(mask).loc[period[0]:period[1]].mean(axis=1)


def stats(d, lags=5):
    d = d.dropna()
    t, se = nw_t(d.to_numpy(), lags)
    return d.mean() * 1e4, t, len(d)


def main(cache, vix_csv):
    p = Panel(cache, vix_csv)
    p.cache = cache
    period = SPLITS["explore"]
    uni, losers, fwd = build(p)
    f, mk = fwd()
    stressed = (p.vix >= 25)
    D_all = daily(f, losers, period)                    # every day
    D = D_all[stressed.reindex(D_all.index)]
    base, t0, n0 = stats(D)
    print(f"BASE  losers on stressed days: {base:+.0f} bps, t={t0:.2f}, days={n0}, "
          f"universe {int(uni.loc[period[0]:period[1]].sum(axis=1).median())}/day")
    late, tl, _ = stats(daily(fwd(delay=1)[0], losers, period)[stressed.reindex(D_all.index)])
    print(f"      one day late: {late:+.0f} bps, t={tl:.2f}")

    rng = np.random.default_rng(7)

    # K1 random entry: same days, same number of names, picked at random
    fx = f.loc[period[0]:period[1]]
    ux = uni.loc[period[0]:period[1]].to_numpy()
    sx = stressed.reindex(fx.index).to_numpy()
    fa = fx.to_numpy()
    sims = []
    for _ in range(500):
        pick = (rng.random(fa.shape) <= 0.10) & ux
        d = np.nanmean(np.where(pick, fa, np.nan), axis=1)[sx]
        sims.append(np.nanmean(d))
    sims = np.array(sims) * 1e4
    print(f"K1 random entry on the same stressed days: mean {sims.mean():+.1f} bps, "
          f"95% range {np.percentile(sims, 2.5):+.0f} to {np.percentile(sims, 97.5):+.0f}; "
          f"real {base:+.0f}; share of random runs >= real: {(sims >= base).mean():.3f}")

    # K2 circular shift of the stress calendar
    Dv = D_all.dropna()
    s = stressed.reindex(Dv.index).to_numpy()
    dv = Dv.to_numpy()
    n = len(s)
    shifts = rng.integers(60, n - 60, size=2000)
    null = np.array([dv[np.roll(s, k)].mean() for k in shifts]) * 1e4
    print(f"K2 stress calendar shifted in time: null mean {null.mean():+.0f} bps, "
          f"95% range {np.percentile(null, 2.5):+.0f} to {np.percentile(null, 97.5):+.0f}; "
          f"real {base:+.0f}; share >= real: {(null >= base).mean():.3f}")
    calm, tc, nc = stats(D_all[~stressed.reindex(D_all.index)])
    print(f"   calm days: {calm:+.0f} bps, t={tc:.2f}, days={nc}")

    # K3 planted edge: add a known +50 bps to random names and recover it
    pick = (rng.random(fa.shape) <= 0.10) & ux
    planted = np.where(pick, fa + 0.005, np.nan)
    d = np.nanmean(planted, axis=1)[sx]
    print(f"K3 planted +50 bps on random names: recovered {np.nanmean(d)*1e4:+.0f} bps "
          f"(t={nw_t(d[~np.isnan(d)], 5)[0]:.2f})")

    # K4 is it just market rebound (beta)? regress the hedged trade on the market's move over the hold
    m = mk.reindex(D.dropna().index).to_numpy()
    y = D.dropna().to_numpy()
    X = np.column_stack([np.ones(len(m)), m])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ b
    ta, _ = nw_t(resid + b[0], 5)
    print(f"K4 market-rebound check: extra beta {b[1]:+.2f}; return left after removing it "
          f"{b[0]*1e4:+.0f} bps, t={ta:.2f}; market over the hold averaged {m.mean()*1e4:+.0f} bps")
    up = y[m > 0].mean() * 1e4
    dn = y[m <= 0].mean() * 1e4
    print(f"   when market rose over the hold: {up:+.0f} bps ({(m > 0).sum()} days); "
          f"when it fell: {dn:+.0f} bps ({(m <= 0).sum()} days)")

    # K5 survivorship: how many missing dead companies would erase it
    x = f.where(losers).loc[period[0]:period[1]][sx]
    trades = x.to_numpy()[~np.isnan(x.to_numpy())]
    mu = trades.mean()
    for loss in (-0.5, -0.8, -1.0):
        frac = mu / (mu - loss)
        print(f"K5 edge is zero if {frac:.1%} of trades were really missing companies that lost {loss:.0%}")
    print(f"   trades {len(trades)}, win rate {(trades > 0).mean():.0%}, median {np.median(trades)*1e4:+.0f} bps, "
          f"worst 1% {np.percentile(trades, 1):.0%}")

    # K6 clustering: non-overlapping weekly blocks and by stress episode
    blocks = D.dropna().groupby(pd.Grouper(freq="W")).mean().dropna()
    tb = blocks.mean() / (blocks.std(ddof=1) / np.sqrt(len(blocks)))
    print(f"K6 one number per calendar week: {blocks.mean()*1e4:+.0f} bps, t={tb:.2f}, weeks={len(blocks)}, "
          f"positive weeks {(blocks > 0).mean():.0%}")
    yr = D.dropna().groupby(D.dropna().index.year).agg(["mean", "count"])
    print("   by year: " + "  ".join(f"{y}:{r['mean']*1e4:+.0f}({int(r['count'])}d)" for y, r in yr.iterrows()))

    # power of the validate set, using the VIX calendar only (no returns read)
    for st in ("validate", "vault"):
        v = p.vix.loc[SPLITS[st][0]:SPLITS[st][1]]
        k = int((v >= 25).sum())
        by = (v >= 25).groupby(v.index.year).sum()
        sd = D.dropna().std()
        eff = max(k / 5, 1)
        print(f"POWER {st}: {k} stressed days ({dict(by)}); smallest edge detectable at t=2 is roughly "
              f"{2 * sd * np.sqrt(5) / np.sqrt(max(k,1)) * 1e4:.0f} bps")
    log("explore", "X3", "liquid $20M+ losers decile VIX>=25 hold5: kill-tests", dict(n=len(trades), mean=base, t=t0), "exploratory")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
