"""ML combination of the lab's fundamentals. Rules: research/prereg/PREREG12.md.
    python research/studies/ml_combine.py <lab_store_large.pkl> [--check] [--final]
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

SCALE_FREE = ["dso", "dio", "dpo", "ccc", "filing_delay", "mom", "mom6", "r1m", "r1w", "vol", "beta", "hi52"]
NOT_DOLLAR = set(SCALE_FREE) | {"price", "mcap", "ev", "shares", "dollar_volume", "at"}
EXPLORE = ("2015-01-01", "2019-12-31")


def features(s, eng):
    F = {k: v.astype("float64") for k, v in s["fields"].items()}
    at, at_l = F["at"].where(F["at"] > 0), F["at_l"].where(F["at_l"] > 0)
    X = {k: F[k] for k in SCALE_FREE}
    for k in sorted(F):
        if k.endswith("_l") or k in NOT_DOLLAR or k + "_l" not in F:
            continue
        X[k + "/at"] = F[k] / at
        X["d_" + k] = F[k] / at - F[k + "_l"] / at_l
    mc = F["mcap"]
    for k in ("ni", "eq", "fcf", "rev", "ebitda"):
        X[k + "/mcap"] = F[k] / mc
    X["payout/mcap"] = (F["div"] + F["buyb"]) / mc
    X["log_mcap"] = np.log(mc)
    X["log_dvol"] = np.log(F["dollar_volume"].where(F["dollar_volume"] > 0))
    U = s["uni_m"]
    out = {}
    for k, v in X.items():
        v = v.replace([np.inf, -np.inf], np.nan).where(U)
        out[k] = (eng._within(v) - 0.5).fillna(0.0)
    return out


def target(s, eng):
    """Sector-ranked return from two trading days after each month end to one day after the next. Also the date it is known."""
    idx, mends = s["idx"], s["mends"]
    lr = np.log1p(s["ret"].astype("float64").fillna(0.0)).cumsum()
    pos = idx.get_indexer(mends)
    Y, known = {}, {}
    for i in range(len(mends) - 1):
        a, b = pos[i] + 1, min(pos[i + 1] + 1, len(idx) - 1)
        Y[mends[i]] = np.expm1(lr.iloc[b] - lr.iloc[a])
        known[mends[i]] = idx[b]
    Y = pd.DataFrame(Y).T.where(s["uni_m"])
    return (eng._within(Y) - 0.5), pd.Series(known)


def main():
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.inspection import permutation_importance
    from sklearn.linear_model import Ridge
    s = pickle.load(open(sys.argv[1], "rb"))
    eng = Engine(s)
    X = features(s, eng)
    Y, known = target(s, eng)
    names, mends, U = list(X), s["mends"], s["uni_m"]
    cube = np.stack([X[k].to_numpy() for k in names], axis=2)          # month x company x feature
    y, u = Y.reindex(mends).to_numpy(), U.to_numpy()
    preds = {m: pd.DataFrame(np.nan, index=mends, columns=U.columns) for m in ("ridge", "trees")}
    last_fit = {}
    for year in range(2015, mends[-1].year + 1):
        cut = pd.Timestamp(year - 1, 12, 31)
        tr = np.array([(m in known.index) and (known[m] <= cut) for m in mends])
        mask = tr[:, None] & u & np.isfinite(y)
        Xtr, ytr = cube[mask], y[mask]
        te = (mends.year == year)
        models = {"ridge": Ridge(alpha=100.0), "trees": HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=100,
                                                                                         l2_regularization=1.0, random_state=0)}
        for name, mdl in models.items():
            mdl.fit(Xtr, ytr)
            for i in np.where(te)[0]:
                p = np.full(u.shape[1], np.nan)
                p[u[i]] = mdl.predict(cube[i][u[i]])
                preds[name].iloc[i] = p
            last_fit[(name, year)] = mdl
        print(f"fit {year}: {len(ytr):,} rows, {len(names)} features", flush=True)
    stages = [("explore", EXPLORE)] + ([("check", PERIODS["check"])] if "--check" in sys.argv else []) + ([("final", PERIODS["final"])] if "--final" in sys.argv else [])
    lines = [f"ML combination: {len(names)} features, store built {s['built']}", "",
             "| Model | Period | Alpha a year | t | Return | Sharpe | Worst fall | Turnover a year | Years positive |", "|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for name in ("ridge", "trees"):
        sig = eng._within(preds[name].where(U))
        gross, net, turn = eng.portfolio(sig, 0.2)[:3]
        for stage, per in stages:
            st = stats(net, s["mkt"], per)
            res[(name, stage)] = st
            lines.append(f"| {name} | {stage} {per[0][:4]}-{per[1][:4]} | {st['alpha']*100:+.1f}% | {st['t']:.2f} | {st['ret']*100:+.1f}% | {st['sharpe']:.2f} | "
                         f"{st['dd']*100:.0f}% | {turn.loc[per[0]:per[1]].mean()*252/2:.1f}x | {int((st['years']>0).sum())}/{len(st['years'])} |")
        net.to_frame("net").to_csv(os.path.join(HERE, "out", f"ml_combine_{name}.csv")) if len(stages) == 3 else None
    t, r = res[("trees", "explore")], res[("ridge", "explore")]
    ok = bool(t["t"] >= 2.0 and t["alpha"] > r["alpha"])
    lines += ["", f"explore verdict: {'PASS' if ok else 'FAIL'} (trees t {t['t']:.2f} vs 2.0; trees alpha {t['alpha']*100:+.1f}% vs ridge {r['alpha']*100:+.1f}%)"]
    i = np.where((mends.year >= 2015) & (mends.year <= 2019))[0]
    mask = np.zeros_like(u)
    mask[i] = u[i] & np.isfinite(y[i])
    pi = permutation_importance(last_fit[("trees", 2015)], cube[mask], y[mask], n_repeats=3, random_state=0, n_jobs=2)
    top = pd.Series(pi.importances_mean, index=names).sort_values(ascending=False).head(10)
    lines += ["", "Features the 2015 trees lean on most (explore period): " + ", ".join(f"{k} ({v*1e4:.1f})" for k, v in top.items())]
    text = "\n".join(lines)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "ml_combine.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
