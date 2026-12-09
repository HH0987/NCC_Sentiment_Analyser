"""Balance-sheet scarcity model. Rules: research/prereg/PREREG22.md and research/reports/DECISIONS.md.
    python research/studies/scarcity.py screen | all          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
SPLIT = "2017-12-31"
DEALERS = ["GS", "MS", "JPM", "C", "BAC"]


def verdict(t, years, second_look=False):
    s, lo, hi = t / np.sqrt(years), (t - 1.645) / np.sqrt(years), (t + 1.645) / np.sqrt(years)
    if hi < 0.5:
        v = "REJECT"
    elif s >= 0.5 and lo > 0 and (not second_look or t >= 2.5):
        v = "CONTINUE"
    else:
        v = "UNDETERMINED"
    return s, lo, hi, v


def tstat(x):
    x = pd.Series(x).dropna()
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 3 and x.std() > 0 else np.nan


def index_series(px):
    z = lambda s: ((s - s.rolling(500, min_periods=250).mean()) / s.rolling(500, min_periods=250).std())
    parts = {}
    for name, col in (("rate volatility", "^MOVE"), ("share volatility", "^VIX")):
        if col in px and px[col].notna().sum() > 1000:
            parts[name] = z(px[col].ffill())
    basket = (px[DEALERS].pct_change().mean(axis=1)).add(1).cumprod()
    parts["dealer drawdown"] = z(1 - basket / basket.rolling(250, min_periods=120).max())
    comp = pd.DataFrame(parts)
    idx = comp.mean(axis=1).shift(1)                                   # known the day before
    cut = idx.expanding(min_periods=500).quantile(2 / 3)
    return idx, (idx > cut), list(parts)


def auction_events(px):
    import auction_flow as af
    a = af.auctions()
    rows = []
    for term, etf in (("10-Year", "IEF"), ("30-Year", "TLT")):
        p = px[etf].dropna()
        drift = p.pct_change(5).rolling(250, min_periods=120).mean().shift(1)
        ix = p.index
        for d in a.loc[a.term == term, "date"]:
            k = ix.searchsorted(d)
            if k >= len(ix) or ix[k] != d or k + 5 >= len(ix) or not np.isfinite(drift.iat[k]):
                continue
            rows.append((d, p.iat[k + 5] / p.iat[k] - 1 - drift.iat[k] - 0.0004))
    e = pd.DataFrame(rows, columns=["date", "ret"]).set_index("date").sort_index()
    w = e.groupby(e.index.to_period("W")).agg(ret=("ret", "mean"))
    w["date"] = e.groupby(e.index.to_period("W")).apply(lambda g: g.index.min())
    return w.set_index("date").assign(kind="auction rebound")


def month_end_events(px):
    p = px[["SPY", "AGG"]].dropna()
    idx, key = p.index, p.index.to_period("M")
    months, rows = sorted(set(key)), []
    for i, m in enumerate(months[1:], start=1):
        d = idx[key == m]
        if len(d) < 15:
            continue
        prev, entry, exit_ = idx[key == months[i - 1]][-1], d[-4], d[-1]
        gap = (p.at[entry, "SPY"] / p.at[prev, "SPY"] - 1) - (p.at[entry, "AGG"] / p.at[prev, "AGG"] - 1)
        w = -float(np.clip(gap / 0.05, -1, 1))
        r = (p.at[exit_, "SPY"] / p.at[entry, "SPY"] - 1) - (p.at[exit_, "AGG"] / p.at[entry, "AGG"] - 1)
        rows.append((entry, w * r - abs(w) * 0.0008))
    return pd.DataFrame(rows, columns=["date", "ret"]).set_index("date").assign(kind="month-end flow")


def slope(e):
    """OLS of standardised return on the index with trade-type intercepts; errors grouped by month."""
    y = e["z"].to_numpy()
    X = np.column_stack([e["x"].to_numpy()] + [(e.kind == k).astype(float).to_numpy() for k in sorted(e.kind.unique())])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ b
    g = e.index.to_period("M")
    XtXi = np.linalg.inv(X.T @ X)
    meat = sum(np.outer(X[g == m].T @ u[g == m], X[g == m].T @ u[g == m]) for m in g.unique())
    V = XtXi @ meat @ XtXi
    return b[0], b[0] / np.sqrt(V[0, 0])


def main(stage):
    import yfinance as yf
    raw = yf.download(["IEF", "TLT", "SPY", "AGG", "^VIX", "^MOVE"] + DEALERS, start="2002-07-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    if stage == "screen":
        raw = raw.loc[:SPLIT]
    idx, scarce, parts = index_series(raw)
    e = pd.concat([auction_events(raw), month_end_events(raw)]).sort_index()
    e["x"], e["scarce"] = idx.reindex(e.index), scarce.reindex(e.index)
    e = e.dropna(subset=["x", "ret"]).loc["2005-01-01":]
    e["scarce"] = e["scarce"].astype(bool)
    blocks = [("screen 2005-2017", e.loc[:SPLIT])] + ([("fresh 2018 on", e.loc["2018-01-01":]), ("both periods", e)] if stage == "all" else [])
    L = [f"## Balance-sheet scarcity model ({stage})", "", f"Index parts available: {', '.join(parts)}.", ""]
    for label, d in blocks:
        d = d.copy()
        base = e.loc[:SPLIT]
        d["z"] = d["ret"] / d["kind"].map(base.groupby("kind")["ret"].std())
        years = (d.index[-1] - d.index[0]).days / 365.25
        b, bt = slope(d)
        L += [f"### {label}: {len(d)} trades over {years:.1f} years, {d.scarce.mean()*100:.0f}% of them when scarce", "",
              f"Mechanism: return rises with the index? slope {b:+.3f} per unit, t {bt:.2f}.", "",
              "| Trades | Events | Mean bps | t | Won | Sharpe | 90% range | Verdict |", "|---|---|---|---|---|---|---|---|"]
        for name, sub, judge in [("All trades, when scarce (primary)", d[d.scarce], True), ("All trades, when not scarce", d[~d.scarce], False), ("All trades, always", d, False)] + \
                [(f"{k}, when scarce", d[d.scarce & (d.kind == k)], False) for k in sorted(d.kind.unique())] + [(f"{k}, when not scarce", d[~d.scarce & (d.kind == k)], False) for k in sorted(d.kind.unique())]:
            t = tstat(sub.ret)
            s, lo, hi, v = verdict(t, years, second_look=(label == "both periods"))
            L.append(f"| {name} | {len(sub)} | {sub.ret.mean()*1e4:+.1f} | {t:.2f} | {(sub.ret>0).mean()*100:.0f}% | {s:+.2f} | {lo:+.2f} to {hi:+.2f} | {v if judge else ''} |")
        yr = d[d.scarce].groupby(d[d.scarce].index.year)["ret"].agg(["sum", "count"])
        L += ["", "When scarce, by year (total %, trades): " + "  ".join(f"{y}:{r['sum']*100:+.1f}({int(r['count'])})" for y, r in yr.iterrows()), ""]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"scarcity_{stage}.md"), "w").write(text + "\n")
    e.round(6).to_csv(os.path.join(OUT, f"scarcity_{stage}_trades.csv"))
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
