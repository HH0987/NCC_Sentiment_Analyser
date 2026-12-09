"""Every filing figure against next month's return. Rules: research/prereg/PREREG26.md.
    python research/studies/filing_scan.py <lab_store_large.pkl> <xbrl_annual.pkl.gz>
"""
import os
import pickle
import sys
from statistics import NormalDist

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from battery import nw_t  # noqa: E402
from lab import Engine  # noqa: E402
from ml_combine import target  # noqa: E402

SEARCH, HOLD = ("2012-01-01", "2019-12-31"), ("2020-01-01", "2026-12-31")


def asof(rec, col, mends, cols):
    """Month-end panel of rec[col], known from the day after filing, dropped when over 550 days old."""
    r = rec.dropna(subset=[col]).sort_values(["avail", "end"]).drop_duplicates(["ticker", "avail"], keep="last")
    if r.empty:
        return None
    V = r.pivot(index="avail", columns="ticker", values=col)
    E = r.assign(e=r["end"].astype("int64")).pivot(index="avail", columns="ticker", values="e")
    ix = V.index.union(mends)
    V, E = V.reindex(ix).ffill().reindex(mends), E.reindex(ix).ffill().reindex(mends)
    age = (mends.astype("int64").to_numpy()[:, None] - E.to_numpy()) / 86400e9
    return V.where(age <= 550).reindex(columns=cols)


def rowcorr(A, B, min_n=100):
    a, b = A.to_numpy(float), B.to_numpy(float)
    m = np.isfinite(a) & np.isfinite(b)
    n = m.sum(axis=1)
    a, b = np.where(m, a, 0.0), np.where(m, b, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ma, mb = a.sum(1) / n, b.sum(1) / n
        da, db = np.where(m, a - ma[:, None], 0.0), np.where(m, b - mb[:, None], 0.0)
        c = (da * db).sum(1) / np.sqrt((da ** 2).sum(1) * (db ** 2).sum(1))
    return pd.Series(np.where(n >= min_n, c, np.nan), index=A.index), n


def bh(p, q=0.10):
    p = np.asarray(p)
    o = np.argsort(p)
    ok = p[o] <= q * (np.arange(len(p)) + 1) / len(p)
    keep = np.zeros(len(p), bool)
    if ok.any():
        keep[o[: np.max(np.where(ok)[0]) + 1]] = True
    return keep


def main():
    s = pickle.load(open(sys.argv[1], "rb"))
    x = pd.read_pickle(sys.argv[2])
    eng = Engine(s)
    Y, _ = target(s, eng)
    mends, U = s["mends"], s["uni_m"]
    Y = Y.reindex(mends)
    x["ticker"], x["tag"] = x["ticker"].astype(str), x["tag"].astype(str)
    x = x[x.ticker.isin(U.columns)]
    cov = x[x.end >= "2012-01-01"].groupby("tag").ticker.nunique()
    tags = sorted(cov[cov >= 150].index)
    at = x[x.tag == "Assets"].set_index(["ticker", "end"])["val"]
    at = at[at > 0]
    rows = []
    for k, tag in enumerate(tags):
        r = x[x.tag == tag].sort_values(["ticker", "end"]).copy()
        r["at"] = at.reindex(pd.MultiIndex.from_frame(r[["ticker", "end"]])).to_numpy()
        gap = r.groupby("ticker")["end"].diff().dt.days
        ok = gap.between(330, 400)
        r["level"] = r["val"] / r["at"]
        r["change"] = ((r["val"] - r.groupby("ticker")["val"].shift(1)) / r.groupby("ticker")["at"].shift(1)).where(ok)
        r["avail"] = r["filed"] + pd.Timedelta(days=1)
        for kind in ("level", "change"):
            if tag == "Assets" and kind == "level":
                continue
            F = asof(r.replace([np.inf, -np.inf], np.nan), kind, mends, U.columns)
            if F is None:
                continue
            FU = F.where(U)
            if (FU.nunique(axis=1) / FU.notna().sum(axis=1).replace(0, np.nan)).median() < 0.5:
                continue                                    # nearly constant figure: ranks would be all ties (see amendment 1)
            R = eng._within(FU) - 0.5
            ic, n = rowcorr(R, Y)
            out = dict(feature=f"{tag} ({kind})", tag=tag, kind=kind)
            for name, (lo, hi) in (("s", SEARCH), ("h", HOLD)):
                v = ic.loc[lo:hi].dropna()
                out[f"n_{name}"], out[f"ic_{name}"], out[f"t_{name}"] = len(v), (v.mean() if len(v) else np.nan), (nw_t(v.to_numpy(), lags=11) if len(v) >= 48 else np.nan)
                out[f"cos_{name}"] = float(np.nanmean(np.where(n[(ic.index >= lo) & (ic.index <= hi)] >= 100, n[(ic.index >= lo) & (ic.index <= hi)], np.nan))) if len(v) else np.nan
            rows.append(out)
        if k % 80 == 0:
            print(k, len(tags), flush=True)
    A = pd.DataFrame(rows)
    A.round(5).to_csv(os.path.join(HERE, "out", "filing_scan_all.csv"), index=False)
    B = A.dropna(subset=["t_s", "t_h"]).copy()
    B["p_s"] = [2 * (1 - NormalDist().cdf(abs(t))) for t in B.t_s]
    B["fdr"] = bh(B.p_s)
    B["same"] = np.sign(B.t_s) == np.sign(B.t_h)
    rho = B.t_s.rank().corr(B.t_h.rank())
    sig = B[B.t_s.abs() >= 2]
    both = sig[(sig.t_h.abs() >= 2) & sig.same]
    exp_both = len(sig) * 0.0455 / 2
    L = ["## Every filing figure against next month's return", "",
         f"{len(tags)} figures reported by at least 150 companies; {len(A)} features built; {len(B)} with enough months in both periods.",
         f"Search 2012-2019, hold-out 2020 to {mends[-1].date()}. Correlations are before costs.", "",
         "| Measure | Value |", "|---|---|",
         f"| Features with search-period t beyond +/-2 | {len(sig)} of {len(B)} (about {len(B)*0.0455:.0f} expected by luck) |",
         f"| Significant after allowing for the number tested (10% false-discovery rate) | {int(B.fdr.sum())} |",
         f"| Of the +/-2 group: same sign in the hold-out | {int(sig.same.sum())} of {len(sig)} |",
         f"| Of the +/-2 group: beyond +/-2 again, same sign | {len(both)} (about {exp_both:.1f} expected by luck) |",
         f"| Does search t predict hold-out t across all features? (rank correlation) | {rho:+.2f} |",
         f"| Typical size of a correlation (median absolute, search / hold-out) | {B.ic_s.abs().median():.3f} / {B.ic_h.abs().median():.3f} |", ""]
    def table(title, d):
        o = ["### " + title, "", "| Feature | Companies | Search correlation | t | Hold-out correlation | t |", "|---|---|---|---|---|---|"]
        for r in d.itertuples():
            o.append(f"| {r.feature} | {r.cos_s:.0f} | {r.ic_s:+.3f} | {r.t_s:.2f} | {r.ic_h:+.3f} | {r.t_h:.2f} |")
        return o + [""]
    L += table("Survive the luck check in the search period", B[B.fdr].reindex(B[B.fdr].t_s.abs().sort_values(ascending=False).index)) if B.fdr.any() else []
    L += table("Beyond +/-2 in both periods with the same sign", both.reindex(both.t_s.abs().sort_values(ascending=False).index)) if len(both) else []
    L += table("The 15 strongest in the search period", B.reindex(B.t_s.abs().sort_values(ascending=False).index).head(15))
    B["t_all"] = (B.t_s * np.sqrt(B.n_s) + B.t_h * np.sqrt(B.n_h)) / np.sqrt(B.n_s + B.n_h)
    L += table("The 15 strongest over both periods together (information; found using the hold-out)", B.reindex(B.t_all.abs().sort_values(ascending=False).index).head(15))
    text = "\n".join(L)
    open(os.path.join(HERE, "out", "filing_scan.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
