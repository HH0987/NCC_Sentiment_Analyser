"""PREREG42: short suppliers in the window between a major customer's reported cut and the supplier's own report.
    python research/studies/supplier_cut.py
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CODE)
from supplier_squeeze import DATA, OUT, excess, effective, cluster_ols, french_inputs, ind_of, nw_t, verdict  # noqa: E402

SCREEN_END, HOLD_START = "2018-12-31", "2019-01-01"


def main():
    F = pd.read_csv(os.path.join(DATA, "fund_q.csv.gz"), parse_dates=["period_end"])
    for c in ("acc_p", "acc_r"):
        F[c] = pd.to_datetime(F[c], utc=True, errors="coerce")
    F["acc"] = F[["acc_p", "acc_r"]].min(axis=1)
    sic = pd.read_csv(os.path.join(DATA, "sic.csv.gz"), index_col=0)["sic"]
    L = pd.read_csv(os.path.join(DATA, "links.csv.gz"), parse_dates=["known"])
    T = pd.read_csv(os.path.join(DATA, "tickers.csv.gz"))
    tick = T.drop_duplicates("cik").set_index("cik")["ticker"]
    C = pd.read_parquet(os.path.join(DATA, "close.parquet")).astype("float64")
    C.index = pd.to_datetime(C.index)
    fac, ind, rng = french_inputs()
    days = C.index.intersection(fac.index)
    C, fac, ind = C.reindex(days), fac.reindex(days), ind.reindex(days)
    R = C.pct_change(fill_method=None).where(lambda x: x.abs() < 0.8)

    F["sic2"] = pd.to_numeric(F["cik"].map(sic), errors="coerce") // 100
    F["sic1"] = pd.to_numeric(F["cik"].map(sic), errors="coerce") // 1000
    prev = F[["cik", "period_end", "cogs"]].copy()
    prev["key"] = prev["period_end"] + pd.Timedelta(days=365)
    F = pd.merge_asof(F.sort_values("period_end"), prev.rename(columns={"cogs": "cogs_l", "period_end": "pe_l"}).sort_values("key"),
                      left_on="period_end", right_on="key", by="cik", tolerance=pd.Timedelta(days=20), direction="nearest")
    F["g_cogs"] = np.where(F.cogs_l > 0, F.cogs / F.cogs_l - 1, np.nan)
    F = excess(F, "g_cogs", "x_cogs")
    F["cq"] = F["period_end"].dt.to_period("Q")
    Fe = F.dropna(subset=["x_cogs", "acc"]).copy()
    lo = Fe.groupby("cq")["x_cogs"].transform(lambda s: s.quantile(0.1))
    hi = Fe.groupby("cq")["x_cogs"].transform(lambda s: s.quantile(0.9))
    Fe["kind"] = np.where((Fe.x_cogs <= lo) & (Fe.x_cogs <= -0.05), "cut", np.where((Fe.x_cogs >= hi) & (Fe.x_cogs >= 0.05), "growth", ""))
    E = Fe[Fe.kind != ""][["cik", "period_end", "x_cogs", "acc", "kind"]].rename(columns={"cik": "customer", "period_end": "pe_c", "acc": "acc_c"})
    E["eff_c"] = effective(E["acc_c"], days)
    S = F.dropna(subset=["acc"])[["cik", "period_end", "acc"]].rename(columns={"cik": "supplier", "period_end": "pe_s", "acc": "acc_s"})
    S["eff_s"] = effective(S["acc_s"], days)

    ev = []
    for _, e in E.iterrows():
        if e.eff_c + 2 >= len(days):
            continue
        dt = days[e.eff_c]
        lk = L[(L.customer == e.customer) & (L.known < dt) & (L.known + pd.DateOffset(months=15) >= dt) & (L.share >= 10)]
        lk = lk.sort_values("known").drop_duplicates("supplier", keep="last")
        for _, l in lk.iterrows():
            sq = S[(S.supplier == l.supplier) & ((S.pe_s - e.pe_c).abs() <= pd.Timedelta(days=45))]
            if sq.empty:
                continue
            s_eff = int(sq.eff_s.min())
            ev.append((e.kind, int(l.supplier), int(e.customer), l.share, e.x_cogs, int(e.eff_c), s_eff))
    EV = pd.DataFrame(ev, columns=["kind", "supplier", "customer", "share", "x_cogs", "eff_c", "eff_s"])
    EV["s_tk"], EV["c_tk"] = EV.supplier.map(tick), EV.customer.map(tick)
    EV["entry"] = EV.eff_c + 1
    EV["window"] = EV.eff_s >= EV.entry + 2
    counts = EV.groupby(["kind", "window"]).size().to_dict()
    EV = EV[EV.s_tk.isin(C.columns)]
    counts_p = EV.groupby(["kind", "window"]).size().to_dict()

    def position(row, entry, exit_):
        exit_ = min(exit_, len(days) - 1)
        if entry + 1 >= len(days) or exit_ <= entry:
            return None
        X = fac[["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"]].copy()
        X["Ind"] = ind[ind_of(sic.get(row.supplier), rng)] - fac["RF"]
        if isinstance(row.c_tk, str) and row.c_tk in R.columns:
            X["Cust"] = R[row.c_tk] - fac["RF"]
        y = R[row.s_tk] - fac["RF"]
        d = pd.concat([y.rename("y"), X], axis=1).iloc[max(entry - 280, 0):entry - 30].dropna()
        if len(d) < 120:
            return None
        b, *_ = np.linalg.lstsq(np.c_[np.ones(len(d)), d.drop(columns="y").values], d["y"].values, rcond=None)
        hd = pd.concat([y.rename("y"), X], axis=1).iloc[entry + 1:exit_ + 1].dropna(subset=["y"]).fillna(0)
        if hd.empty:
            return None
        return pd.Series((hd["y"] - hd.drop(columns="y").values @ b[1:]).values, index=hd.index)

    def book(sub, side, mode):
        pos, rec, busy = {}, [], {}
        for i, row in sub.sort_values("entry").iterrows():
            entry = int(row.entry) + (126 if mode == "shift" else 0)
            if mode == "after":
                exit_ = entry + 10
            else:
                exit_ = min(int(row.eff_s) + 1, int(row.entry) + 63) + (126 if mode == "shift" else 0)
            if busy.get(row.supplier, -1) >= entry:
                continue
            abn = position(row, entry, exit_)
            if abn is None:
                continue
            busy[row.supplier] = exit_
            net = side * abn - (0.03 / 252 if side < 0 else 0)
            net.iloc[0] -= 0.0032
            net.iloc[-1] -= 0.0032
            pos[i] = net
            rec.append(dict(i=i, entry=days[min(entry, len(days) - 1)], car=abn.sum(), hold=len(abn)))
        return pos, pd.DataFrame(rec)

    def series(pos, rec, a, b):
        if not pos:
            return None
        ent = rec.set_index("i")["entry"]
        keep = [k for k in pos if pd.Timestamp(a) <= ent[k] <= pd.Timestamp(b)]
        if not keep:
            return None
        M = pd.concat([pos[k] for k in keep], axis=1).mean(axis=1)
        full = pd.Series(0.0, index=days[(days >= pd.Timestamp(a)) & (days <= M.index.max())])
        full.loc[M.index] = M
        return full, len(keep)

    W = EV[EV.window]
    books = {"Short: customer cut (primary)": book(W[W.kind == "cut"], -1, "base"),
             "Long: customer growth": book(W[W.kind == "growth"], +1, "base"),
             "Placebo: cut, 126 days later": book(W[W.kind == "cut"], -1, "shift"),
             "Placebo: cut, supplier already reported": book(EV[(EV.kind == "cut") & (~EV.window)], -1, "after")}
    periods = {"2010-2018": ("2010-01-01", SCREEN_END), "2019-": (HOLD_START, "2100-01-01")}
    rows, ser = [], {}
    for lab, (pos, rec) in books.items():
        for per, (a, b) in periods.items():
            r = series(pos, rec, a, b) if len(rec) else None
            if r is None or len(r[0]) < 60:
                rows.append((lab, per, None))
                continue
            s, n = r
            ser[(lab, per)] = s
            t = nw_t(s.values)
            rows.append((lab, per, dict(n=n, ann=s.mean() * 252, t=t, v=verdict(t, len(s) / 252))))
    for per in periods:
        a_, b_ = ser.get(("Short: customer cut (primary)", per)), ser.get(("Long: customer growth", per))
        if a_ is not None and b_ is not None:
            idx = a_.index.union(b_.index)
            s = 0.5 * a_.reindex(idx).fillna(0) + 0.5 * b_.reindex(idx).fillna(0)
            t = nw_t(s.values)
            rows.append(("Long-short (both)", per, dict(n=np.nan, ann=s.mean() * 252, t=t, v=verdict(t, len(s) / 252))))

    out = ["# PREREG42 — Short suppliers between a major customer's reported cut and their own report", "",
           f"Events (supplier × customer filing) by kind and whether a window exists: {counts}. With supplier prices: {counts_p}.", "",
           "Net of 30 bps each way, 4 bps hedge, 3%/yr borrow on shorts. Factor-hedged (French 5 + momentum + industry + customer's own return), intercept excluded. Calendar time, equal weight.", "",
           "| Book | Period | Positions | Annual return (net) | NW t | Sharpe (90% range) | Verdict |", "|---|---|---|---|---|---|---|"]
    for lab, per, v in rows:
        if v is None:
            out.append(f"| {lab} | {per} | – | – | – | – | too few |")
        else:
            S_, lo_, hi_, vd = v["v"]
            n = "–" if pd.isna(v["n"]) else v["n"]
            out.append(f"| {lab} | {per} | {n} | {v['ann']:+.1%} | {v['t']:.2f} | {S_:.2f} ({lo_:.2f} to {hi_:.2f}) | {vd} |")
    out += ["", "## Supplier abnormal return over the window (before costs; positive = supplier rose)", "",
            "| Book | Period | Events | Mean CAR | t (clustered by month) | Median days held |", "|---|---|---|---|---|---|"]
    for lab, (pos, rec) in books.items():
        if not len(rec):
            continue
        for per, (a, b) in periods.items():
            d = rec[(rec.entry >= pd.Timestamp(a)) & (rec.entry <= pd.Timestamp(b))]
            if len(d) < 10:
                continue
            bb, tt, n, g = cluster_ols(d["car"].values, np.zeros((len(d), 0)), d["entry"].dt.to_period("M").astype(str).values)
            out.append(f"| {lab} | {per} | {n} | {bb[0]:+.2%} | {tt[0]:.2f} | {d.hold.median():.0f} |")
    hv = [v for lab, per, v in rows if lab.startswith("Short") and per == "2019-"]
    out += ["", "## Decision", "", f"- Hold-out short book: {hv[0]['v'][3] if hv and hv[0] else 'too few events'}"]
    open(os.path.join(OUT, "supplier_cut.md"), "w").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
