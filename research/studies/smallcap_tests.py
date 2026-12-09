"""Pre-registered small-cap forced-move tests. Rules are in research/prereg/PREREG01.md.

    python research/studies/smallcap_tests.py <cache_dir> <vix_csv> --stage explore
    python research/studies/smallcap_tests.py <cache_dir> <vix_csv> --stage validate
    (the vault needs --stage vault --open-vault and is meant to be run once)

<cache_dir> holds Open/High/Low/Close/Volume.pkl: date x ticker frames.
"""
import argparse
import csv
import datetime
import os

import numpy as np
import pandas as pd

SPLITS = {"explore": ("2005-01-01", "2010-12-31"),
          "validate": ("2011-01-01", "2014-12-31"),
          "vault": ("2015-01-01", "2017-11-10")}
CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
LOG = os.path.join(HERE, "reports", "attempts.csv")


def nw_t(x, lags):
    """t-stat of the mean with a Newey-West correction for overlapping holds."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 10:
        return np.nan, np.nan
    d = x - x.mean()
    var = d @ d / n
    for l in range(1, min(lags, n - 1) + 1):
        var += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    se = np.sqrt(max(var, 1e-18) / n)
    return x.mean() / se, se


class Panel:
    def __init__(self, cache, vix_csv):
        O, H, L, C, V = (pd.read_pickle(os.path.join(cache, f"{c}.pkl")).astype("float64")
                         for c in ("Open", "High", "Low", "Close", "Volume"))
        O = O.mask((O <= 0) | (O > H * 1.001) | (O < L * 0.999))
        C = C.mask(C <= 0)
        self.O, self.C = O, C
        self.ret = C / C.shift(1) - 1
        self.gap = O / C.shift(1) - 1
        adv = (C * V).rolling(60, min_periods=40).median().shift(1)
        hist = C.notna().cumsum().shift(1)
        self.uni = (C.shift(1) >= 2) & (adv >= 5e5) & (adv <= 2e7) & (hist >= 250)
        mkt = self.ret.where(self.uni).mean(axis=1)
        self.adj = self.ret.sub(mkt, axis=0)
        self.usual = self.adj.rolling(60, min_periods=40).std().shift(1)
        self.z = self.adj / self.usual
        share = self.gap / self.ret
        self.intraday = share < 0.3
        vix = pd.read_csv(vix_csv, parse_dates=["DATE"]).set_index("DATE")["CLOSE"]
        self.vix = vix.reindex(C.index).ffill()
        self._fwd = {}

    def fwd(self, k, delay=0):
        """Hedged return: enter open of day t+1+delay, exit close of day t+k+delay."""
        key = (k, delay)
        if key not in self._fwd:
            f = self.C.shift(-(k + delay)) / self.O.shift(-(1 + delay)) - 1
            self._fwd[key] = f.sub(f.where(self.uni).mean(axis=1), axis=0)
        return self._fwd[key]

    def events(self, side, size=3.0):
        if side == "drop":
            return self.uni & (self.z <= -size) & (self.ret <= -0.05)
        return self.uni & (self.z >= size) & (self.ret >= 0.05)


def measure(p, mask, sign, k, period, delay=0):
    x = (p.fwd(k, delay) * sign).where(mask).loc[period[0]:period[1]]
    n = int(x.notna().sum().sum())
    daily = x.mean(axis=1).dropna()
    if len(daily) < 10:
        return dict(n=n, days=len(daily), mean=np.nan, median=np.nan, t=np.nan, mde=np.nan,
                    pos_years=np.nan, years="", drop_best=np.nan)
    t, se = nw_t(daily.to_numpy(), k)
    cnt = x.notna().sum(axis=1).groupby(x.index.year).sum()
    yr = daily.groupby(daily.index.year).mean()
    ok = yr[cnt.reindex(yr.index) >= 20]
    best = yr.idxmax()
    return dict(n=n, days=len(daily), mean=daily.mean() * 1e4, t=t, mde=2.8 * se * 1e4,
                median=float(np.nanmedian(x.to_numpy())) * 1e4,
                pos_years=float((ok > 0).mean()) if len(ok) else np.nan,
                years="  ".join(f"{y}:{v*1e4:+.0f}({int(cnt[y])})" for y, v in yr.items()),
                drop_best=daily[daily.index.year != best].mean() * 1e4)


def show(label, m):
    print(f"   {label:44s} events {m['n']:6d}  mean {m['mean']:+7.0f} bps  median {m['median']:+6.0f}  "
          f"t={m['t']:5.2f}  could-detect >= {m['mde']:.0f} bps")


def log(stage, name, spec, m, passed):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["when_utc", "stage", "hypothesis", "spec", "events", "mean_bps", "t", "passed"])
        w.writerow([datetime.datetime.utcnow().isoformat(timespec="seconds"), stage, name, spec,
                    m.get("n", ""), f"{m.get('mean', float('nan')):.1f}", f"{m.get('t', float('nan')):.2f}", passed])


def run(p, stage):
    period = SPLITS[stage]
    hi, lo = (p.vix >= 25).to_numpy()[:, None], (p.vix < 25).to_numpy()[:, None]
    drop, jump = p.events("drop"), p.events("jump")
    intr, gapd = p.intraday, ~p.intraday
    u = p.uni.loc[period[0]:period[1]]
    print(f"STAGE {stage}: {period[0]} to {period[1]}   universe {int(u.sum(axis=1).median())} stocks/day (median), "
          f"stressed days {int((p.vix.loc[period[0]:period[1]] >= 25).sum())} of {len(u)}\n")
    verdicts = []

    print("H2  Buy drops, enter next open, hold 5 days, hedged")
    a = measure(p, drop & intr & hi, 1, 5, period); show("H2a intraday drop, stressed day", a)
    b = measure(p, drop & intr & lo, 1, 5, period); show("     intraday drop, calm day", b)
    c = measure(p, drop & gapd & hi, 1, 5, period); show("     gap drop, stressed day", c)
    print(f"   H2a by year (bps, events): {a['years']}")
    ok_a = bool(a["mean"] >= 150 and a["t"] >= 2.5 and a["pos_years"] >= 0.6)
    ok_b = bool(a["mean"] - b["mean"] >= 75)
    ok_c = bool(a["mean"] > c["mean"])
    verdicts += [("H2a buy intraday drops on stressed days", ok_a,
                  f"{a['mean']:+.0f} bps, t={a['t']:.2f}, positive in {a['pos_years']:.0%} of years; need >=150, t>=2.5, >=60%"),
                 ("H2b stress matters", ok_b, f"stressed {a['mean']:+.0f} vs calm {b['mean']:+.0f} bps; need gap >= 75"),
                 ("H2c no-news stand-in matters", ok_c, f"intraday {a['mean']:+.0f} vs gap {c['mean']:+.0f} bps")]
    log(stage, "H2a", "drop z3 intraday VIX>=25 hold5", a, ok_a)
    log(stage, "H2b", "calm comparison", b, ok_b)
    log(stage, "H2c", "gap comparison", c, ok_c)

    print("\nH3  Short jumps, enter next open, hold 5 days, hedged (borrow cost not included)")
    j = measure(p, jump & intr, -1, 5, period); show("H3 intraday jump, all days", j)
    jg = measure(p, jump & gapd, -1, 5, period); show("    gap jump, all days", jg)
    print(f"   H3 by year (bps, events): {j['years']}")
    ok_j = bool(j["mean"] >= 150 and j["t"] >= 2.5 and j["pos_years"] >= 0.6)
    verdicts.append(("H3 short intraday jumps", ok_j,
                     f"{j['mean']:+.0f} bps, t={j['t']:.2f}, positive in {j['pos_years']:.0%} of years; need >=150, t>=2.5, >=60%"))
    log(stage, "H3", "jump z3 intraday all days hold5", j, ok_j)

    print("\nH1  Daily small-cap snap-back portfolio (information only)")
    s = p.adj.shift(1).where(p.uni)
    dm = s.sub(s.mean(axis=1), axis=0)
    w = -dm.div(dm.abs().sum(axis=1) / 2, axis=0)
    oo = (p.O.shift(-1) / p.O - 1)
    R = (w * oo).sum(axis=1, min_count=50).loc[period[0]:period[1]].dropna()
    v = p.vix.shift(1).reindex(R.index)
    X = np.column_stack([np.ones(len(R)), v.to_numpy()])
    beta = np.linalg.lstsq(X, R.to_numpy(), rcond=None)[0]
    resid = R.to_numpy() - X @ beta
    se = np.sqrt(resid @ resid / (len(R) - 2) / ((v - v.mean()) ** 2).sum())
    print(f"   all days {R.mean()*1e4:+.0f} bps/day (t={nw_t(R.to_numpy(), 5)[0]:.2f});  "
          f"VIX>=25 {R[v >= 25].mean()*1e4:+.0f} bps/day (n={int((v >= 25).sum())});  "
          f"VIX<25 {R[v < 25].mean()*1e4:+.0f} bps/day;  slope t={beta[1]/se:.2f}")
    verdicts.append(("H1 snap-back return rises with VIX (info)", bool(beta[1] / se > 2), f"slope t={beta[1]/se:.2f}"))
    log(stage, "H1", "daily reversal vs VIX", dict(n=len(R), mean=R.mean() * 1e4, t=beta[1] / se), bool(beta[1] / se > 2))

    if stage == "explore":
        print("\nROBUSTNESS (explore set only)")
        d = measure(p, drop & intr & hi, 1, 5, period, delay=1); show("H2a entering one day late", d)
        print(f"   H2a without its best year: {a['drop_best']:+.0f} bps")
        d3 = measure(p, jump & intr, -1, 5, period, delay=1); show("H3 entering one day late", d3)
        print(f"   H3 without its best year: {j['drop_best']:+.0f} bps")
        print("   H2a neighbours (mean bps / t):")
        for size in (2.5, 3.0, 3.5):
            row = []
            for k in (3, 5, 10):
                for thr in (20, 25, 30):
                    m = measure(p, p.events("drop", size) & intr & (p.vix >= thr).to_numpy()[:, None], 1, k, period)
                    row.append(f"h{k}/v{thr}: {m['mean']:+5.0f}/{m['t']:4.1f}")
            print(f"     size {size}:  " + "   ".join(row))

    print("\n" + "=" * 78)
    for name, ok, detail in verdicts:
        print(f"{'PASS' if ok else 'FAIL'}  {name}\n      {detail}")
    print("=" * 78)
    print("Bias: survivors only (flatters buying drops, worst in early years). No real news filter.\n"
          "Returns are before the ~100 bps round-trip cost and before borrow fees on shorts.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache")
    ap.add_argument("vix")
    ap.add_argument("--stage", choices=list(SPLITS), default="explore")
    ap.add_argument("--open-vault", action="store_true")
    a = ap.parse_args()
    if a.stage == "vault" and not a.open_vault:
        raise SystemExit("The vault is opened once, for one validated strategy. Add --open-vault if that is now.")
    run(Panel(a.cache, a.vix), a.stage)
