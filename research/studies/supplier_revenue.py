"""PREREG41: revenue pass-through from major customers to suppliers (business link only, no returns).
    python research/studies/supplier_revenue.py
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CODE)
from supplier_squeeze import DATA, OUT, excess, cluster_ols  # noqa: E402


def main():
    F = pd.read_csv(os.path.join(DATA, "fund_q.csv.gz"), parse_dates=["period_end"])
    for c in ("acc_p", "acc_r"):
        F[c] = pd.to_datetime(F[c], utc=True, errors="coerce")
    F["acc"] = F[["acc_p", "acc_r"]].min(axis=1)
    sic = pd.read_csv(os.path.join(DATA, "sic.csv.gz"), index_col=0)["sic"]
    L = pd.read_csv(os.path.join(DATA, "links.csv.gz"), parse_dates=["known"])
    F["sic2"] = pd.to_numeric(F["cik"].map(sic), errors="coerce") // 100
    F["sic1"] = pd.to_numeric(F["cik"].map(sic), errors="coerce") // 1000
    prev = F[["cik", "period_end", "revenue", "cogs"]].copy()
    prev["key"] = prev["period_end"] + pd.Timedelta(days=365)
    F = pd.merge_asof(F.sort_values("period_end"), prev.rename(columns={"revenue": "rev_l", "cogs": "cogs_l", "period_end": "pe_l"}).sort_values("key"),
                      left_on="period_end", right_on="key", by="cik", tolerance=pd.Timedelta(days=20), direction="nearest")
    F["g_rev"] = np.where(F.rev_l > 0, F.revenue / F.rev_l - 1, np.nan)
    F["g_cogs"] = np.where(F.cogs_l > 0, F.cogs / F.cogs_l - 1, np.nan)
    F = excess(F, "g_rev", "x_rev")
    F = excess(F, "g_cogs", "x_cogs")
    F["cq"] = F["period_end"].dt.to_period("Q")

    cust = F.dropna(subset=["acc"])[["cik", "period_end", "x_cogs", "x_rev", "g_cogs", "g_rev", "acc"]].rename(
        columns={"cik": "customer", "period_end": "pe_c", "x_cogs": "c_xcogs", "x_rev": "c_xrev", "g_cogs": "c_gcogs", "g_rev": "c_grev", "acc": "acc_c"})
    rows = []
    for (s, c), g in L.groupby(["supplier", "customer"]):
        cq = cust[cust.customer == c]
        if cq.empty:
            continue
        acc = cq["acc_c"].dt.tz_localize(None)
        for _, lk in g.iterrows():
            m = (acc > lk.known) & (acc <= lk.known + pd.DateOffset(months=15))
            sub = cq[m.values].assign(supplier=s, share=lk.share)
            rows.append(sub)
    P = pd.concat(rows).drop_duplicates(["supplier", "customer", "pe_c"])
    S = F[["cik", "period_end", "x_rev", "g_rev", "revenue", "acc"]].rename(columns={"cik": "supplier", "period_end": "pe_s", "x_rev": "s_xrev", "g_rev": "s_grev", "revenue": "s_rev", "acc": "acc_s"})
    G = pd.merge_asof(P.sort_values("pe_c"), S.sort_values("pe_s"), left_on="pe_c", right_on="pe_s", by="supplier",
                      tolerance=pd.Timedelta(days=45), direction="nearest")
    G["cq"] = G["pe_c"].dt.to_period("Q")
    G["w"] = G["share"] / 100
    out = ["# PREREG41 — Revenue pass-through from major customers to suppliers", ""]
    out += [f"Pairs (supplier × customer quarter): {len(G.dropna(subset=['s_xrev', 'c_xcogs'])):,}", ""]
    out += ["| Version | Period | Coefficient (≈1 if proportional) | t (clustered by supplier) | 95% interval | Pairs | Suppliers |", "|---|---|---|---|---|---|---|"]
    res = {}
    for ver, y, x in (("Excess, customer cost growth", "s_xrev", "c_xcogs"), ("Excess, customer revenue growth", "s_xrev", "c_xrev"),
                      ("Raw, customer cost growth", "s_grev", "c_gcogs")):
        for per, sub in (("2010-2018", G[(G.pe_c.dt.year >= 2010) & (G.pe_c.dt.year <= 2018)]), ("2019-", G[G.pe_c.dt.year >= 2019])):
            d = sub.dropna(subset=[y, x]).copy()
            d = d[d[y].abs() < 3]
            d["xx"] = d[x] * d["w"]
            Z = d[[y, "xx"]] - d[[y, "xx"]].groupby(d["cq"]).transform("mean")
            b, t, n, gq = cluster_ols(Z[y].values, Z[["xx"]].values, d["supplier"].values)
            se = b[1] / t[1]
            res[(ver, per)] = (b[1], t[1])
            out.append(f"| {ver} | {per} | {b[1]:.2f} | {t[1]:.2f} | {b[1]-1.96*se:.2f} to {b[1]+1.96*se:.2f} | {n:,} | {gq:,} |")
    # dollars lost in the worst decile of customer cuts
    d = G.dropna(subset=["s_xrev", "c_xcogs", "s_rev"]).copy()
    b_all = np.mean([res[("Excess, customer cost growth", p)][0] for p in ("2010-2018", "2019-")])
    cut = d[d.c_xcogs <= d.c_xcogs.quantile(0.1)]
    implied = b_all * cut.w * cut.c_xcogs
    out += ["", "## Business lost when a major customer cuts back (worst 10% of customer cost growth)", "",
            f"- Customer excess cost growth: median {cut.c_xcogs.median():.0%}",
            f"- Disclosed share: median {cut.share.median():.0f}%",
            f"- Implied supplier revenue change from that customer: median {implied.median():.1%} of supplier revenue; ${(implied * cut.s_rev).median()/1e6:,.1f}m per quarter (median)",
            f"- Supplier's actual excess revenue growth those quarters: median {cut.s_xrev.median():+.1%} (all pairs: {d.s_xrev.median():+.1%})"]
    first = (G.acc_c < G.acc_s)
    lead = (G.acc_s - G.acc_c).dt.days
    out += ["", "## Is there a window?", "",
            f"- Customer files first in {first.mean():.0%} of pairs; median lead when it does: {lead[first].median():.0f} days",
            f"- When the supplier files first: median {(-lead[~first & lead.notna()]).median():.0f} days ahead"]
    # lost customers
    Ly = L.groupby(["supplier", "customer"])["year"].apply(set)
    sup_years = L.groupby("supplier")["year"].apply(set)
    lost, kept = [], []
    for (s, c), ys in Ly.items():
        for y in ys:
            if y + 1 in sup_years.get(s, set()):
                (kept if y + 1 in ys else lost).append((s, y))
    def fwd(pairs):
        v = []
        for s, y in pairs:
            q = F[(F.cik == s) & (F.period_end.dt.year == y + 1)]["x_rev"]
            if len(q):
                v.append(q.mean())
        return np.array(v)
    fl, fk = fwd(lost), fwd(kept)
    tdiff = (np.nanmean(fl) - np.nanmean(fk)) / np.sqrt(np.nanvar(fl) / len(fl) + np.nanvar(fk) / len(fk))
    out += ["", "## Suppliers that stop naming a customer (noisy: extraction misses look like losses)", "",
            f"- Lost: {len(fl):,} supplier-years; following-year excess revenue growth mean {np.nanmean(fl):+.1%}, median {np.nanmedian(fl):+.1%}",
            f"- Kept: {len(fk):,}; mean {np.nanmean(fk):+.1%}, median {np.nanmedian(fk):+.1%}",
            f"- Difference t: {tdiff:.2f}"]
    ok = all(res[("Excess, customer cost growth", p)][0] > 0 and res[("Excess, customer cost growth", p)][1] >= 2 for p in ("2010-2018", "2019-"))
    out += ["", f"## Reading: link {'HOLDS' if ok else 'does NOT hold'} (main version, both periods)"]
    open(os.path.join(OUT, "supplier_revenue.md"), "w").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
