"""Low-interest-rate effect in the smaller-company set. Rules: research/prereg/PREREG30.md. Runs where the caches are (the laptop).
    python research/studies/small_lowrate.py
"""
import os
import pickle

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/


def main():
    mends, panels = pickle.load(open(os.path.join(HERE, "cache_broad_sec.pkl"), "rb"))
    O, C, V, px, missing, macro = pickle.load(open(os.path.join(HERE, "cache_broad_px.pkl"), "rb"))
    sp = set(pickle.load(open(os.path.join(HERE, "lab_store_large.pkl"), "rb"))["uni_m"].columns)
    del O
    cols = [t for t in C.columns if t in panels and t not in sp]
    nan = np.full(len(mends), np.nan, dtype="float32")
    g = lambda k: pd.DataFrame({t: (panels[t][k][0] if k in panels[t] else nan) for t in cols}, index=mends).astype("float64")
    at, dep = g("at"), g("dep")
    bank = ((dep / at.where(at > 0)).median() >= 0.5)
    ltd, std = g("ltd"), g("std")
    debt = (ltd.fillna(0) + std.fillna(0)).where(ltd.notna() | std.notna())
    debt = debt.where(debt > 0)
    rate = (g("intexp").abs() / debt).where(lambda d: (d > 0) & (d < 0.25))
    dg = debt / debt.shift(12) - 1
    C = C[cols].astype("float64")
    C = C.mask(C <= 0)
    adv = (C * V[cols].astype("float64")).rolling(60, min_periods=40).median()
    idx = C.index
    ret = (C / C.shift(1) - 1)
    ret = ret.mask((ret > 3) | (ret < -0.95))
    M = np.expm1(np.log1p(ret).groupby(idx.to_period("M")).sum(min_count=10))
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max()
    M.index = me.to_numpy()
    M = M.reindex(mends)
    ok = ((px[cols] if isinstance(px, pd.DataFrame) and set(cols) <= set(px.columns) else C).reindex(mends) >= 2) & (adv.reindex(mends) >= 5e5)
    ok = ok & ~bank.reindex(ok.columns).fillna(False).to_numpy()[None, :]
    AB = M.sub(M.where(ok).mean(axis=1), axis=0)
    J = [i for i, d in enumerate(mends) if d.month == 6 and 2012 <= d.year <= 2023]
    L = [f"## Low interest rate on debt, smaller companies: {len(cols)} non-S&P companies, {int(bank.sum())} banks left out", ""]

    def run(sig, name):
        sp_, legs, n = [], [], []
        for i in J:
            if i + 36 >= len(mends):
                continue
            d = pd.DataFrame({"s": sig.iloc[i].where(ok.iloc[i]), "car": AB.iloc[i + 13: i + 37].sum(min_count=19)}).dropna()
            if len(d) < 100:
                continue
            d["car"] = d.car.clip(-1.5, 1.5)
            q = pd.cut(d.s.rank(pct=True), [0, .2, .4, .6, .8, 1], labels=["lowest", "2", "3", "4", "highest"])
            lg = d.groupby(q, observed=True).car.mean()
            legs.append(lg); sp_.append(lg["highest"] - lg["lowest"]); n.append(len(d))
        s = pd.Series(sp_, index=[mends[i].year for i in J][: len(sp_)])
        t6 = s.mean() / (s.std(ddof=1) / np.sqrt(len(s) / 2))
        lg = pd.DataFrame(legs).mean() * 100
        L.extend([f"### {name}", f"Companies per cohort: about {int(np.median(n))}. Spread (highest fifth minus lowest fifth), months 13-36: {s.mean()*100:+.1f}%, t {t6:.2f} (cohorts counted as {len(s)//2}), right in {(s > 0).sum()} of {len(s)}.",
                  "By fifth, return against the average company (%): " + "  ".join(f"{k}:{v:+.1f}" for k, v in lg.items()),
                  "By cohort (%): " + "  ".join(f"{y}:{v*100:+.1f}" for y, v in s.items()), ""])
        return s, t6

    s, t6 = run(rate, "Interest rate paid on debt (the test)")
    run(-dg.where(rate.notna()), "Debt growth, reversed: slowest-growing minus fastest-growing (comparison)")
    okp = bool(s.mean() > 0 and t6 >= 2.0 and (s > 0).sum() >= 8)
    L.append(f"verdict: {'PASS' if okp else 'FAIL'}")
    text = "\n".join(L)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "small_lowrate.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
