"""PREREG39: layered information diary explaining daily strategy P&L, out of sample.
    python research/studies/info_diary.py
"""
import io
import os
import sys

import numpy as np
import pandas as pd
import requests

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT, DATA = os.path.join(HERE, "out"), os.path.join(HERE, "data")
sys.path.insert(0, CODE)
START, FIT_END, TEST_START, END = "2005-01-03", "2015-12-31", "2016-01-01", "2025-06-30"
ITEMS = ["1.01", "1.02", "1.03", "2.03", "2.04", "2.05", "2.06", "3.01", "4.01", "4.02", "5.02", "8.01"]
log = []


def note(s):
    print(s)
    log.append(s)


def treasury_yields():
    frames = []
    for y in range(2004, 2026):
        u = (f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{y}/all"
             f"?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")
        try:
            r = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
            r.raise_for_status()
            f = pd.read_csv(io.StringIO(r.text))
            frames.append(f[["Date", "2 Yr", "10 Yr", "30 Yr"]])
        except Exception as e:
            note(f"Treasury yields {y} failed ({e})")
    if not frames:
        return None
    f = pd.concat(frames)
    f["Date"] = pd.to_datetime(f["Date"])
    f = f.set_index("Date").sort_index().apply(pd.to_numeric, errors="coerce")
    f.columns = ["y2", "y10", "y30"]
    note(f"Treasury yields: {len(f)} days, {f.index.min().date()} to {f.index.max().date()}")
    return f


def yahoo(tickers):
    import yfinance as yf
    px = yf.download(tickers, start="2004-01-01", end="2025-07-31", progress=False, auto_adjust=True)["Close"]
    return px


def build(days, D, sched):
    X = pd.DataFrame(index=days)
    # A: calendar
    A = [c for c in sched]
    for c in A:
        X["A_" + c] = D[c].reindex(days).fillna(0).astype(float).values
    # yields
    Y = treasury_yields()
    px = yahoo(["^VIX", "^GSPC", "^FVX", "^TNX", "^TYX", "DX-Y.NYB", "CL=F", "HYG", "LQD"]).reindex(days).ffill()
    if Y is None:
        note("Using Yahoo ^FVX (5y) in place of the 2-year yield, ^TNX and ^TYX for 10 and 30 years")
        Y = pd.DataFrame({"y2": px["^FVX"], "y10": px["^TNX"], "y30": px["^TYX"]})
    Y = Y.reindex(days).ffill()
    dY = Y.diff()
    # B: surprises on event days
    X["B_dy2_FOMC"] = dY["y2"].where(D["FOMC"].reindex(days).astype(bool), 0).fillna(0)
    X["B_dy2_Payrolls"] = dY["y2"].where(D["Payrolls"].reindex(days).astype(bool), 0).fillna(0)
    if "Bond auction (10y, 30y)" in D:
        au = D["Bond auction (10y, 30y)"].reindex(days).astype(bool)
        X["B_dy10_auction"] = dY["y10"].where(au, 0).fillna(0)
        X["B_dy30_auction"] = dY["y30"].where(au, 0).fillna(0)
    e = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["filed", "items", "cfo_leaving"], dtype=str)
    e["filed"] = pd.to_datetime(e["filed"], errors="coerce")
    e = e[e["filed"].between(pd.Timestamp("2003-01-01"), pd.Timestamp(END))]
    it = e["items"].fillna("")

    def flow(mask):
        c = e.loc[mask, "filed"].value_counts().reindex(days, fill_value=0)
        l = np.log1p(c.astype(float))
        return l - l.rolling(250, min_periods=60).mean().shift(1)
    X["B_results_8k"] = flow(it.str.contains(r"\b2\.02\b"))
    # C: information flow
    for k in ITEMS:
        X["C_8k_" + k] = flow(it.str.contains(rf"\b{k.replace('.', r'\.')}\b"))
    X["C_cfo_leaving"] = flow(e["cfo_leaving"] == "True")
    # D: state at previous close
    vix, spx = px["^VIX"], px["^GSPC"]
    X["D_vix"] = vix.shift(1)
    X["D_vix_gt25"] = (vix.shift(1) > 25).astype(float)
    X["D_drawdown"] = (spx / spx.rolling(252, min_periods=60).max() - 1).shift(1)
    X["D_rvol20"] = spx.pct_change().rolling(20).std().shift(1)
    # E: same-day moves elsewhere
    X["E_dy2"], X["E_dy10"] = dY["y2"], dY["y10"]
    X["E_dvix"] = vix.pct_change()
    X["E_dollar"] = px["DX-Y.NYB"].pct_change()
    X["E_oil"] = px["CL=F"].pct_change().clip(-0.5, 0.5)
    X["E_credit"] = (px["HYG"].pct_change() - px["LQD"].pct_change()).fillna(0)
    X["E_dvix_x_high"] = X["E_dvix"] * X["D_vix_gt25"]
    return X


def oos_r2(y, X, cols):
    tr, te = slice(START, FIT_END), slice(TEST_START, END)
    d = pd.concat([y.rename("y"), X[cols]], axis=1).dropna()
    a, b = d[tr], d[te]
    if len(a) < 500 or len(b) < 250:
        return np.nan, np.nan
    A = np.c_[np.ones(len(a)), a[cols].values]
    beta, *_ = np.linalg.lstsq(A, a["y"].values, rcond=None)
    fit_in = A @ beta
    r2_in = 1 - ((a["y"] - fit_in) ** 2).sum() / ((a["y"] - a["y"].mean()) ** 2).sum()
    B = np.c_[np.ones(len(b)), b[cols].values]
    pred = B @ beta
    r2_out = 1 - ((b["y"].values - pred) ** 2).sum() / ((b["y"].values - a["y"].mean()) ** 2).sum()
    return r2_in, r2_out


def grade(r):
    return "n/a" if pd.isna(r) else ("LARGELY" if r >= 0.5 else ("PARTLY" if r >= 0.2 else "NO"))


def main():
    from event_diary import strategies, diary
    S = {k: v[START:END] for k, v in strategies().items()}
    days = pd.DatetimeIndex(sorted(set().union(*[set(v.index) for v in S.values()])))
    D, sched = diary(days)
    note("Event diary log: " + " | ".join(__import__("event_diary").log))
    X = build(days, D, sched)
    X = X.replace([np.inf, -np.inf], np.nan)
    # dummies with no variation in training would break nothing (lstsq), keep
    layers = {L: [c for c in X.columns if c[0] == L] for L in "ABCDE"}
    steps = [("A calendar", "A"), ("+B surprises", "AB"), ("+C company flow", "ABC"), ("+D state = diary", "ABCD"), ("+E other markets", "ABCDE")]
    rows = []
    Xlag = X.copy()
    for c in Xlag.columns:
        if not c.startswith("D_"):
            Xlag[c] = Xlag[c].shift(1)
    for name, y in S.items():
        row = {"strategy": name}
        for lab, ls in steps:
            cols = sum((layers[l] for l in ls), [])
            row[lab + " in"], row[lab] = oos_r2(y, X, cols)
        allc = sum((layers[l] for l in "ABCDE"), [])
        row["predictive (all lagged)"] = oos_r2(y, Xlag, allc)[1]
        rows.append(row)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, "info_diary.csv"), index=False)
    pct = lambda v: "n/a" if pd.isna(v) else f"{v:.1%}"
    L = ["# PREREG39 — Information diary vs daily strategy P&L", "", *[f"- {x}" for x in log], "",
         f"Regressors: A {len(layers['A'])}, B {len(layers['B'])}, C {len(layers['C'])}, D {len(layers['D'])}, E {len(layers['E'])}. Fit 2005-2015; R² measured on 2016 to mid-2025 with the fitted coefficients.", "",
         "## Out-of-sample R² (cumulative layers)", "",
         "| Strategy | A calendar | +B surprises | +C company flow | +D state (= diary) | +E other markets | Diary in-sample | Predictive (lagged) | Diary verdict | With E |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        L.append(f"| {r.strategy} | {pct(r['A calendar'])} | {pct(r['+B surprises'])} | {pct(r['+C company flow'])} | {pct(r['+D state = diary'])} | {pct(r['+E other markets'])} | {pct(r['+D state = diary in'])} | {pct(r['predictive (all lagged)'])} | {grade(r['+D state = diary'])} | {grade(r['+E other markets'])} |")
    # coefficient view for E layer, standardized, on full sample, to show what drives what
    L += ["", "## What moves each strategy (diary + E, fitted on 2005-2015, t-stats of the largest effects)", ""]
    for name, y in S.items():
        cols = sum((layers[l] for l in "ABCDE"), [])
        d = pd.concat([y.rename("y"), X[cols]], axis=1).dropna()[START:FIT_END]
        A_ = np.c_[np.ones(len(d)), d[cols].values]
        beta, *_ = np.linalg.lstsq(A_, d["y"].values, rcond=None)
        res = d["y"].values - A_ @ beta
        s2 = res.var(ddof=A_.shape[1])
        se = np.sqrt(np.diag(s2 * np.linalg.pinv(A_.T @ A_)))
        t = pd.Series(beta[1:] / se[1:], index=cols).dropna()
        top = t.abs().sort_values(ascending=False).head(5).index
        L.append(f"- {name}: " + ", ".join(f"{c[2:]} (t {t[c]:+.1f})" for c in top))
    L += ["", "## Verdicts (diary = layers A-D, out of sample)", ""]
    for _, r in R.iterrows():
        flag = " — predictive R² above 1%: lead for a new pre-registered trading test" if r["predictive (all lagged)"] > 0.01 else ""
        L.append(f"- {r.strategy}: diary {grade(r['+D state = diary'])} ({pct(r['+D state = diary'])}); with other markets {grade(r['+E other markets'])} ({pct(r['+E other markets'])}){flag}")
    open(os.path.join(OUT, "info_diary.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
