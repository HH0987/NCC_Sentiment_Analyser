"""Four five-step strategies. Rules: research/prereg/PREREG27.md.
    python research/studies/chains.py <lab_store_large.pkl> <xbrl_annual.pkl.gz>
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
from lab import Engine, stats  # noqa: E402

FULL, P1, P2 = ("2012-01-01", "2026-12-31"), ("2012-01-01", "2019-12-31"), ("2020-01-01", "2026-12-31")


def verdict(t, years):
    s, lo, hi = t / np.sqrt(years), (t - 1.645) / np.sqrt(years), (t + 1.645) / np.sqrt(years)
    return s, lo, hi, ("REJECT" if hi < 0.5 else ("CONTINUE" if (s >= 0.5 and lo > 0) else "UNDETERMINED"))


def main():
    s = pickle.load(open(sys.argv[1], "rb"))
    x = pd.read_pickle(sys.argv[2])
    x["ticker"], x["tag"] = x["ticker"].astype(str), x["tag"].astype(str)
    eng = Engine(s)
    F = {k: v.astype("float64") for k, v in s["fields"].items()}
    mends, U = s["mends"], s["uni_m"]
    pos = lambda d: d.where(d > 0)
    rk = lambda d: eng._within(d.replace([np.inf, -np.inf], np.nan).where(U)) - 0.5
    years = (s["idx"][-1] - pd.Timestamp(FULL[0])).days / 365.25

    def panel(tag, transform=None):
        r = x[x.tag == tag].sort_values(["ticker", "end"]).copy()
        if transform:
            r = transform(r)
        r["avail"] = r["filed"] + pd.Timedelta(days=1)
        return asof(r, "val", mends, U.columns)

    def rd_capital(r):
        g = r.groupby("ticker")["val"]
        r["val"] = r["val"] + sum(w * g.shift(k).fillna(0.0) for k, w in ((1, 0.8), (2, 0.6), (3, 0.4), (4, 0.2)))
        return r

    due = panel("LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths").fillna(0) + panel("LongTermDebtMaturitiesRepaymentsOfPrincipalInYearTwo").fillna(0)
    due = due.where(due > 0)
    rate = (F["intexp"] / pos(F["debt"])).where(lambda d: (d > 0) & (d < 0.25))
    c1 = (rk(due / pos(F["opi"])) + rk(-rate)).where(due.notna() & rate.notna())
    rdc = panel("ResearchAndDevelopmentExpense", rd_capital).where(lambda d: d > 0)
    c2 = rdc / pos(F["mcap"])
    sbc = panel("ShareBasedCompensation")
    sbc = sbc.where(sbc.notna(), panel("AllocatedShareBasedCompensationExpense")).fillna(0.0)
    c3 = (F["fcf"] - sbc) / pos(F["mcap"])
    lev = (F["netdebt"] / pos(F["ebitda"])).where(F["ebitda"] > 0)

    def run(sig, when=None):
        g, n = eng.portfolio(rk(sig) + 0.5, 0.2, when=when)[:2]
        return g, n

    strat = {}
    g, n = run(-c1, ["yields_up"]); strat["1 Refinancing wall (only when yields rising)"] = n
    strat["   same, all the time (information)"] = run(-c1)[1]
    strat["2 Hidden assets: research capital to market value"] = run(c2)[1]
    strat["3 Owner earnings: free cash flow less share pay"] = run(c3)[1]
    strat["   plain free cash flow to market value (comparison)"] = run(F["fcf"] / pos(F["mcap"]))[1]
    gd, nd = run(lev, ["yields_down"]); gu, nu = run(lev, ["yields_up"])
    strat["4 Borrowing with the direction of yields"] = nd + (-gu - (gu - nu))
    strat["   long indebted, all the time (information)"] = run(lev)[1]

    L = [f"## Four five-step strategies: S&P 500 members, 2012 to {s['idx'][-1].date()}", "",
         "### Profit test (return beyond the market, after costs)", "",
         "| Strategy | 2012-19 | t | 2020-26 | t | Whole period | t | Sharpe | 90% range | Worst fall | Verdict |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for name, net in strat.items():
        a, b, c = (stats(net, s["mkt"], p) for p in (P1, P2, FULL))
        sh, lo, hi, v = verdict(c["t"], years)
        res[name] = (c, v)
        L.append(f"| {name} | {a['alpha']*100:+.1f}% | {a['t']:.2f} | {b['alpha']*100:+.1f}% | {b['t']:.2f} | {c['alpha']*100:+.1f}% | {c['t']:.2f} | {sh:+.2f} | {lo:+.2f} to {hi:+.2f} | "
                 f"{c['dd']*100:.0f}% | {v if not name.startswith('   ') else ''} |")
    cov = lambda d: int(d.where(U).loc["2012":].notna().sum(axis=1).median())
    L += ["", f"Companies with data in a typical month: chain 1 {cov(c1)}, chain 2 {cov(c2)}, chain 3 {cov(c3)}, chain 4 {cov(lev)}.", "",
          "### Link tests (does the step in the business happen?)", "", "| Link | Correlation | t | Reading |", "|---|---|---|---|"]

    def link(name, a, b, lags, sub=None, expect=1):
        ic, _ = rowcorr(rk(a), rk(b))
        ic = ic.loc["2012":].dropna()
        if sub is not None:
            ic = ic[sub.reindex(ic.index).fillna(False)]
        t = nw_t(ic.to_numpy(), lags=lags) if len(ic) >= 30 else np.nan
        ok = "holds" if (np.sign(ic.mean()) == expect and abs(t) >= 2) else ("right sign, weak" if np.sign(ic.mean()) == expect else "does not hold")
        L.append(f"| {name} | {ic.mean():+.3f} | {t:.2f} | {ok} |")

    sw = s["switches"].reindex(mends, method="ffill")
    cost = F["intexp"] / pos(F["debt"])
    link("1: exposure -> rise in interest cost on debt over next 12 months", c1, (cost.shift(-12) - cost), 11)
    link("1: same, months when yields were rising", c1, (cost.shift(-12) - cost), 11, sub=sw["yields_up"] == 1)
    link("2: research capital/assets -> rise in gross profit/assets over next 36 months", rdc / pos(F["at"]), (F["gp"] / pos(F["at"])).shift(-36) - F["gp"] / pos(F["at"]), 35)
    link("3: share pay/market value -> buybacks/market value over next 12 months", sbc.where(sbc > 0) / pos(F["mcap"]), F["buyb"].shift(-12) / pos(F["mcap"]), 11)
    burden = F["intexp"] / pos(F["opi"])
    link("4: indebtedness -> change in interest burden, yields falling (expect lower)", lev, burden.shift(-12) - burden, 11, sub=sw["yields_down"] == 1, expect=-1)
    link("4: indebtedness -> change in interest burden, yields rising (expect higher)", lev, burden.shift(-12) - burden, 11, sub=sw["yields_up"] == 1, expect=1)
    text = "\n".join(L)
    open(os.path.join(HERE, "out", "chains.md"), "w").write(text + "\n")
    pd.DataFrame(strat).round(6).to_csv(os.path.join(HERE, "out", "chains_daily.csv.gz"))
    print(text)


if __name__ == "__main__":
    main()
