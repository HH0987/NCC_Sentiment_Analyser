"""Trend following across asset classes. Rules: research/prereg/PREREG14.md.
    python research/studies/trend.py screen | confirm          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
ETFS = ["SPY", "EFA", "EEM", "IEF", "TLT", "LQD", "GLD", "DBC", "UUP", "VNQ"]
SPLIT = "2017-12-31"
COST, BORROW, TARGET = 0.0002, 0.005 / 252, 0.10


def nw_t(x, lags=5):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n, d = len(x), x - x.mean()
    v = (d @ d) / n
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (d[k:] @ d[:-k]) / n
    return x.mean() / np.sqrt(v / n) if v > 0 else 0.0


def build(C, rf, lookback=12, long_only=False, passive=False):
    """Daily returns over cash, after costs."""
    ret = C.pct_change()
    ex = ret.sub(rf, axis=0)
    me = C.index[pd.Series(C.index.to_period("M"), index=C.index).ne(pd.Series(C.index.to_period("M"), index=C.index).shift(-1)).to_numpy()]
    days = 21 * lookback
    cash_l = (1 + rf).rolling(days).apply(np.prod, raw=True) - 1
    past = (C / C.shift(days) - 1).sub(cash_l, axis=0)
    live = C.shift(252).notna()
    sign = np.sign(past) if not passive else past.notna().astype(float)
    if long_only and not passive:
        sign = sign.clip(lower=0)
    vol = ret.rolling(60, min_periods=40).std() * np.sqrt(252)
    n = live.sum(axis=1).replace(0, np.nan)
    w = (sign * (TARGET / vol)).where(live).div(n, axis=0)
    w = w.clip(lower=-2 / n, upper=2 / n, axis=0)
    w_m = w.loc[me].fillna(0.0)
    h = w_m.reindex(C.index, method="ffill").shift(2).fillna(0.0)
    gross = (h * ex.fillna(0.0)).sum(axis=1)
    turn = (h - h.shift(1)).abs().sum(axis=1)
    short = h.clip(upper=0).abs().sum(axis=1)
    return gross - turn * COST - short * BORROW, turn, h


def summary(x, base=None):
    yr = x.groupby(x.index.year).sum()
    cum = (1 + x).cumprod()
    out = dict(ret=x.mean() * 252 * 100, vol=x.std() * np.sqrt(252) * 100, sharpe=x.mean() / x.std() * np.sqrt(252), t=nw_t(x),
               dd=(cum / cum.cummax() - 1).min() * 100, yp=int((yr > 0).sum()), yn=len(yr), years=yr, alpha=np.nan, at=np.nan)
    if base is not None:
        X = np.column_stack([np.ones(len(base)), base.to_numpy()])
        b = np.linalg.lstsq(X, x.to_numpy(), rcond=None)[0]
        a = x.to_numpy() - b[1] * base.to_numpy()
        out.update(alpha=a.mean() * 252 * 100, at=nw_t(a), beta=b[1])
    return out


def row(name, s, turn, verdict=""):
    return (f"| {name} | {s['ret']:+.1f}% | {s['vol']:.1f}% | {s['sharpe']:.2f} | {s['t']:.2f} | {s['alpha']:+.1f}% | {s['at']:.2f} | {s['dd']:.0f}% | "
            f"{s['yp']}/{s['yn']} | {turn:.1f}x | {verdict} |")


def main(stage):
    import yfinance as yf
    raw = yf.download(ETFS + ["^IRX"], start="2002-01-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    if stage == "screen":
        raw = raw.loc[:SPLIT]                                  # cut before computing anything
    C = raw[ETFS].dropna(how="all")
    irx = raw["^IRX"].reindex(C.index).ffill()
    if irx.notna().sum() < 500:
        raise SystemExit("cash rate missing")
    rf = (irx / 100 / 252).fillna(0.0)
    per = (str(C.index[0].date()), SPLIT) if stage == "screen" else ("2018-01-01", str(C.index[-1].date()))
    cut = lambda x: x.loc[per[0]:per[1]]
    net, turn, h = build(C, rf)
    first = h.abs().sum(axis=1).gt(0).idxmax()
    per = (max(per[0], str(first.date())), per[1])
    pas = cut(build(C, rf, passive=True)[0])
    s = summary(cut(net), pas)
    if stage == "screen":
        ok = bool(s["ret"] > 0 and s["t"] >= 2.0 and s["yp"] / s["yn"] >= 0.6 and s["alpha"] > 0 and s["at"] >= 1.5)
    else:
        ok = bool(s["ret"] > 0 and s["t"] >= 1.5 and s["alpha"] > 0)
    ann = lambda t: cut(t).mean() * 126
    lines = [f"## Trend following, {stage}: {per[0]} to {per[1]}", "", "ETFs live at the start: " + ", ".join(c for c in ETFS if h[c].loc[per[0]:].head(30).abs().sum() > 0), "",
             "| Version | Return over cash | Volatility | Sharpe | t | Alpha vs passive | t | Worst fall | Years positive | Turnover a year | Verdict |", "|---|---|---|---|---|---|---|---|---|---|---|",
             row("Trend, 12 months, long and short (primary)", s, ann(turn), "PASS" if ok else "FAIL"),
             row("Passive basket, always long (control)", summary(pas), ann(build(C, rf, passive=True)[1]), "control")]
    n2, t2, _ = build(C, rf, long_only=True)
    lines.append(row("Trend, 12 months, long or cash", summary(cut(n2), pas), ann(t2), "info"))
    for lb in (1, 3, 6):
        n3, t3, _ = build(C, rf, lookback=lb)
        lines.append(row(f"Trend, {lb} month lookback", summary(cut(n3), pas), ann(t3), "info"))
    lines += ["", "Primary by year (% over cash): " + "  ".join(f"{y}:{v*100:+.1f}" for y, v in s["years"].items()),
              "Passive by year: " + "  ".join(f"{y}:{v*100:+.1f}" for y, v in summary(pas)["years"].items()),
              "", f"{stage} verdict: {'PASS' if ok else 'FAIL'}"]
    text = "\n".join(lines)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"trend_{stage}.md"), "w").write(text + "\n")
    cut(net).to_frame("net").round(6).to_csv(os.path.join(OUT, f"trend_{stage}.csv"))
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
