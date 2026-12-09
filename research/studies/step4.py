"""Step 4 for 24 chains: does the market's reaction over results season follow the prediction? Rules: research/prereg/PREREG28.md.
    python research/studies/step4.py <lab_store_large.pkl> <xbrl_annual.pkl.gz>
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
from filing_scan import asof, bh  # noqa: E402
from lab import Engine  # noqa: E402


def main():
    s = pickle.load(open(sys.argv[1], "rb"))
    x = pd.read_pickle(sys.argv[2])
    x["ticker"], x["tag"] = x["ticker"].astype(str), x["tag"].astype(str)
    eng = Engine(s)
    F = {k: v.astype("float64") for k, v in s["fields"].items()}
    mends, U, idx = s["mends"], s["uni_m"], s["idx"]
    pos = lambda d: d.where(d > 0)
    rk = lambda d: eng._within(d.replace([np.inf, -np.inf], np.nan).where(U)) - 0.5
    ya = lambda d: d.shift(12)
    at, mc = pos(F["at"]), pos(F["mcap"])

    def panel(tag, tf=None):
        r = x[x.tag == tag].sort_values(["ticker", "end"]).copy()
        if tf:
            r = tf(r)
        r["avail"] = r["filed"] + pd.Timedelta(days=1)
        return asof(r, "val", mends, U.columns)

    def rdcap(r):
        g = r.groupby("ticker")["val"]
        r["val"] = r["val"] + sum(w * g.shift(k).fillna(0.0) for k, w in ((1, .8), (2, .6), (3, .4), (4, .2)))
        return r

    due = (panel("LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths").fillna(0) + panel("LongTermDebtMaturitiesRepaymentsOfPrincipalInYearTwo").fillna(0)).where(lambda d: d > 0)
    rate = (F["intexp"] / pos(F["debt"])).where(lambda d: (d > 0) & (d < 0.25))
    sbc = panel("ShareBasedCompensation")
    sbc = sbc.where(sbc.notna(), panel("AllocatedShareBasedCompensationExpense"))
    g = lambda k: F[k] / pos(ya(F[k])) - 1
    C = {  # name: (signal, predicted sign of the reaction)
        "1 Cheap debt falling due": ((rk(due / pos(F["opi"])) + rk(-rate)).where(due.notna() & rate.notna()), -1),
        "2 Research capital to market value": (panel("ResearchAndDevelopmentExpense", rdcap).where(lambda d: d > 0) / mc, +1),
        "3 Share pay to market value": (sbc.where(sbc > 0) / mc, -1),
        "4 Profit not backed by cash": ((F["ni"] - F["ocf"]) / at, -1),
        "5 Receivables outgrowing sales": (g("rec") - g("rev"), -1),
        "6 Stock outgrowing cost of sales": (g("inv") - g("cogs"), -1),
        "7 Paying suppliers more slowly": (F["dpo"] - ya(F["dpo"]), -1),
        "8 Deferred revenue growing": ((F["defrev"] - ya(F["defrev"])) / pos(F["rev"]), +1),
        "9 Fast asset growth": (g("at"), -1),
        "10 Capital spending below depreciation": (-(F["capex"] / pos(F["da"])), -1),
        "11 Goodwill-heavy": (F["gw"].where(F["gw"] > 0) / at, -1),
        "12 Cash tax far below tax charge": (-(F["taxpaid"] / pos(F["tax"])), -1),
        "13 Debt-funded buybacks": ((rk(F["buyb"] / mc) + rk((F["netdebt"] - ya(F["netdebt"])) / at)).where(F["buyb"] > 0), -1),
        "14 Cash cycle lengthening": (F["ccc"] - ya(F["ccc"]), -1),
        "15 Gross margin widening": (F["gp"] / pos(F["rev"]) - ya(F["gp"] / pos(F["rev"])), +1),
        "16 Thin interest cover": (-(F["opi"] / pos(F["intexp"])), -1),
        "17 Bad-debt allowance shrinking": (-(F["allow"] / pos(F["rec"]) - ya(F["allow"] / pos(F["rec"]))), -1),
        "18 Drawing on the credit line": ((F["revolver"].fillna(0) - ya(F["revolver"].fillna(0))).where(F["revolver"].notna() | ya(F["revolver"]).notna()) / at, -1),
        "19 Little cash against near-term debt": (-(F["cash"] / pos(F["std"])), -1),
        "20 Currency gains in profit": (F["fxgl"] / pos(F["pretax"].abs()), -1),
        "21 Filing later than last year": (F["filing_delay"] - ya(F["filing_delay"]), -1),
        "22 Dividend not covered by cash flow": (-(F["fcf"] / pos(F["div"])), -1),
        "23 Issuing shares": (F["isseq"] / mc, -1),
        "24 Supplier days far above peers": (F["dpo"], -1),
    }
    # events: one per company and financial year
    ev = x[(x.tag == "Assets") & (x.end >= "2012-06-01")][["ticker", "end", "filed"]].drop_duplicates(["ticker", "end"])
    ev = ev[ev.ticker.isin(U.columns) & ((ev.filed - ev.end).dt.days.between(15, 150))]
    a = idx.searchsorted(ev.end.to_numpy(), side="right") - 1
    f = idx.searchsorted(ev.filed.to_numpy(), side="left")
    ok = (a > 0) & (f + 2 < len(idx))
    ev, a, f = ev[ok].copy(), a[ok], f[ok]
    adj = s["ret"].astype("float64").sub(s["mkt"], axis=0).fillna(0.0).cumsum().to_numpy()
    col = pd.Index(s["ret"].columns).get_indexer(ev.ticker)
    ev["wide"] = adj[f + 2, col] - adj[a, col]
    ev["narrow"] = adj[f + 2, col] - adj[np.maximum(f - 2, 0), col]
    m0 = mends.searchsorted((ev.end - pd.Timedelta(days=5)).to_numpy(), side="right") - 1
    ev["m0"], ev["year"] = m0, ev.end.dt.year
    ucol = U.columns.get_indexer(ev.ticker)
    ev = ev[(m0 >= 0) & U.to_numpy()[np.maximum(m0, 0), ucol]]
    ev["sector"] = s["sectors"].reindex(ev.ticker).to_numpy()
    for w in ("wide", "narrow"):
        ev[w] = ev[w].clip(-0.6, 0.6)
        ev[w + "_adj"] = ev[w] - ev.groupby(["year", "sector"])[w].transform("mean")
    ucol = U.columns.get_indexer(ev.ticker)
    rows = []
    for name, (sig, sign) in C.items():
        R = rk(sig).to_numpy()
        e = ev.assign(sr=R[ev.m0.to_numpy(), ucol]).dropna(subset=["sr"])
        out = dict(chain=name, predicted="better" if sign > 0 else "worse", events=len(e), per_year=int(e.groupby("year").size().median()))
        for w in ("wide", "narrow"):
            ic, sp = [], []
            for y, gq in e.groupby("year"):
                if len(gq) < 60:
                    continue
                ic.append(gq.sr.rank().corr(gq[w + "_adj"].rank()))
                q = gq.sr.rank(pct=True)
                sp.append(gq.loc[q >= 0.8, w + "_adj"].mean() - gq.loc[q <= 0.2, w + "_adj"].mean())
            ic, sp = np.array(ic), np.array(sp) * sign          # sp: return of the predicted trade (long predicted-better side)
            ic = ic * sign
            t = lambda v: v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 3 else np.nan
            out.update({f"ic_{w}": ic.mean(), f"t_ic_{w}": t(ic), f"sp_{w}": sp.mean() * 1e4, f"t_sp_{w}": t(sp), f"n_{w}": len(ic), f"pos_{w}": int((sp > 0).sum()),
                        f"net_{w}": (sp.mean() - 0.004) * 1e4, f"t_net_{w}": t(sp - 0.004)})
        rows.append(out)
    A = pd.DataFrame(rows)
    A["p"] = [2 * (1 - NormalDist().cdf(abs(v))) for v in A.t_sp_wide.fillna(0)]
    A["fdr"] = bh(A.p)
    A.round(4).to_csv(os.path.join(HERE, "out", "step4.csv"), index=False)
    L = [f"## Step 4 for 24 chains: does the share's reaction over results season follow the prediction?", "",
         f"{len(ev):,} company-years, financial years {ev.year.min()} to {ev.year.max()}; results season averages {int((f - a).mean())} trading days.",
         "Positive = the reaction went the way the chain predicted. Spread = predicted-better fifth minus predicted-worse fifth, within sector.", "",
         "| Chain | Predicted | Companies a year | Spread bps | t | Years right | After 40 bps | t | Annual-report days only, bps | t |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in A.sort_values("t_sp_wide", ascending=False).itertuples():
        L.append(f"| {r.chain} | {r.predicted} | {r.per_year} | {r.sp_wide:+.0f} | {r.t_sp_wide:.2f} | {r.pos_wide}/{r.n_wide} | {r.net_wide:+.0f} | {r.t_net_wide:.2f} | {r.sp_narrow:+.0f} | {r.t_sp_narrow:.2f} |")
    good = A[(A.t_sp_wide >= 2.2)]
    wrong = A[(A.t_sp_wide <= -2.2)]
    L += ["", f"Chains whose step 4 holds (t at or above 2.2): {len(good)} of {len(A)}; about {len(A)*0.025:.1f} expected by luck. Went significantly the wrong way: {len(wrong)}.",
          f"Surviving the luck check across all 24 (either direction): {int(A.fdr.sum())}" + (": " + ", ".join(A[A.fdr].chain) if A.fdr.any() else "."),
          f"Average spread across all 24 chains: {A.sp_wide.mean():+.0f} bps; chains with the predicted sign: {(A.sp_wide > 0).sum()} of {len(A)}."]
    text = "\n".join(L)
    open(os.path.join(HERE, "out", "step4.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
