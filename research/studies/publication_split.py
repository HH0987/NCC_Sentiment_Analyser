"""PREREG37: returns before and after first publication, with a placebo split 10 years earlier.
    python research/studies/publication_split.py
"""
import io
import math
import os
import sys
import zipfile

import numpy as np
import pandas as pd
import requests

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT = os.path.join(HERE, "out")
FF = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
UA = {"User-Agent": "Mozilla/5.0 (research; NCC_Sentiment_Analyser)"}

FACTORS = [  # name, file, column or (hi, lo) pair, sign, year
    ("Size", "F-F_Research_Data_Factors_CSV.zip", "SMB", 1, 1981),
    ("Value", "F-F_Research_Data_Factors_CSV.zip", "HML", 1, 1985),
    ("Earnings yield", "Portfolios_Formed_on_E-P_CSV.zip", "HL", 1, 1977),
    ("Cash-flow yield", "Portfolios_Formed_on_CF-P_CSV.zip", "HL", 1, 1994),
    ("Momentum", "F-F_Momentum_Factor_CSV.zip", 0, 1, 1993),
    ("Short-term reversal", "F-F_ST_Reversal_Factor_CSV.zip", 0, 1, 1990),
    ("Long-term reversal", "F-F_LT_Reversal_Factor_CSV.zip", 0, 1, 1985),
    ("Profitability", "F-F_Research_Data_5_Factors_2x3_CSV.zip", "RMW", 1, 2013),
    ("Investment", "F-F_Research_Data_5_Factors_2x3_CSV.zip", "CMA", 1, 2004),
    ("Accruals", "Portfolios_Formed_on_AC_CSV.zip", "HL", -1, 1996),
    ("Net issuance", "Portfolios_Formed_on_NI_CSV.zip", "HL", -1, 2008),
    ("Low volatility", "Portfolios_Formed_on_VAR_CSV.zip", "HL", -1, 2006),
    ("Low residual volatility", "Portfolios_Formed_on_RESVAR_CSV.zip", "HL", -1, 2006),
    ("Low beta", "Portfolios_Formed_on_BETA_CSV.zip", "HL", -1, 1972),
]
_cache = {}


def french(fname):
    """First monthly table in a Ken French zip: DataFrame indexed by month-end, percent returns as decimals."""
    if fname in _cache:
        return _cache[fname]
    r = requests.get(FF + fname, headers=UA, timeout=120)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    text = z.read(z.namelist()[0]).decode("latin-1")
    lines = text.splitlines()
    rows, header = [], None
    for i, ln in enumerate(lines):
        cells = [c.strip() for c in ln.split(",")]
        if cells and len(cells[0]) == 6 and cells[0].isdigit():
            if header is None:
                header = [c.strip() for c in lines[i - 1].split(",")]
            rows.append(cells)
        elif rows:
            break  # end of first monthly table
    cols = header[1:] if len(header) == len(rows[0]) else [f"c{j}" for j in range(len(rows[0]) - 1)]
    df = pd.DataFrame([r[1:] for r in rows], columns=cols, index=[r[0] for r in rows]).apply(pd.to_numeric, errors="coerce")
    df = df.mask(df <= -99.99) / 100
    df.index = pd.to_datetime(df.index, format="%Y%m") + pd.offsets.MonthEnd(0)
    _cache[fname] = df
    return df


def factor_series(file, col, sign):
    df = french(file)
    if col == "HL":
        hi = next(c for c in df.columns if c in ("Hi 20", "Hi20"))
        lo = next(c for c in df.columns if c in ("Lo 20", "Lo20"))
        s = df[hi] - df[lo]
    elif isinstance(col, int):
        s = df.iloc[:, col]
    else:
        s = df[col]
    return (sign * s).dropna()


def calendar_series():
    import yfinance as yf
    px = yf.download("^GSPC", start="1950-01-01", progress=False, auto_adjust=False)["Close"].squeeze().dropna()
    r = px.pct_change().dropna()
    d = pd.DataFrame({"r": r})
    d["ym"] = d.index.to_period("M")
    pos = d.groupby("ym").cumcount()
    last = d.groupby("ym")["r"].transform("size") - 1
    d["tom"] = (pos <= 2) | (pos == last)
    d["mon"] = d.index.dayofweek == 0
    nxt = pd.Series(d.index[1:].tolist() + [pd.NaT], index=d.index)
    gap = np.array([np.busday_count(a.date(), b.date()) if pd.notna(b) else 1 for a, b in zip(d.index, nxt)])
    d["preh"] = gap > 1

    def gapser(flag, invert=False):
        g = d.groupby("ym")
        on = g.apply(lambda x: x.loc[x[flag], "r"].mean())
        off = g.apply(lambda x: x.loc[~x[flag], "r"].mean())
        s = (off - on) if invert else (on - off)
        s.index = s.index.to_timestamp("M")
        return s.dropna()

    out = {"Turn of month": (gapser("tom"), 1987, "month"),
           "Weekend": (gapser("mon", invert=True), 1980, "month"),
           "Pre-holiday": (gapser("preh"), 1990, "month")}
    m = (1 + r).resample("ME").prod() - 1
    win = m[m.index.month.isin([11, 12, 1, 2, 3, 4])]
    sumr = m[m.index.month.isin([5, 6, 7, 8, 9, 10])]
    wy = win.groupby(np.where(win.index.month >= 11, win.index.year + 1, win.index.year)).mean()
    sy = sumr.groupby(sumr.index.year).mean()
    hw = (wy - sy).dropna()
    hw.index = pd.to_datetime(hw.index.astype(str) + "-12-31")
    out["Halloween"] = (hw, 2002, "year")
    smb = factor_series("F-F_Research_Data_Factors_CSV.zip", "SMB", 1)
    jan = smb[smb.index.month == 1]
    rest = smb[smb.index.month != 1].groupby(smb[smb.index.month != 1].index.year).mean()
    jy = pd.Series(jan.values, index=jan.index.year) - rest
    jy = jy.dropna()
    jy.index = pd.to_datetime(jy.index.astype(str) + "-12-31")
    out["January (small)"] = (jy, 1976, "year")
    return out


def ours():
    out = {}
    t = pd.read_csv(os.path.join(OUT, "scarcity_all_trades.csv"), parse_dates=["date"])
    a = t[t["kind"] == "auction rebound"].set_index("date")["ret"].sort_index()
    out["Auction rebound (ours)"] = (a, 2011, "trade")
    tr = pd.concat([pd.read_csv(os.path.join(OUT, f), parse_dates=["Date"]).set_index("Date")["net"]
                    for f in ("trend_screen.csv", "trend_confirm.csv")]).sort_index()
    tr = tr[~tr.index.duplicated()]
    out["Trend (ours, net)"] = (tr, 2012, "day")
    return out


def stats(x):
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return np.nan, np.nan, n
    sd = x.std(ddof=1)
    return x.mean(), (x.mean() / (sd / math.sqrt(n)) if sd > 0 else np.nan), n


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3:
        return np.nan
    return (b.mean() - a.mean()) / math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def years(s, unit):
    span = (s.index.max() - s.index.min()).days / 365.25
    return max(span, 1e-9)


def verdict(t, yrs):
    S = t / math.sqrt(yrs)
    lo, hi = (t - 1.645) / math.sqrt(yrs), (t + 1.645) / math.sqrt(yrs)
    v = "REJECT" if hi < 0.5 else ("CONTINUE" if S >= 0.5 and lo > 0 else "UNDETERMINED")
    return S, lo, hi, v


def split(s, year, unit, minside):
    cut = pd.Timestamp(f"{year}-01-01")
    pre, post = s[s.index < cut], s[s.index >= cut]
    if len(pre) < minside or len(post) < minside:
        return None
    m0, t0, n0 = stats(pre)
    m1, t1, n1 = stats(post)
    dec = 1 - m1 / m0 if m0 > 0 else np.nan
    return dict(pre_mean=m0, pre_t=t0, n_pre=n0, post_mean=m1, post_t=t1, n_post=n1, decline=dec, diff_t=welch(pre, post), post=post)


def main():
    S = {}
    for name, f, col, sign, yr in FACTORS:
        try:
            S[name] = (factor_series(f, col, sign), yr, "month")
        except Exception as e:
            print("FAILED", name, e)
    try:
        S.update(calendar_series())
    except Exception as e:
        print("FAILED calendar", e)
    S.update(ours())
    minside = {"month": 60, "year": 5, "trade": 20, "day": 750}
    rows, plac, shifts = [], [], {-3: [], 3: []}
    for name, (s, yr, unit) in S.items():
        r = split(s, yr, unit, minside[unit])
        if r is None:
            print("skipped (too little data either side)", name)
            continue
        post = r.pop("post")
        S_, lo, hi, v = verdict(r["post_t"], years(post, unit))
        rows.append(dict(strategy=name, unit=unit, start=s.index.min().year, split=yr, **r, post_sharpe=S_, post_lo=lo, post_hi=hi, post_verdict=v))
        pre_only = s[s.index < pd.Timestamp(f"{yr}-01-01")]
        p = split(pre_only, yr - 10, unit, minside[unit])
        plac.append(dict(strategy=name, decline=(p["decline"] if p else np.nan), pre_t=(p["pre_t"] if p else np.nan)))
        for k in shifts:
            q = split(s, yr + k, unit, minside[unit])
            shifts[k].append(dict(strategy=name, decline=(q["decline"] if q else np.nan), pre_t=(q["pre_t"] if q else np.nan)))
    R = pd.DataFrame(rows)
    P = pd.DataFrame(plac).set_index("strategy")
    R.to_csv(os.path.join(OUT, "publication_split.csv"), index=False)

    def pooled(df):
        d = df[(df["pre_t"] >= 2) & df["decline"].notna()]["decline"]
        return d.mean(), d.median(), len(d)

    pm, pmed, pn = pooled(R)
    qm, qmed, qn = pooled(P.reset_index())
    sh = {k: pooled(pd.DataFrame(v)) for k, v in shifts.items()}
    effect = pm - qm
    matters = effect >= 0.20 and min(sh[-3][0], sh[3][0]) >= 0.30
    L = ["# PREREG37 — Returns before and after publication", "",
         "Gross returns before costs. Decline = 1 − post mean / pre mean. Pooled figures use strategies whose pre-publication t ≥ 2.", "",
         "| Strategy | Data from | Published | Pre mean | Pre t | Post mean | Post t | Decline | t of change | Placebo decline (pub−10) | Post Sharpe (90% range) | Post verdict |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        pd_ = P.loc[r.strategy, "decline"] if r.strategy in P.index else np.nan
        f = lambda v: "n/a" if pd.isna(v) else f"{v:.0%}"
        L.append(f"| {r.strategy} | {r.start} | {r.split} | {r.pre_mean*1e4:.0f} bps | {r.pre_t:.1f} | {r.post_mean*1e4:.0f} bps | {r.post_t:.1f} | {f(r.decline)} | {r.diff_t:.1f} | {f(pd_)} | {r.post_sharpe:.2f} ({r.post_lo:.2f} to {r.post_hi:.2f}) | {r.post_verdict} |")
    L += ["", "Means are per month for monthly series, per year for annual series, per trade or per day for ours.", "",
          "## Pooled", "",
          f"- At publication: mean decline {pm:.0%}, median {pmed:.0%}, over {pn} strategies that worked beforehand (McLean & Pontiff: 58%).",
          f"- Placebo split 10 years earlier, pre-publication data only: mean decline {qm:.0%}, median {qmed:.0%}, over {qn}.",
          f"- Publication effect (difference): {effect:+.0%}.",
          f"- Split moved 3 years earlier: mean decline {sh[-3][0]:.0%} ({sh[-3][2]}); 3 years later: {sh[3][0]:.0%} ({sh[3][2]}).", "",
          "## Decision", "",
          ("Crowding clock MATTERS: publication is followed by a fall well beyond the pre-existing drift." if matters else
           "Crowding clock is BACKGROUND only: the rule for 'matters' (effect ≥ 20 points and decline ≥ 30% under both shifts) is not met."), ""]
    open(os.path.join(OUT, "publication_split.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
