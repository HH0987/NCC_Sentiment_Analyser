"""Re-score every stored strategy result under research/reports/DECISIONS.md. No new data is opened.
    python research/studies/rescore.py
"""
import os
from statistics import NormalDist

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
SETS = [("Price strategies (113), 2005-10 and 2018-22", "out/b100_screen1.csv", "out/b100_screen2.csv", ""),
        ("Fundamentals (119), 2012-16 and 2017-22", "out/results_fund/fund_screen1.csv", "out/results_fund/fund_screen2.csv", ""),
        ("Fundamentals within sectors (119)", "out/results_fund/fund_sn_screen1.csv", "out/results_fund/fund_sn_screen2.csv", ""),
        ("Banks (25)", "out/results_broad/bank_screen1.csv", "out/results_broad/bank_screen2.csv", ""),
        ("Smaller companies (119)", "out/results_broad/small_screen1.csv", "out/results_broad/small_screen2.csv", "survivors only: biased")]


def classify(t, yrs):
    s, lo, hi = t / np.sqrt(yrs), (t - 1.645) / np.sqrt(yrs), (t + 1.645) / np.sqrt(yrs)
    return np.where(hi < 0.5, "REJECT", np.where((s >= 0.5) & (lo > 0), "CONTINUE", "UNDETERMINED"))


def bh(p, q=0.10):
    """Benjamini-Hochberg: which results survive at a 10% false-discovery rate."""
    p = np.asarray(p)
    order = np.argsort(p)
    ok = p[order] <= q * (np.arange(len(p)) + 1) / len(p)
    keep = np.zeros(len(p), bool)
    if ok.any():
        keep[order[: np.max(np.where(ok)[0]) + 1]] = True
    return keep


def load(a, b):
    x, y = pd.read_csv(os.path.join(HERE, a)), pd.read_csv(os.path.join(HERE, b))
    m = x.merge(y, on="id", suffixes=("1", "2"))
    m["years"] = m.nyr1 + m.nyr2
    m["t"] = (m.t1 * np.sqrt(m.nyr1) + m.t2 * np.sqrt(m.nyr2)) / np.sqrt(m.years)
    m["sharpe"] = m.t / np.sqrt(m.years)
    m["verdict"] = classify(m.t, m.years)
    m["same_sign"] = np.sign(m.t1) == np.sign(m.t2)
    return m


def main():
    L, allm = ["# Every stored strategy re-scored under the decision standard", "",
               "Both test periods combined for each strategy. No new data opened. t here is on return beyond the market.", "",
               "| Battery | Strategies | Reject | Undetermined | Continue | Continue expected by luck | Survive luck check |", "|---|---|---|---|---|---|---|"], []
    for label, a, b, note in SETS:
        m = load(a, b)
        m["battery"] = label
        m["p"] = [1 - NormalDist().cdf(t) for t in m.t]
        m["fdr"] = bh(m.p)
        c = m.verdict.value_counts()
        need = np.maximum(1.645, 0.5 * np.sqrt(m.years))
        luck = sum(1 - NormalDist().cdf(v) for v in need)
        L.append(f"| {label}{' (' + note + ')' if note else ''} | {len(m)} | {c.get('REJECT', 0)} | {c.get('UNDETERMINED', 0)} | {c.get('CONTINUE', 0)} | {luck:.1f} | {int(m.fdr.sum())} |")
        allm.append(m)
    A = pd.concat(allm, ignore_index=True)
    A["fdr_all"] = bh(A.p)
    c = A.verdict.value_counts()
    L += [f"| **All** | {len(A)} | {c.get('REJECT', 0)} | {c.get('UNDETERMINED', 0)} | {c.get('CONTINUE', 0)} | | {int(A.fdr_all.sum())} |", "",
          "\"Survive luck check\" = still significant after allowing for how many strategies were tried (10% false-discovery rate).", "",
          "## Strategies marked CONTINUE (strongest first)", "", "| Battery | Strategy | Period 1 t | Period 2 t | Combined t | Sharpe | Same sign both periods | Survives luck check |", "|---|---|---|---|---|---|---|---|"]
    for r in A[A.verdict == "CONTINUE"].sort_values("t", ascending=False).itertuples():
        L.append(f"| {r.battery.split(' (')[0]} | {r.name1} | {r.t1:.2f} | {r.t2:.2f} | {r.t:.2f} | {r.sharpe:.2f} | {'yes' if r.same_sign else 'no'} | {'yes' if r.fdr_all else 'no'} |")
    neg = A[(A.t <= -2.5)]
    L += ["", f"Strongly negative (combined t at or below -2.5): {len(neg)} strategies, {int(neg.battery.str.contains('Smaller').sum())} of them in the survivors-only smaller-company set.", ""]
    text = "\n".join(L)
    open(os.path.join(HERE, "reports", "RESCORE.md"), "w").write(text + "\n")
    A.drop(columns=[c for c in A.columns if c.startswith("years") and c != "years"], errors="ignore").round(4).to_csv(os.path.join(HERE, "out", "rescore_all.csv"), index=False)
    print(text)


if __name__ == "__main__":
    main()
