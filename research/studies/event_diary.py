"""PREREG38: a dated event diary, and how much of each strategy's daily P&L falls on diary days.
    python research/studies/event_diary.py
"""
import io
import os
import re
import sys
import zipfile

import numpy as np
import pandas as pd
import requests

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT = os.path.join(HERE, "out")
DATA = os.path.join(HERE, "data")
sys.path.insert(0, CODE)
FF = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
CONTACT = os.environ.get("SEC_CONTACT", "research contact")
UA = {"User-Agent": f"NCC_Sentiment_Analyser research ({CONTACT})"}
START, SPLIT = "2005-01-01", "2016-01-01"
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
log = []


def note(s):
    print(s)
    log.append(s)


def french_daily(fname):
    r = requests.get(FF + fname, headers={"User-Agent": "Mozilla/5.0"}, timeout=180)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    lines = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    rows, header = [], None
    for i, ln in enumerate(lines):
        c = [x.strip() for x in ln.split(",")]
        if c and len(c[0]) == 8 and c[0].isdigit():
            if header is None:
                header = [x.strip() for x in lines[i - 1].split(",")]
            rows.append(c)
        elif rows:
            break
    cols = header[1:] if len(header) == len(rows[0]) else [f"c{j}" for j in range(len(rows[0]) - 1)]
    df = pd.DataFrame([r[1:] for r in rows], columns=cols, index=pd.to_datetime([r[0] for r in rows], format="%Y%m%d"))
    return df.apply(pd.to_numeric, errors="coerce").mask(lambda d: d <= -99.99) / 100


def strategies():
    S = {}
    f3 = french_daily("F-F_Research_Data_Factors_daily_CSV.zip")
    S["Market (Mkt-RF)"], S["Size (SMB)"], S["Value (HML)"] = f3["Mkt-RF"], f3["SMB"], f3["HML"]
    f5 = french_daily("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip")
    S["Profitability (RMW)"], S["Investment (CMA)"] = f5["RMW"], f5["CMA"]
    S["Momentum"] = french_daily("F-F_Momentum_Factor_daily_CSV.zip").iloc[:, 0]
    S["Short-term reversal"] = french_daily("F-F_ST_Reversal_Factor_daily_CSV.zip").iloc[:, 0]
    S["Long-term reversal"] = french_daily("F-F_LT_Reversal_Factor_daily_CSV.zip").iloc[:, 0]
    tr = pd.concat([pd.read_csv(os.path.join(OUT, f), parse_dates=["Date"]).set_index("Date")["net"] for f in ("trend_screen.csv", "trend_confirm.csv")])
    S["Trend (ours, net)"] = tr[~tr.index.duplicated()].sort_index()
    return {k: v.dropna()[START:] for k, v in S.items()}


def fomc():
    sched, unsched = [], []
    get = lambda u: requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=60).text
    for y in range(2005, 2021):
        try:
            h = re.sub(r"<[^>]+>", " ", get(f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm"))
        except Exception as e:
            note(f"FOMC {y}: page failed ({e})")
            continue
        h = re.sub(r"\s+", " ", h)
        for m in re.finditer(rf"({MONTHS})(?:/({MONTHS}))?\s+(\d{{1,2}})(?:\s*-\s*(\d{{1,2}}))?\s*(\(unscheduled\))?\s*(?:FOMC\s+)?(Meeting|Conference Call)", h):
            mon = m.group(2) or m.group(1)
            day = int(m.group(4) or m.group(3))
            try:
                d = pd.Timestamp(f"{mon} {day} {y}")
            except Exception:
                continue
            (unsched if (m.group(5) or m.group(6) == "Conference Call") else sched).append(d)
    try:
        h = get("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm")
        parts = re.split(r"(\d{4}) FOMC Meetings", h)
        for i in range(1, len(parts) - 1, 2):
            y, seg = int(parts[i]), parts[i + 1]
            ms = re.findall(r"fomc-meeting__month[^>]*>\s*(?:<strong>)?\s*([A-Za-z/]+)", seg)
            ds = re.findall(r"fomc-meeting__date[^>]*>\s*([^<]+)", seg)
            for mon, ds_ in zip(ms, ds):
                mon = mon.split("/")[-1]
                nums = re.findall(r"\d{1,2}", ds_)
                if not nums:
                    continue
                try:
                    d = pd.Timestamp(f"{mon} {nums[-1]} {y}")
                except Exception:
                    continue
                (unsched if "unscheduled" in ds_.lower() else sched).append(d)
    except Exception as e:
        note(f"FOMC current calendar failed ({e})")
    sched = sorted(set(d for d in sched if d <= pd.Timestamp.today()))
    cnt = pd.Series(1, index=pd.DatetimeIndex(sched)).groupby(lambda d: d.year).sum()
    note("FOMC scheduled decisions per year: " + ", ".join(f"{k}:{v}" for k, v in cnt.items()))
    return pd.DatetimeIndex(sched), pd.DatetimeIndex(sorted(set(unsched)))


def bls(series):
    try:
        r = requests.get(f"https://www.bls.gov/bls/news-release/{series}.htm", headers=UA, timeout=60)
        r.raise_for_status()
        ds = pd.to_datetime(re.findall(rf"{series}_(\d{{8}})\.(?:htm|pdf)", r.text), format="%m%d%Y", errors="coerce")
        ds = pd.DatetimeIndex(sorted(set(ds.dropna())))
        note(f"BLS {series}: {len(ds)} release dates, {ds.min().date() if len(ds) else '-'} to {ds.max().date() if len(ds) else '-'}")
        return ds if len(ds) > 50 else None
    except Exception as e:
        note(f"BLS {series} unreachable ({e})")
        return None


def diary(days):
    D = pd.DataFrame(index=days)
    ym = days.to_period("M")
    s = pd.Series(np.arange(len(days)), index=days)
    pos, size = s.groupby(ym).cumcount(), s.groupby(ym).transform("size")
    D["Month end"] = ((pos >= size - 2) | (pos == 0)).values
    qm = np.isin(days.month, [3, 6, 9, 12]) & (pos >= size - 2).values | np.isin(days.month, [1, 4, 7, 10]) & (pos == 0).values
    D["Quarter end"] = qm
    third_fri = (days.dayofweek == 4) & (days.day >= 15) & (days.day <= 21)
    D["Option expiry"] = third_fri
    rus = (days.month == 6) & (days.dayofweek == 4) & (days.day >= 24)
    D["Index rebalance"] = third_fri & np.isin(days.month, [3, 6, 9, 12]) | rus
    nxt = np.r_[days[1:], days[-1:] + pd.Timedelta(days=1)]
    gap = np.array([np.busday_count(a.date(), b.date()) for a, b in zip(days, pd.DatetimeIndex(nxt))])
    D["Pre-holiday"] = gap > 1

    def on_or_next(dates):
        k = days.searchsorted(dates)
        k = k[k < len(days)]
        return np.isin(np.arange(len(days)), k)
    fs, fu = fomc()
    D["FOMC"] = on_or_next(fs)
    cpi = bls("cpi")
    if cpi is not None:
        D["CPI"] = on_or_next(cpi)
    emp = bls("empsit")
    if emp is None:
        note("Payrolls: using first Friday of each month (flagged rule)")
        emp = days[(days.dayofweek == 4) & (days.day <= 7)]
    D["Payrolls"] = on_or_next(emp)
    try:
        from auction_flow import auctions
        a = auctions()
        D["Bond auction (10y, 30y)"] = on_or_next(pd.DatetimeIndex(a["date"].unique()))
    except Exception as e:
        note(f"Auctions failed ({e})")
    e = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["filed", "items"], dtype=str)
    e = e[e["items"].fillna("").str.contains(r"\b2\.02\b")]
    c = pd.to_datetime(e["filed"], errors="coerce").value_counts().reindex(days, fill_value=0)
    rk = c.groupby(c.index.year).rank(pct=True)
    D["Peak earnings"] = (rk > 0.8).values & (c > 0).values
    sched_cols = list(D.columns)
    import yfinance as yf
    vix = yf.download("^VIX", start="2004-12-01", progress=False, auto_adjust=False)["Close"].squeeze().reindex(days).ffill()
    D["Shock: VIX +20%"] = (vix.pct_change() > 0.20).values
    D["Shock: unscheduled FOMC"] = on_or_next(fu)
    return D, sched_cols


def measure(r, tag):
    r = r.dropna()
    tag = tag.reindex(r.index).fillna(False).astype(bool)
    sq = r ** 2
    worst = r <= r.quantile(0.05)
    on, off = r[tag], r[~tag]
    se = np.sqrt(on.var() / max(len(on), 1) + off.var() / max(len(off), 1))
    return dict(day_share=tag.mean(), var_share=sq[tag].sum() / sq.sum(), conc=(sq[tag].sum() / sq.sum()) / max(tag.mean(), 1e-9),
                worst_share=tag[worst].mean(), pnl_share=(on.sum() / r.sum() if r.sum() != 0 else np.nan),
                mean_on=on.mean(), mean_off=off.mean(), t_gap=(on.mean() - off.mean()) / se if se > 0 else np.nan,
                var_ratio=(sq[tag].mean() / sq[~tag].mean()) if len(off) else np.nan, n_on=len(on),
                t_on=on.mean() / (on.std() / np.sqrt(len(on))) if len(on) > 2 else np.nan)


def grade(m):
    k = (m["var_share"] >= 0.5) + (m["conc"] >= 1.25) + (m["worst_share"] >= 0.5)
    return "LARGELY" if k == 3 else ("PARTLY" if k == 2 else "NO")


def main(S=None):
    S = S or strategies()
    days = pd.DatetimeIndex(sorted(set().union(*[set(v.index) for v in S.values()])))
    D, sched = diary(days)
    D.astype(int).to_csv(os.path.join(DATA, "event_diary.csv.gz"), index_label="date")
    shock = [c for c in D.columns if c not in sched]
    any_s, any_all = D[sched].any(axis=1), D.any(axis=1)
    halves = {"2005-15": (START, "2015-12-31"), "2016-": (SPLIT, "2100-01-01")}
    L = ["# PREREG38 — Event diary and strategy P&L", "", *[f"- {x}" for x in log], "",
         f"Tags in the scheduled layer: {', '.join(sched)}. Shock layer: {', '.join(shock)}.", "",
         "## Union of the scheduled diary", "",
         "| Strategy | Half | Days tagged | Variance share | Concentration | Worst 5% days tagged | P&L share | Mean on / off (bps) | t of gap | Verdict | With shocks |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    per_tag, rows = [], []
    for name, r in S.items():
        for h, (a, b) in halves.items():
            rr = r[a:b]
            m = measure(rr, any_s)
            m2 = measure(rr, any_all)
            v, v2 = grade(m), grade(m2)
            rows.append(dict(strategy=name, half=h, verdict=v, verdict_shocks=v2, **m))
            L.append(f"| {name} | {h} | {m['day_share']:.0%} | {m['var_share']:.0%} | {m['conc']:.2f} | {m['worst_share']:.0%} | {m['pnl_share']:.0%} | {m['mean_on']*1e4:.1f} / {m['mean_off']*1e4:.1f} | {m['t_gap']:.1f} | {v} | {v2} ({m2['var_share']:.0%} var) |")
            for tg in D.columns:
                per_tag.append(dict(strategy=name, half=h, tag=tg, **measure(rr, D[tg])))
    R, T = pd.DataFrame(rows), pd.DataFrame(per_tag)
    R.to_csv(os.path.join(OUT, "event_diary_union.csv"), index=False)
    T.to_csv(os.path.join(OUT, "event_diary_tags.csv"), index=False)
    L += ["", "P&L share can exceed 100% or be negative when the strategy's total P&L is small or negative.", "",
          "## Drivers (variance ratio ≥ 1.5 in both halves, or same-sign mean with t ≥ 2 in both)", "",
          "| Strategy | Tag | Days | Variance ratio (05-15 / 16-) | Mean bps (05-15 / 16-) | t (05-15 / 16-) | Driver |", "|---|---|---|---|---|---|---|"]
    for (name, tg), g in T.groupby(["strategy", "tag"], sort=False):
        if len(g) < 2:
            continue
        a, b = g.iloc[0], g.iloc[1]
        vol = a.var_ratio >= 1.5 and b.var_ratio >= 1.5
        sig = np.sign(a.mean_on) == np.sign(b.mean_on) and abs(a.t_on) >= 2 and abs(b.t_on) >= 2
        drv = "volatility" if vol else ""
        drv += (" + " if drv and sig else "") + ("direction" if sig else "")
        if drv:
            L.append(f"| {name} | {tg} | {b.day_share:.0%} | {a.var_ratio:.2f} / {b.var_ratio:.2f} | {a.mean_on*1e4:.1f} / {b.mean_on*1e4:.1f} | {a.t_on:.1f} / {b.t_on:.1f} | {drv} |")
    L += ["", "Full per-tag table: research/out/event_diary_tags.csv. The diary itself: research/data/event_diary.csv.gz.", "",
          "## Verdicts on 2016- (scheduled layer)", ""]
    for _, x in R[R.half == "2016-"].iterrows():
        L.append(f"- {x.strategy}: {x.verdict} (with shocks: {x.verdict_shocks})")
    open(os.path.join(OUT, "event_diary.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
