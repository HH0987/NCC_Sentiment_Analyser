"""Index-addition flow. Rules: research/prereg/PREREG11.md.
    python research/studies/index_flow.py local <Close.pkl> <spy.us.txt>     (screen)
    python research/studies/index_flow.py fetch                              (confirm, GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
COST = 2 * 0.0010 + 2 * 0.0001
BORROW = 0.005 / 252


def events():
    m = pd.read_csv(os.path.join(HERE, "data", "spx_membership.csv.gz"), parse_dates=["date"]).sort_values("date")
    ev, prev = [], None
    for r in m.itertuples():
        s = set(r.tickers.split(","))
        if prev is not None:
            ev += [(r.date, t, "add") for t in s - prev] + [(r.date, t, "del") for t in prev - s]
        prev = s
    return pd.DataFrame(ev, columns=["date", "ticker", "kind"])


def trades(ev, C, spy, start, end, side):
    """side=-1 short the stock vs SPY; +1 long. start/end are offsets in trading days from D (close to close)."""
    idx = C.index
    rows = []
    for e in ev.itertuples():
        if e.ticker not in C.columns:
            continue
        k = idx.searchsorted(e.date)          # D = first trading day on or after the file date
        a, b = k + start, k + end
        if a < 0 or b >= len(idx):
            continue
        p0, p1, s0, s1 = C[e.ticker].iat[a], C[e.ticker].iat[b], spy.iat[a], spy.iat[b]
        if not (np.isfinite(p0) and np.isfinite(p1) and p0 > 0):
            continue
        gross = side * ((p1 / p0 - 1) - (s1 / s0 - 1))
        rows.append(dict(entry=idx[a], ticker=e.ticker, gross=gross, net=gross - COST - (BORROW * (end - start) if side < 0 else 0)))
    return pd.DataFrame(rows)


def stat(t, col="net"):
    if len(t) < 10:
        return dict(n=len(t), months=0, mean=np.nan, t=np.nan, win=np.nan, yp=0, yn=0, years=pd.Series(dtype=float))
    mth = t.groupby(t["entry"].dt.to_period("M"))[col].mean()
    yr = t.groupby(t["entry"].dt.year)[col].mean()
    return dict(n=len(t), months=len(mth), mean=mth.mean() * 1e4, t=mth.mean() / (mth.std(ddof=1) / np.sqrt(len(mth))),
                win=(t[col] > 0).mean() * 100, yp=int((yr > 0).sum()), yn=len(yr), years=yr)


def row(name, s, verdict):
    return f"| {name} | {s['n']} | {s['mean']:+.0f} | {s['t']:.2f} | {s['win']:.0f}% | {s['yp']}/{s['yn']} | {verdict} |"


def run(ev, C, spy, label, stage):
    add, dele = ev[ev.kind == "add"], ev[ev.kind == "del"]
    h1 = trades(add, C, spy, 0, 10, -1)
    s1, pl = stat(h1), stat(trades(add, C, spy, 60, 70, -1))
    if stage == "screen":
        ok = bool(s1["mean"] > 0 and s1["t"] >= 2.0 and s1["yp"] / max(s1["yn"], 1) >= 0.6 and pl["t"] < 1.0)
    else:
        ok = bool(s1["mean"] > 0 and s1["t"] >= 1.5)
    out = [f"## {label}: {len(add)} additions, {add.ticker.isin(C.columns).sum()} with prices; {len(dele)} deletions, {dele.ticker.isin(C.columns).sum()} with prices", "",
           "Mean return per trade in bps (monthly average of trades).", "",
           "| Test | Trades | Mean bps | t | Trades won | Years positive | Verdict |", "|---|---|---|---|---|---|---|",
           row("H1 short addition vs SPY, D to D+10, net", s1, "PASS" if ok else "FAIL"),
           row("Placebo: same trade from D+60, net", pl, "should be ~0"),
           row("H1e entered at the buying close (D-1), net", stat(trades(add, C, spy, -1, 10, -1)), "info"),
           row("Run-up: long addition vs SPY, D-6 to D-1, gross", stat(trades(add, C, spy, -6, -1, 1), "gross"), "info"),
           row("Buying day: long addition vs SPY, D-2 to D-1, gross", stat(trades(add, C, spy, -2, -1, 1), "gross"), "info"),
           row("Deletions: long vs SPY, D to D+10, net (biased)", stat(trades(dele, C, spy, 0, 10, 1)), "info"),
           "", "H1 by year (bps per trade): " + "  ".join(f"{y}:{v*1e4:+.0f}" for y, v in s1["years"].items()), ""]
    return "\n".join(out), ok, h1


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ev = events()
    if sys.argv[1] == "local":
        C = pd.read_pickle(sys.argv[2])
        C.columns = [str(c).upper() for c in C.columns]
        spy = pd.read_csv(sys.argv[3], parse_dates=["Date"]).set_index("Date")["Close"].reindex(C.index).ffill()
        ev = ev[ev.date < "2017-10-01"]
        text, ok, h1 = run(ev, C, spy, "Screen 2009-2017 (Kaggle)", "screen")
        tag = "screen"
    else:
        import yfinance as yf
        ev = ev[ev.date >= "2018-01-01"]
        tick = sorted(set(ev.ticker))
        C = yf.download(tick + ["SPY"], start="2017-11-01", auto_adjust=True, progress=False, threads=True)["Close"]
        C.index = pd.to_datetime(C.index).tz_localize(None)
        C = C.dropna(axis=1, how="all")
        spy = C["SPY"]
        text, ok, h1 = run(ev, C, spy, "Confirm 2018 on (Yahoo)", "confirm")
        tag = "confirm"
    text += f"\n{tag} verdict H1: {'PASS' if ok else 'FAIL'}\n"
    h1.round(6).to_csv(os.path.join(OUT, f"index_flow_{tag}.csv"), index=False)
    open(os.path.join(OUT, f"index_flow_{tag}.md"), "w").write(text)
    print(text)
