"""Rand flows around government coupon dates and BAT dividend fixings. Rules: research/prereg/PREREG15.md.
    python research/studies/rand_flow.py screen | confirm          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
SPLIT, COST = "2017-12-31", 0.0015
# (day, months, live from, live to)
GROUPS = [(15, (1, 7), "2005-07-01", "2020-01-31"), ("end", (1, 7), "2013-01-01", "2099-12-31"), ("end", (2, 8), "2004-01-01", "2099-12-31"),
          (15, (3, 9), "2004-01-01", "2017-09-30"), ("end", (3, 9), "2006-09-01", "2099-12-31"), (21, (6, 12), "2004-01-01", "2099-12-31")]
REDEMPTIONS = ["2009-08-31", "2010-08-31", "2011-08-31", "2014-01-15", "2014-09-15", "2014-12-21", "2015-09-15", "2016-09-15", "2017-09-15", "2018-12-21",
               "2020-01-15", "2021-03-31", "2023-02-28", "2025-12-21"]
BAT_FIX = ["2017-12-13", "2019-09-19", "2019-12-10", "2020-03-13", "2020-06-26", "2020-09-17", "2020-12-03", "2021-06-25", "2021-09-16", "2021-12-09",
           "2022-03-10", "2022-06-24", "2022-12-08", "2023-03-09", "2023-06-30", "2023-09-14", "2023-12-08", "2024-03-07", "2024-06-14", "2024-09-12",
           "2024-12-05", "2025-03-13", "2025-06-13", "2025-09-18", "2025-12-11", "2026-03-13", "2026-06-26"]


def calendar(start, end):
    """All 15th / 21st / month-end dates, flagged live coupon or control."""
    rows = []
    for m in pd.period_range(start, end, freq="M"):
        for day in (15, 21, "end"):
            d = m.end_time.normalize() if day == "end" else pd.Timestamp(m.year, m.month, day)
            live = any(day == g and m.month in mm and pd.Timestamp(a) <= d <= pd.Timestamp(b) for g, mm, a, b in GROUPS)
            rows.append((d, live, str(day)))
    return pd.DataFrame(rows, columns=["date", "coupon", "kind"])


def window(px, dates, a, b):
    """Return of px from the close a trading days from D to the close b trading days from D. D rolls forward to a trading day."""
    idx, out = px.index, []
    for d in pd.to_datetime(list(dates)):
        k = idx.searchsorted(d)
        if k + a < 0 or k + b >= len(idx) or k >= len(idx) or (idx[k] - d).days > 5:
            out.append(np.nan)
            continue
        out.append(px.iat[k + b] / px.iat[k + a] - 1)
    return pd.Series(out, index=pd.to_datetime(list(dates)))


def tstat(x):
    x = pd.Series(x).dropna()
    return (x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 3 and x.std() > 0 else np.nan


def welch(a, b):
    a, b = pd.Series(a).dropna(), pd.Series(b).dropna()
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def row(name, x, verdict=""):
    x = pd.Series(x).dropna()
    yr = x.groupby(x.index.year).mean()
    return f"| {name} | {len(x)} | {x.mean()*1e4:+.1f} | {tstat(x):.2f} | {(x>0).mean()*100:.0f}% | {int((yr>0).sum())}/{len(yr)} | {verdict} |"


def clean(s):
    s = s.dropna()
    r = s.pct_change()
    r[r.abs() > 0.12] = 0.0
    return (1 + r.fillna(0)).cumprod() * s.iloc[0]


def main(stage):
    import yfinance as yf
    raw = yf.download(["ZAR=X", "GBPZAR=X"], start="2003-12-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    usd, gbp = clean(raw["ZAR=X"]), clean(raw["GBPZAR=X"])
    lo, hi = ("2004-01-01", SPLIT) if stage == "screen" else ("2018-01-01", str(usd.index[-1].date()))
    cal = calendar(lo, hi)
    cal = cal[cal.date <= usd.index[-4]]
    cp, ct = cal[cal.coupon].date, cal[~cal.coupon].date
    g_c, g_k = window(usd, cp, -3, 0), window(usd, ct, -3, 0)
    net = g_c - COST
    yr = net.dropna().groupby(net.dropna().index.year).mean()
    diff_t = welch(g_c, g_k)
    if stage == "screen":
        ok = bool(net.mean() > 0 and tstat(net) >= 2.0 and (yr > 0).mean() >= 0.6 and diff_t >= 1.5)
    else:
        ok = bool(net.mean() > 0 and tstat(net) >= 1.5 and g_c.mean() > g_k.mean())
    L = [f"## Rand flows, {stage}: {lo} to {hi}", "", f"USD/ZAR days: {len(usd.loc[lo:hi])}. Positive = rand weakened (dollar rose).", "",
         "| Test | Events | Mean bps | t | Won | Years positive | Verdict |", "|---|---|---|---|---|---|---|",
         row("Coupon dates: long dollar D-3 to D, net (primary)", net, "PASS" if ok else "FAIL"),
         row("Coupon dates, before costs", g_c, ""), row("Control dates (no coupon), before costs", g_k, "should be ~0"),
         f"| Coupon minus control | | {(g_c.mean()-g_k.mean())*1e4:+.1f} | {diff_t:.2f} | | | |",
         row("Coupon dates: the three days after D, before costs", window(usd, cp, 0, 3), "info"),
         row("Redemption dates: D-3 to D, before costs", window(usd, [d for d in REDEMPTIONS if lo <= d <= hi], -3, 0), "info")]
    for kind in ("15", "21", "end"):
        L.append(row(f"  coupon dates on the {kind}", window(usd, cal[cal.coupon & (cal.kind == kind)].date, -3, 0), "split"))
        L.append(row(f"  control dates on the {kind}", window(usd, cal[~cal.coupon & (cal.kind == kind)].date, -3, 0), "split"))
    bat = -window(gbp, BAT_FIX, -2, 0)
    L += ["", "BAT dividend fixing, all years (positive = rand strengthened against sterling into the fixing):", "",
          "| Test | Events | Mean bps | t | Won | Years positive | Verdict |", "|---|---|---|---|---|---|---|", row("BAT: buy rand D-2 to D, before costs", bat, "info"),
          row("BAT: the two days after, before costs", -window(gbp, BAT_FIX, 0, 2), "info"),
          "", "Primary by year (bps): " + "  ".join(f"{y}:{v*1e4:+.0f}" for y, v in yr.items()), "", f"{stage} verdict: {'PASS' if ok else 'FAIL'}"]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"rand_flow_{stage}.md"), "w").write(text + "\n")
    print(text)


def month_end_only():
    """PREREG16: month-end coupon dates against other month ends, 2018 on. Prints nothing else from the period."""
    import yfinance as yf
    raw = yf.download(["ZAR=X"], start="2017-11-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    usd = clean(raw.iloc[:, 0] if isinstance(raw, pd.DataFrame) else raw)
    cal = calendar("2018-01-01", str(usd.index[-1].date()))
    cal = cal[(cal.kind == "end") & (cal.date <= usd.index[-1])]
    c, k = window(usd, cal[cal.coupon].date, -3, 0), window(usd, cal[~cal.coupon].date, -3, 0)
    d_t = welch(c, k)
    strat = pd.concat([c, -k]).sort_index() - COST
    ok = bool(c.mean() > k.mean() and d_t >= 1.5)
    L = [f"## Month-end coupon dates against other month ends: 2018-01-01 to {usd.index[-1].date()}", "", "Positive = rand weakened (dollar rose).", "",
         "| Test | Events | Mean bps | t | Won | Years positive | Verdict |", "|---|---|---|---|---|---|---|",
         row("Coupon month ends, D-3 to D, before costs", c, ""), row("Other month ends, D-3 to D, before costs", k, ""),
         f"| Coupon minus other (primary) | | {(c.mean()-k.mean())*1e4:+.1f} | {d_t:.2f} | | | {'PASS' if ok else 'FAIL'} |",
         row("Tradable: long dollar at coupon ends, short at others, net", strat, "PASS" if (strat.mean() > 0 and tstat(strat) >= 1.5) else "FAIL"),
         "", f"verdict: {'PASS' if ok else 'FAIL'}"]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "rand_flow_monthend.md"), "w").write(text + "\n")
    print(text)


def placebo():
    """PREREG17: the same month-end split on other emerging-market currencies, and on the rand net of them."""
    import yfinance as yf
    names = {"ZAR=X": "rand", "MXN=X": "peso", "BRL=X": "real", "TRY=X": "lira", "PLN=X": "zloty", "HUF=X": "forint", "INR=X": "rupee"}
    raw = yf.download(list(names), start="2003-12-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    usd = clean(raw["ZAR=X"])
    px = {names[k]: clean(raw[k]).reindex(usd.index).ffill() for k in names if raw[k].notna().sum() > 500}
    cal = calendar("2004-01-01", str(usd.index[-1].date()))
    cal = cal[(cal.kind == "end") & (cal.date <= usd.index[-1])]
    W = pd.DataFrame({n: window(p, cal.date, -3, 0) for n, p in px.items()})
    W["coupon"] = cal.coupon.to_numpy()
    others = [c for c in px if c != "rand"]
    W["basket"] = W[others].mean(axis=1)
    W["basket ex real"] = W[[c for c in others if c != "real"]].mean(axis=1)
    W["rand minus basket"] = W["rand"] - W["basket"]
    W["rand minus basket ex real"] = W["rand"] - W["basket ex real"]
    L = ["## Is the month-end coupon gap specific to the rand?", "", f"Currencies available: {', '.join(px)}. Positive = currency weakened against the dollar.", ""]
    res = {}
    for label, lo, hi in (("2004-2017", "2004", "2017"), ("2018 on", "2018", "2099"), ("both", "2004", "2099")):
        w = W.loc[lo:hi]
        L += [f"### {label}: {int(w.coupon.sum())} coupon month ends, {int((~w.coupon).sum())} others", "",
              "| Series | Coupon ends bps | Other ends bps | Gap bps | t |", "|---|---|---|---|---|"]
        for col in ["rand", "basket", "basket ex real", "rand minus basket", "rand minus basket ex real"] + others:
            c, k = w.loc[w.coupon, col], w.loc[~w.coupon, col]
            t = welch(c, k)
            res[(label, col)] = t
            L.append(f"| {col} | {c.mean()*1e4:+.1f} | {k.mean()*1e4:+.1f} | {(c.mean()-k.mean())*1e4:+.1f} | {t:.2f} |")
        L.append("")
    a, b = res[("both", "rand minus basket")], res[("both", "basket")]
    verdict = "SURVIVES" if (a >= 1.5 and b < 1.5) else ("FAILS" if (b >= 1.5 or a < 1.0) else "INCONCLUSIVE")
    L.append(f"verdict (both periods): coupon story {verdict} (rand-specific gap t {a:.2f}; basket gap t {b:.2f})")
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "rand_flow_placebo.md"), "w").write(text + "\n")
    print(text)


def dollar_history():
    """PREREG18: the month-end pattern on the dollar index before 2004."""
    import yfinance as yf
    raw = yf.download("DX-Y.NYB", start="1970-01-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    dx = clean(raw.iloc[:, 0] if isinstance(raw, pd.DataFrame) else raw)
    ends = [m.end_time.normalize() for m in pd.period_range(dx.index[10], dx.index[-1], freq="M")]
    ends = [d for d in ends if d <= dx.index[-1]]
    w = window(dx, ends, -3, 0)
    A = w.index.month.isin([1, 2, 3, 7, 8, 9])
    L = [f"## Month-end dollar pattern on the dollar index: data from {dx.index[0].date()}", "", "Positive = dollar rose into the month end.", "",
         "| Period | A month ends | bps | B month ends | bps | Gap bps | t |", "|---|---|---|---|---|---|---|"]
    res = {}
    for label, lo, hi in (("to 2003 (primary)", "1970", "2003"), ("first half of that", "1970", str(int((dx.index[0].year + 2003) / 2))),
                          ("second half of that", str(int((dx.index[0].year + 2003) / 2) + 1), "2003"), ("2004 on (information)", "2004", "2099")):
        x = w.loc[lo:hi]
        a, b = x[A[(w.index >= lo) & (w.index <= pd.Timestamp(hi + "-12-31"))]], x[~A[(w.index >= lo) & (w.index <= pd.Timestamp(hi + "-12-31"))]]
        t = welch(a, b)
        res[label] = t
        L.append(f"| {label} | {a.notna().sum()} | {a.mean()*1e4:+.1f} | {b.notna().sum()} | {b.mean()*1e4:+.1f} | {(a.mean()-b.mean())*1e4:+.1f} | {t:.2f} |")
    t = res["to 2003 (primary)"]
    L += ["", f"verdict: {'SUPPORTED' if t >= 2.0 else ('NO SUPPORT' if t < 1.0 else 'INCONCLUSIVE')} (t {t:.2f})"]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "rand_flow_dollar.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    {"monthend": month_end_only, "placebo": placebo, "dollar": dollar_history}.get(sys.argv[1], lambda: main(sys.argv[1]))()
