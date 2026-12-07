"""Treasury auction cycle. Rules: research/PREREG20.md.
    python research/auction_flow.py screen | confirm          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SPLIT, COST, BORROW = "2017-12-31", 0.0008, 0.005 / 252 * 4
API = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"


def auctions():
    import requests
    rows, page = [], 1
    while True:
        r = requests.get(API, params={"filter": "auction_date:gte:2002-06-01", "page[size]": 5000, "page[number]": page, "sort": "auction_date",
                                      "fields": "auction_date,security_type,security_term,original_security_term,inflation_index_security,floating_rate,reopening"}, timeout=60)
        r.raise_for_status()
        j = r.json()
        rows += j["data"]
        if page >= int(j["meta"].get("total-pages", 1)):
            break
        page += 1
    a = pd.DataFrame(rows)
    a["term"] = a["original_security_term"].where(~a["original_security_term"].isin(["null", "", None]), a["security_term"])
    a = a[a.security_type.isin(["Note", "Bond"]) & (a.inflation_index_security != "Yes") & (a.floating_rate != "Yes") & a.term.isin(["10-Year", "30-Year"])]
    a["date"] = pd.to_datetime(a.auction_date)
    return a[["date", "term", "reopening"]].drop_duplicates(["date", "term"]).sort_values("date").reset_index(drop=True)


def legs(px, dates, shift=0):
    idx, out = px.index, []
    for d in dates:
        k = idx.searchsorted(d)
        if k >= len(idx) or idx[k] != d:
            out.append((np.nan, np.nan))
            continue
        k += shift
        if k - 5 < 0 or k + 5 >= len(idx):
            out.append((np.nan, np.nan))
            continue
        before = -(px.iat[k - 1] / px.iat[k - 5] - 1)          # short D-5 close to D-1 close
        after = px.iat[k + 5] / px.iat[k] - 1                   # long D close to D+5 close
        out.append((before, after))
    return pd.DataFrame(out, columns=["before", "after"], index=pd.to_datetime(list(dates)))


def tstat(x):
    x = pd.Series(x).dropna()
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 3 and x.std() > 0 else np.nan


def weekly(x):
    return x.dropna().groupby(x.dropna().index.to_period("W")).mean()


def row(name, x, verdict=""):
    x = pd.Series(x).dropna()
    yr = x.groupby(x.index.year).mean()
    return f"| {name} | {len(x)} | {x.mean()*1e4:+.1f} | {tstat(x):.2f} | {(x>0).mean()*100:.0f}% | {int((yr>0).sum())}/{len(yr)} | {verdict} |"


def main(stage):
    import yfinance as yf
    a = auctions()
    raw = yf.download(["IEF", "TLT"], start="2002-07-01", auto_adjust=True, progress=False)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    if stage == "screen":
        raw = raw.loc[:SPLIT]
    lo, hi = ("2003-01-01", "2017-12-15") if stage == "screen" else ("2018-01-01", str(raw.index[-6].date()))
    a = a[(a.date >= lo) & (a.date <= hi)]
    R, P = {}, {}
    for term, etf in (("10-Year", "IEF"), ("30-Year", "TLT")):
        d = a.loc[a.term == term, "date"]
        R[term], P[term] = legs(raw[etf].dropna(), d), legs(raw[etf].dropna(), d, shift=-10)
    allr, allp = pd.concat(R.values()), pd.concat(P.values())
    tot = weekly(allr.before + allr.after)
    net = tot - COST - BORROW
    pl = weekly(allp.before + allp.after)
    yr = net.groupby(net.index.year).mean()
    if stage == "screen":
        ok = bool(net.mean() > 0 and tstat(net) >= 2.0 and (yr > 0).mean() >= 0.6 and tstat(pl) < 1.0)
    else:
        ok = bool(net.mean() > 0 and tstat(net) >= 1.5)
    for s in (tot, net, pl):
        s.index = s.index.to_timestamp()
    L = [f"## Treasury auction cycle, {stage}: {lo} to {hi}", "", f"Auctions: {int((a.term=='10-Year').sum())} ten-year, {int((a.term=='30-Year').sum())} thirty-year; {len(tot)} auction weeks.", "",
         "| Test | Events | Mean bps | t | Won | Years positive | Verdict |", "|---|---|---|---|---|---|---|",
         row("Short before, long after, after costs (primary)", net, "PASS" if ok else "FAIL"), row("Same, before costs", tot),
         row("Placebo: ten days earlier, before costs", pl, "should be ~0"),
         row("Before-leg alone (short D-5 to D-1)", allr.before, "info"), row("After-leg alone (long D to D+5)", allr.after, "info"),
         row("10-year auctions, IEF, both legs", R["10-Year"].sum(axis=1, skipna=False), "info"), row("30-year auctions, TLT, both legs", R["30-Year"].sum(axis=1, skipna=False), "info"),
         "", "Primary by year (bps per auction week): " + "  ".join(f"{y}:{v*1e4:+.0f}" for y, v in net.groupby(net.index.year).mean().items()), "", f"{stage} verdict: {'PASS' if ok else 'FAIL'}"]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"auction_flow_{stage}.md"), "w").write(text + "\n")
    a.to_csv(os.path.join(OUT, f"auction_dates_{stage}.csv"), index=False)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
