"""Random feature search with a hold-out. Rules: research/prereg/PREREG25.md.
    python research/studies/random_search.py <lab_store_large.pkl> [n]
"""
import os
import pickle
import sys
import time

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from lab import Engine, stats  # noqa: E402
from ml_combine import features  # noqa: E402

SEARCH, HOLD = ("2012-01-01", "2019-12-31"), ("2020-01-01", "2026-12-31")


def verdict(t, years):
    s, lo, hi = t / np.sqrt(years), (t - 1.645) / np.sqrt(years), (t + 1.645) / np.sqrt(years)
    return "REJECT" if hi < 0.5 else ("CONTINUE" if (s >= 0.5 and lo > 0) else "UNDETERMINED")


def main():
    s = pickle.load(open(sys.argv[1], "rb"))
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    eng = Engine(s)
    X = features(s, eng)
    names = list(X)
    rng = np.random.default_rng(0)
    rows, t0 = [], time.time()
    hold_years = (min(pd.Timestamp(HOLD[1]), s["idx"][-1]) - pd.Timestamp(HOLD[0])).days / 365.25
    for i in range(n):
        a, b = rng.choice(len(names), 2, replace=False)
        sa, sb = rng.choice([-1, 1], 2)
        sig = sa * X[names[a]] + sb * X[names[b]]
        net = eng.portfolio(eng._within(sig.where(s["uni_m"])), 0.2)[1]
        p, h = stats(net, s["mkt"], SEARCH), stats(net, s["mkt"], HOLD)
        rows.append(dict(rule=f"{'+' if sa > 0 else '-'}{names[a]} {'+' if sb > 0 else '-'}{names[b]}", t_search=p["t"], a_search=p["alpha"], sh_search=p["sharpe"],
                         t_hold=h["t"], a_hold=h["alpha"], sh_hold=h["sharpe"]))
        if i == 4:
            print(f"{(time.time()-t0)/5:.1f}s each", flush=True)
    R = pd.DataFrame(rows)
    R["v_search"], R["v_hold"] = [verdict(t, 8.0) for t in R.t_search], [verdict(t, hold_years) for t in R.t_hold]
    rho = R.t_search.rank().corr(R.t_hold.rank())
    top = R.sort_values("t_search", ascending=False).head(20)
    cs, both = (R.v_search == "CONTINUE"), ((R.v_search == "CONTINUE") & (R.v_hold == "CONTINUE"))
    L = [f"## Random feature search: {n} random two-feature strategies", "", f"Search 2012-2019; hold-out 2020 to {s['idx'][-1].date()} ({hold_years:.1f} years).", "",
         "| Measure | Value |", "|---|---|",
         f"| All {n}: average search t / hold-out t | {R.t_search.mean():+.2f} / {R.t_hold.mean():+.2f} |",
         f"| Does search t predict hold-out t? (rank correlation) | {rho:+.2f} |",
         f"| Best 20 in the search: average search t / Sharpe | {top.t_search.mean():+.2f} / {top.sh_search.mean():+.2f} |",
         f"| The same 20 in the hold-out: average t / Sharpe / return beyond market | {top.t_hold.mean():+.2f} / {top.sh_hold.mean():+.2f} / {top.a_hold.mean()*100:+.1f}% |",
         f"| The same 20: positive in the hold-out | {(top.a_hold > 0).sum()} of 20 |",
         f"| CONTINUE in the search | {cs.sum()} |", f"| Of those, CONTINUE again in the hold-out | {both.sum()} (hold-out CONTINUE rate among all {n}: {(R.v_hold=='CONTINUE').mean()*100:.0f}%) |",
         "", "### The best 20 found by searching", "", "| Rule | Search t | Search return | Hold-out t | Hold-out return |", "|---|---|---|---|---|"]
    for r in top.itertuples():
        L.append(f"| {r.rule} | {r.t_search:.2f} | {r.a_search*100:+.1f}% | {r.t_hold:.2f} | {r.a_hold*100:+.1f}% |")
    ok = bool(rho > 0.15 and top.sh_hold.mean() >= 0.3)
    L += ["", f"reading: {'searching finds something that lasts' if ok else 'a good back-test from random search is luck on this data'} (correlation {rho:+.2f}; best-20 hold-out Sharpe {top.sh_hold.mean():+.2f})"]
    text = "\n".join(L)
    open(os.path.join(HERE, "out", "random_search.md"), "w").write(text + "\n")
    R.round(4).to_csv(os.path.join(HERE, "out", "random_search.csv"), index=False)
    print(text)


if __name__ == "__main__":
    main()
