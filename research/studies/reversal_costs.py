"""One-week reversal at a grid of costs. Rules: research/prereg/PREREG23.md.
    python research/studies/reversal_costs.py local <cache_dir>      (2005-2017, Kaggle)
    python research/studies/reversal_costs.py fetch                  (2018 on, GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
from battery import BORROW, Data, nw_t  # noqa: E402

COSTS = [1, 2, 3, 5, 10]
PRIMARY = 3


def members(index, cols):
    m = pd.read_csv(os.path.join(HERE, "data", "spx_membership.csv.gz"), parse_dates=["date"])
    up = {str(c).upper(): c for c in cols}
    M = pd.DataFrame(False, index=sorted(m.date), columns=cols)
    for r in m.itertuples():
        M.loc[r.date, [up[t] for t in r.tickers.split(",") if t in up]] = True
    return M.reindex(index, method="ffill").fillna(False).astype(bool)


def weights(d, uni):
    adj = d.ret.sub(d.ret.where(uni).mean(axis=1), axis=0)
    return d.ls((-adj.rolling(5).sum()).where(uni)).rolling(5).mean()


def stats(x, mkt):
    X = np.column_stack([np.ones(len(mkt)), mkt.fillna(0).to_numpy()])
    b = np.linalg.lstsq(X, x.to_numpy(), rcond=None)[0]
    a = x.to_numpy() - b[1] * mkt.fillna(0).to_numpy()
    yr = x.groupby(x.index.year).sum()
    cum = (1 + x).cumprod()
    return dict(ret=x.mean() * 252, alpha=a.mean() * 252, t=nw_t(a), sharpe=x.mean() / x.std() * np.sqrt(252), dd=(cum / cum.cummax() - 1).min(),
                pos=int((yr > 0).sum()), nyr=len(yr), years=(x.index[-1] - x.index[0]).days / 365.25, by_year=yr)


def verdict(t, years):
    s, lo, hi = t / np.sqrt(years), (t - 1.645) / np.sqrt(years), (t + 1.645) / np.sqrt(years)
    return s, lo, hi, ("REJECT" if hi < 0.5 else ("CONTINUE" if (s >= 0.5 and lo > 0) else "UNDETERMINED"))


def run(d, periods, tag):
    rows, L = [], []
    for uni_name, uni in (("all liquid shares", d.uni), ("index members only", d.uni & members(d.C.index, d.C.columns))):
        w = weights(d, uni)
        h = w.shift(2).fillna(0.0)
        gross = (h * d.ret.fillna(0.0)).sum(axis=1)
        turn = (h - h.shift(1)).abs().sum(axis=1)
        short = h.clip(upper=0).abs().sum(axis=1)
        mkt = d.ret.where(uni).mean(axis=1)
        for label, lo, hi in periods:
            g, tn, sh, mk = (s.loc[lo:hi] for s in (gross, turn, short, mkt))
            if len(g) < 200 or uni.loc[lo:hi].sum(axis=1).median() < 50:
                continue
            L += [f"### {label}, {uni_name}: about {int(uni.loc[lo:hi].sum(axis=1).median())} shares a day, turnover {tn.mean()*126:.0f}x a year", "",
                  "| Cost each way | Return a year | Beyond market | t | Sharpe | Worst fall | Years positive |", "|---|---|---|---|---|---|---|"]
            s0 = stats(g, mk)
            L.append(f"| none | {s0['ret']*100:+.1f}% | {s0['alpha']*100:+.1f}% | {s0['t']:.2f} | {s0['sharpe']:.2f} | {s0['dd']*100:.0f}% | {s0['pos']}/{s0['nyr']} |")
            for c in COSTS:
                s = stats(g - tn * c / 1e4 - sh * BORROW, mk)
                L.append(f"| {c} bps{' (primary)' if c == PRIMARY else ''} | {s['ret']*100:+.1f}% | {s['alpha']*100:+.1f}% | {s['t']:.2f} | {s['sharpe']:.2f} | {s['dd']*100:.0f}% | {s['pos']}/{s['nyr']} |")
                rows.append(dict(period=label, universe=uni_name, cost=c, t=s["t"], years=s["years"], alpha=s["alpha"], sharpe=s["sharpe"], dd=s["dd"]))
                if c == PRIMARY:
                    by = s["by_year"]
            L += ["", f"At {PRIMARY} bps, by year (%): " + "  ".join(f"{y}:{v*100:+.0f}" for y, v in by.items()), ""]
    res = pd.DataFrame(rows)
    res.round(5).to_csv(os.path.join(OUT, f"reversal_{tag}.csv"), index=False)
    return L, res


def decide(res, fresh):
    L = ["## Decision at 3 bps each way (return beyond the market)", "", "| Sample | Universe | t | Years | Sharpe | 90% range | Verdict |", "|---|---|---|---|---|---|---|"]
    r = res[res.cost == PRIMARY]
    for uni in r.universe.unique():
        x = r[r.universe == uni]
        for name, sub in [(p, x[x.period == p]) for p in x.period.unique()] + [("Fresh periods together", x[x.period.isin(fresh)]), ("All periods together", x)]:
            if sub.empty:
                continue
            yrs = sub.years.sum()
            t = (sub.t * np.sqrt(sub.years)).sum() / np.sqrt(yrs)
            s, lo, hi, v = verdict(t, yrs)
            L.append(f"| {name} | {uni} | {t:.2f} | {yrs:.1f} | {s:+.2f} | {lo:+.2f} to {hi:+.2f} | {v} |")
    return L


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    FRESH = ["2011-2017", "2023 on"]
    if sys.argv[1] == "local":
        frames = [pd.read_pickle(os.path.join(sys.argv[2], f"{c}.pkl")).astype("float64") for c in ("Open", "Close", "Volume")]
        d = Data(*frames)
        L, res = run(d, [("2005-2010", "2005-01-01", "2010-12-31"), ("2011-2017", "2011-01-01", "2017-12-31")], "local")
        text = "\n".join(["## One-week reversal at a grid of costs: 2005-2017 (Kaggle, survivors only)", ""] + L + decide(res, FRESH))
        open(os.path.join(OUT, "reversal_local.md"), "w").write(text + "\n")
    else:
        from funding_tests import fetch_prices
        tickers = [t.strip() for t in open(os.path.join(HERE, "data", "spx_members_2017_on.txt")) if t.strip()]
        O, C, V, missing = fetch_prices(tickers)
        d = Data(O, C, V.astype("float64"))
        L, res = run(d, [("2018-2022", "2018-01-01", "2022-12-31"), ("2023 on", "2023-01-01", "2099-12-31")], "fetch")
        allr = pd.concat([pd.read_csv(os.path.join(OUT, "reversal_local.csv")), res], ignore_index=True)
        text = "\n".join([f"## One-week reversal at a grid of costs: 2018 on (Yahoo, {C.shape[1]} tickers, {len(missing)} unavailable)", ""] + L + decide(allr, FRESH))
        open(os.path.join(OUT, "reversal_fetch.md"), "w").write(text + "\n")
    print(text)
