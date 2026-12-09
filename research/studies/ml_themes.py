"""Twelve-theme model. Rules: research/prereg/PREREG13.md.
    python research/studies/ml_themes.py <lab_store_large.pkl> [--check] [--final]
"""
import os
import pickle
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from lab import Engine, PERIODS, stats  # noqa: E402
from ml_combine import EXPLORE, target  # noqa: E402


def themes(s, eng):
    F = {k: v.astype("float64") for k, v in s["fields"].items()}
    pos = lambda x: x.where(x > 0)
    at, at_l, mc = pos(F["at"]), pos(F["at_l"]), F["mcap"]
    T = {
        "value": [F["ni"] / mc, F["eq"] / mc, F["fcf"] / mc, F["ebitda"] / F["ev"], F["rev"] / mc],
        "profitability": [F["gp"] / at, F["opi"] / at, F["ocf"] / at],
        "cash quality": [F["ocf"] / pos(F["ni"] + F["da"]), -(F["ni"] - F["ocf"]) / at, F["fcf"] / pos(F["ni"])],
        "low investment": [-(at / at_l - 1), -F["capex"] / at, -((F["gw"].fillna(0) + F["intan"].fillna(0)) - (F["gw_l"].fillna(0) + F["intan_l"].fillna(0))) / at],
        "returning capital": [(F["div"] + F["buyb"] - F["isseq"]) / mc, -(F["debt"] - F["debt_l"]) / at, -(F["shares"] / pos(F["shares_l"]) - 1)],
        "working capital improving": [-(F["ccc"] - F["ccc_l"]), -(F["dso"] - F["dso_l"]), -(F["dio"] - F["dio_l"]), -(F["nwc"] / at - F["nwc_l"] / at_l)],
        "momentum": [F["mom"], F["mom6"], F["hi52"]],
        "low risk": [-F["vol"], -F["beta"]],
        "balance-sheet strength": [-F["netdebt"] / at, F["opi"] / pos(F["intexp"]), F["cash"] / at],
        "small and less traded": [-np.log(pos(mc)), -np.log(pos(F["dollar_volume"]))],
        "short-term reversal": [-F["r1m"], -F["r1w"]],
        "reporting quality": [-F["filing_delay"], F["taxpaid"] / pos(F["tax"])],
    }
    U, out = s["uni_m"], {}
    for name, parts in T.items():
        ranks = [eng._within(p.replace([np.inf, -np.inf], np.nan).where(U)) - 0.5 for p in parts]
        out[name] = pd.concat(ranks).groupby(level=0).mean().reindex(U.index).fillna(0.0)
    return out


def main():
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.inspection import permutation_importance
    from sklearn.linear_model import Ridge
    s = pickle.load(open(sys.argv[1], "rb"))
    eng = Engine(s)
    X = themes(s, eng)
    Y, known = target(s, eng)
    names, mends, U = list(X), s["mends"], s["uni_m"]
    cube = np.stack([X[k].to_numpy() for k in names], axis=2)
    y, u = Y.reindex(mends).to_numpy(), U.to_numpy()
    preds = {m: pd.DataFrame(np.nan, index=mends, columns=U.columns) for m in ("ridge", "trees")}
    fits = {}
    for year in range(2015, mends[-1].year + 1):
        cut = pd.Timestamp(year - 1, 12, 31)
        tr = np.array([(m in known.index) and (known[m] <= cut) for m in mends])
        mask = tr[:, None] & u & np.isfinite(y)
        for name, mdl in (("ridge", Ridge(alpha=100.0)), ("trees", HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=100,
                                                                                                  l2_regularization=1.0, random_state=0))):
            mdl.fit(cube[mask], y[mask])
            for i in np.where(mends.year == year)[0]:
                p = np.full(u.shape[1], np.nan)
                p[u[i]] = mdl.predict(cube[i][u[i]])
                preds[name].iloc[i] = p
            fits[(name, year)] = mdl
    sigs = {"trees (primary)": preds["trees"], "ridge": preds["ridge"], "equal-weight average": sum(X.values()) / len(X)}
    sigs.update({"theme: " + k: v for k, v in X.items()})
    stages = [("explore", EXPLORE)] + ([("check", PERIODS["check"])] if "--check" in sys.argv else []) + ([("final", PERIODS["final"])] if "--final" in sys.argv else [])
    lines = [f"Twelve-theme model, store built {s['built']}", "", "| Signal | Period | Alpha a year | t | Sharpe | Worst fall | Turnover a year | Years positive |", "|---|---|---|---|---|---|---|---|"]
    res = {}
    for name, p in sigs.items():
        net, turn = eng.portfolio(eng._within(p.where(U)), 0.2)[1:3]
        for stage, per in stages:
            if name.startswith("theme") and stage != "explore":
                continue
            st = stats(net, s["mkt"], per)
            res[(name, stage)] = st
            lines.append(f"| {name} | {stage} | {st['alpha']*100:+.1f}% | {st['t']:.2f} | {st['sharpe']:.2f} | {st['dd']*100:.0f}% | "
                         f"{turn.loc[per[0]:per[1]].mean()*126:.1f}x | {int((st['years']>0).sum())}/{len(st['years'])} |")
    t = res[("trees (primary)", "explore")]
    ok = bool(t["t"] >= 2.0 and t["alpha"] > 0.029)
    lines += ["", f"explore verdict: {'PASS' if ok else 'FAIL'} (primary t {t['t']:.2f} vs 2.0; alpha {t['alpha']*100:+.1f}% vs benchmark +2.9%)"]
    i = np.where((mends.year >= 2015) & (mends.year <= 2019))[0]
    mask = np.zeros_like(u)
    mask[i] = u[i] & np.isfinite(y[i])
    pi = permutation_importance(fits[("trees", 2015)], cube[mask], y[mask], n_repeats=5, random_state=0)
    lines += ["", "What the 2015 trees lean on: " + ", ".join(f"{k} ({v*1e4:.1f})" for k, v in pd.Series(pi.importances_mean, index=names).sort_values(ascending=False).items()),
              "Ridge weights (2019 fit): " + ", ".join(f"{k} {v:+.3f}" for k, v in sorted(zip(names, fits[("ridge", 2019)].coef_), key=lambda z: -abs(z[1])))]
    text = "\n".join(lines)
    open(os.path.join(HERE, "out", "ml_themes.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
