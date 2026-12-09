"""Refinancing beyond the forecast window. Rules: research/prereg/PREREG29.md.
    python research/studies/long_horizon.py <lab_store_large.pkl> <xbrl_annual.pkl.gz>
"""
import os
import pickle
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from battery import nw_t  # noqa: E402
from filing_scan import asof, rowcorr  # noqa: E402
from lab import Engine  # noqa: E402

TAG = "LongTermDebtMaturitiesRepaymentsOfPrincipalIn"


def main():
    s = pickle.load(open(sys.argv[1], "rb"))
    x = pd.read_pickle(sys.argv[2])
    x["ticker"], x["tag"] = x["ticker"].astype(str), x["tag"].astype(str)
    eng = Engine(s)
    F = {k: v.astype("float64") for k, v in s["fields"].items()}
    mends, U, idx = s["mends"], s["uni_m"], s["idx"]
    pos = lambda d: d.where(d > 0)
    rk = lambda d: eng._within(d.replace([np.inf, -np.inf], np.nan).where(U)) - 0.5

    def panel(tag):
        r = x[x.tag == tag].sort_values(["ticker", "end"]).copy()
        r["avail"] = r["filed"] + pd.Timedelta(days=1)
        return asof(r, "val", mends, U.columns)

    far = sum(panel(TAG + k).fillna(0) for k in ("YearThree", "YearFour", "YearFive")).where(lambda d: d > 0)
    near = sum(panel(TAG + k).fillna(0) for k in ("NextTwelveMonths", "YearTwo")).where(lambda d: d > 0)
    rate = (F["intexp"] / pos(F["debt"])).where(lambda d: (d > 0) & (d < 0.25))
    sig = {"Debt due in years 3-5 (the chain)": (rk(far / pos(F["opi"])) + rk(-rate)).where(far.notna() & rate.notna()),
           "Debt due within 2 years (comparison)": (rk(near / pos(F["opi"])) + rk(-rate)).where(near.notna() & rate.notna())}
    # monthly returns beyond the market
    lr = np.log1p(s["ret"].astype("float64"))
    key = pd.Series(idx.to_period("M"), index=idx)
    M = np.expm1(lr.groupby(key.to_numpy()).sum(min_count=10))
    M = M.iloc[: len(mends)]                      # drop a trailing part-month
    M.index = mends
    Mu = M.where(U)
    AB = M.sub(Mu.mean(axis=1), axis=0)
    sectors = s["sectors"].reindex(U.columns)
    junes = [i for i, d in enumerate(mends) if d.month == 6 and 2012 <= d.year <= 2023]
    wins = {"months 1-12": (1, 12), "months 13-24": (13, 24), "months 25-36": (25, 36), "months 13-36 (primary)": (13, 36)}
    L = [f"## Refinancing beyond the forecast window: S&P 500 members, June cohorts 2012-2023", ""]
    cost = F["intexp"] / pos(F["debt"])
    for h in (12, 36):
        ic, _ = rowcorr(rk(sig["Debt due in years 3-5 (the chain)"]), rk(cost.shift(-h) - cost))
        ic = ic.loc["2012":].dropna()
        L.append(f"Link: signal -> rise in interest cost on debt over the next {h} months: correlation {ic.mean():+.3f}, t {nw_t(ic.to_numpy(), lags=h - 1):.2f}.")
    L += ["", "Spread = least exposed fifth minus most exposed fifth, return beyond market and sector. Positive = the chain's prediction was right.", "",
          "| Signal | Window | Cohorts | Mean spread | t (overlap-adjusted) | Cohorts right | 2019-23 cohorts only |", "|---|---|---|---|---|---|---|"]
    detail = {}
    for name, S in sig.items():
        R = rk(S)
        for wname, (a, b) in wins.items():
            sp, yrs = [], []
            for i in junes:
                if i + b >= len(mends):
                    continue
                w = AB.iloc[i + a: i + b + 1]
                car = w.sum(min_count=int(0.8 * (b - a + 1)))
                d = pd.DataFrame({"r": R.iloc[i], "car": car, "sec": sectors}).dropna()
                if len(d) < 60:
                    continue
                d["car"] = (d.car - d.groupby("sec").car.transform("mean")).clip(-1.5, 1.5)
                q = d.r.rank(pct=True)
                sp.append(d.loc[q <= 0.2, "car"].mean() - d.loc[q >= 0.8, "car"].mean())
                yrs.append(mends[i].year)
            sp = pd.Series(sp, index=yrs)
            lag = max(0, (b - a + 1) // 12 - 1)
            t = nw_t(sp.to_numpy(), lags=lag) if lag else sp.mean() / (sp.std(ddof=1) / np.sqrt(len(sp)))
            late = sp[sp.index >= 2019]
            L.append(f"| {name} | {wname} | {len(sp)} | {sp.mean()*100:+.1f}% | {t:.2f} | {(sp > 0).sum()}/{len(sp)} | {late.mean()*100:+.1f}% ({(late > 0).sum()}/{len(late)}) |")
            detail[(name, wname)] = sp
    p = detail[("Debt due in years 3-5 (the chain)", "months 13-36 (primary)")]
    L += ["", "Primary by cohort (%): " + "  ".join(f"{y}:{v*100:+.1f}" for y, v in p.items()),
          f"Companies with the signal in a typical June: {int(sig['Debt due in years 3-5 (the chain)'].where(U).iloc[junes].notna().sum(axis=1).median())}."]
    text = "\n".join(L)
    open(os.path.join(HERE, "out", "long_horizon.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
