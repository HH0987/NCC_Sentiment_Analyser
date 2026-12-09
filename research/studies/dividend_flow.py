"""Dividend dates in single stocks. Rules: research/prereg/PREREG19.md.
    python research/studies/dividend_flow.py screen | confirm          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
SPLIT, COST = "2017-12-31", 0.0010


def nw_t(x, lags=5):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n, d = len(x), x - x.mean()
    v = (d @ d) / n
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (d[k:] @ d[:-k]) / n
    return x.mean() / np.sqrt(v / n) if v > 0 else 0.0


def fetch():
    import yfinance as yf
    tick = open(os.path.join(HERE, "data", "spx_members_2010_on.txt")).read().split()
    A, P, D = [], [], []
    for i in range(0, len(tick), 100):
        ch = tick[i:i + 100]
        y = [t.replace(".", "-") for t in ch]
        raw = yf.download(y, start="2009-06-01", auto_adjust=False, actions=True, progress=False, threads=True)
        ren = dict(zip(y, ch))
        for name, box in (("Adj Close", A), ("Close", P), ("Dividends", D)):
            if name in raw:
                box.append(raw[name].rename(columns=ren))
    cat = lambda b: pd.concat(b, axis=1).loc[:, lambda x: ~x.columns.duplicated()]
    A, P, D = cat(A), cat(P), cat(D)
    for x in (A, P, D):
        x.index = pd.to_datetime(x.index).tz_localize(None)
    keep = A.columns[A.notna().sum() > 250]
    return A[keep], P.reindex(columns=keep), D.reindex(columns=keep).fillna(0.0)


def membership(index, cols):
    m = pd.read_csv(os.path.join(HERE, "data", "spx_membership.csv.gz"), parse_dates=["date"])
    rows = {r.date: set(r.tickers.split(",")) for r in m.itertuples()}
    M = pd.DataFrame(False, index=sorted(rows), columns=cols)
    for dt, s in rows.items():
        M.loc[dt, [c for c in cols if c in s]] = True
    return M.reindex(index, method="ffill").fillna(False).astype(bool)


def any_shift(flag, shifts):
    out = pd.DataFrame(False, index=flag.index, columns=flag.columns)
    for k in shifts:
        out |= flag.shift(k, fill_value=False)
    return out


def leg(H, ret, elig, mkt, side=1):
    """Calendar-time portfolio: equal weight in every stock flagged in H, against the member average. Returns gross, net."""
    Hm = H & elig & ret.notna()
    n = Hm.sum(axis=1)
    w = Hm.div(n.where(n >= 5), axis=0).fillna(0.0)
    r = (w * ret.fillna(0.0)).sum(axis=1)
    on = (n >= 5).astype(float)
    gross = side * (r - mkt * on)
    turn = (w - w.shift(1).fillna(0.0)).abs().sum(axis=1)
    return gross, gross - turn * COST, n


def line(name, x, verdict=""):
    yr = x.groupby(x.index.year).sum()
    return f"| {name} | {x.mean()*252*100:+.1f}% | {nw_t(x):.2f} | {x.mean()/x.std()*np.sqrt(252):.2f} | {int((yr>0).sum())}/{len(yr)} | {verdict} |"


def main(stage):
    A, P, D = fetch()
    if stage == "screen":
        A, P, D = A.loc[:SPLIT], P.loc[:SPLIT], D.loc[:SPLIT]
    lo, hi = ("2010-01-01", SPLIT) if stage == "screen" else ("2018-01-01", str(A.index[-1].date()))
    ret = A.pct_change()
    ret = ret.where(ret.abs() < 0.5)
    elig = membership(A.index, A.columns) & (P.shift(1) >= 5)
    yld = (D / P.shift(1)).where(D > 0)
    ex = (D > 0) & (yld <= 0.05)
    mkt = ret.where(elig).mean(axis=1).fillna(0.0)
    cut = lambda x: x.loc[lo:hi]
    g1, n1, cnt = leg(any_shift(ex, range(-5, 0)), ret, elig, mkt)
    gp, np_, _ = leg(any_shift(ex, range(-35, -30)), ret, elig, mkt)
    ga, na, _ = leg(any_shift(ex, range(0, 5)), ret, elig, mkt, side=-1)
    s_net, s_pl = cut(n1), cut(np_)
    yr = s_net.groupby(s_net.index.year).sum()
    if stage == "screen":
        ok = bool(s_net.mean() > 0 and nw_t(s_net) >= 2.0 and (yr > 0).mean() >= 0.6 and nw_t(s_pl) < 1.0)
    else:
        ok = bool(s_net.mean() > 0 and nw_t(s_net) >= 1.5)
    n_ev = int(cut(ex & elig).sum().sum())
    L = [f"## Dividend dates in single stocks, {stage}: {lo} to {hi}", "", f"{A.shape[1]} tickers with prices; {n_ev:,} ex-dividend events; on average {cut(cnt).mean():.0f} stocks held a day.", "",
         "| Test | Return a year | t | Sharpe | Years positive | Verdict |", "|---|---|---|---|---|---|",
         line("H1 run-up, five days before ex-date, after costs (primary)", s_net, "PASS" if ok else "FAIL"),
         line("H1 run-up, before costs", cut(g1)), line("Placebo: 30 days earlier, before costs", cut(gp), "should be ~0"),
         line("Placebo: 30 days earlier, after costs", s_pl), line("After: short ex-date to +4, before costs", cut(ga), "info"), line("After: short, after costs", cut(na), "info")]
    # event-level size check (gross run-up over the five days, vs member average)
    ab = ret.sub(mkt, axis=0).where(elig)
    car = ab.rolling(5, min_periods=4).sum().shift(1)            # days ex-5..ex-1
    ev = pd.DataFrame({"car": car.where(ex).stack(), "yld": yld.where(ex).stack()}).dropna()
    ev = ev[(ev.index.get_level_values(0) >= lo) & (ev.index.get_level_values(0) <= hi)]
    ev["size"] = pd.qcut(ev["yld"], 3, labels=["small dividend", "medium", "large dividend"])
    sc = ev.groupby("size", observed=True)["car"].agg(["mean", "count", "std"])
    L += ["", f"Per event, before costs: mean run-up {ev.car.mean()*1e4:+.1f} bps over five days ({len(ev):,} events; costs are 20 bps).",
          "By dividend size: " + "; ".join(f"{k} {r['mean']*1e4:+.1f} bps (yield {ev.loc[ev['size']==k,'yld'].mean()*100:.2f}%, rough t {r['mean']/(r['std']/np.sqrt(r['count'])):.1f})" for k, r in sc.iterrows()),
          "", "Primary by year (%): " + "  ".join(f"{y}:{v*100:+.1f}" for y, v in yr.items()), "", f"{stage} verdict: {'PASS' if ok else 'FAIL'}"]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"dividend_flow_{stage}.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
