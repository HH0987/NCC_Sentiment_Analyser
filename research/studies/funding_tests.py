"""Pre-registered tests on fresh data, 2018 onward. Rules: research/prereg/PREREG02.md.

Runs on GitHub Actions (open internet):
    python research/studies/funding_tests.py --fetch --out research/out

L1  the liquid snap-back rule, frozen from the 2005-10 exploration, on unseen 2018+ data
F1  does funding stress (SOFR minus the bottom of the Fed's target range) switch the same trade on?
F2  quarter-end window (information only)
"""
import argparse
import csv
import datetime
import io
import os
import time

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
START, TEST_FROM = "2016-06-01", "2018-01-01"


def nw_t(x, lags=5):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 10:
        return np.nan
    d = x - x.mean()
    var = d @ d / n
    for l in range(1, min(lags, n - 1) + 1):
        var += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / np.sqrt(max(var, 1e-18) / n)


# ---------------------------------------------------------------- fetch
def _get_json(url):
    import requests
    for attempt in range(4):
        try:
            r = requests.get(url, timeout=30, headers={"Accept": "application/json"})
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001
            print(f"attempt {attempt + 1} failed for {url}: {e}")
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f"Could not fetch {url}")


def fetch_rates(out):
    """SOFR and the fed funds target range from the New York Fed (the primary publisher); VIX from Yahoo."""
    import yfinance as yf
    os.makedirs(out, exist_ok=True)
    end = datetime.date.today().isoformat()
    base = "https://markets.newyorkfed.org/api/rates"
    sofr = _get_json(f"{base}/secured/sofr/search.json?startDate=2018-04-02&endDate={end}")["refRates"]
    effr = _get_json(f"{base}/unsecured/effr/search.json?startDate=2016-01-01&endDate={end}")["refRates"]
    s = pd.DataFrame(sofr)
    e = pd.DataFrame(effr)
    print("SOFR fields:", list(s.columns), len(s), "| EFFR fields:", list(e.columns), len(e))
    s["date"] = pd.to_datetime(s["effectiveDate"])
    e["date"] = pd.to_datetime(e["effectiveDate"])
    df = pd.DataFrame({"SOFR": pd.to_numeric(s.set_index("date")["percentRate"], errors="coerce"),
                       "EFFR": pd.to_numeric(e.set_index("date")["percentRate"], errors="coerce"),
                       "TARGET_LOW": pd.to_numeric(e.set_index("date")["targetRateFrom"], errors="coerce"),
                       "TARGET_HIGH": pd.to_numeric(e.set_index("date")["targetRateTo"], errors="coerce")}).sort_index()
    v = yf.download("^VIX", start="2016-01-01", auto_adjust=False, progress=False)["Close"]
    v = v.iloc[:, 0] if isinstance(v, pd.DataFrame) else v
    v.index = pd.to_datetime(v.index).tz_localize(None)
    df = df.join(v.rename("VIXCLS"), how="outer").sort_index()
    if df["SOFR"].notna().sum() < 1500 or df["TARGET_LOW"].notna().sum() < 1500 or df["VIXCLS"].notna().sum() < 1500:
        raise SystemExit(f"Rates data incomplete: {df.notna().sum().to_dict()}")
    df[["SOFR", "EFFR", "TARGET_LOW", "TARGET_HIGH"]].dropna(how="all").to_csv(os.path.join(out, "nyfed_rates.csv"))
    return df


def fetch_prices(tickers):
    import yfinance as yf
    got = {}
    ysym = {t: t.replace(".", "-") for t in tickers}
    todo = list(tickers)
    for rnd in range(3):
        failed = []
        for i in range(0, len(todo), 60):
            chunk = todo[i:i + 60]
            try:
                d = yf.download([ysym[t] for t in chunk], start=START, auto_adjust=True, progress=False,
                                group_by="ticker", threads=True)
            except Exception as e:  # noqa: BLE001
                print("chunk failed:", e)
                failed += chunk
                time.sleep(20)
                continue
            for t in chunk:
                try:
                    x = d[ysym[t]][["Open", "High", "Low", "Close", "Volume"]].dropna(how="all")
                    if x["Close"].notna().sum() >= 60:
                        got[t] = x
                    else:
                        failed.append(t)
                except Exception:  # noqa: BLE001
                    failed.append(t)
            time.sleep(2)
        todo = failed
        if not todo:
            break
        time.sleep(30)
    print(f"prices: {len(got)} tickers downloaded, {len(todo)} unavailable")
    O = pd.DataFrame({t: x["Open"] for t, x in got.items()})
    C = pd.DataFrame({t: x["Close"] for t, x in got.items()})
    V = pd.DataFrame({t: x["Volume"] for t, x in got.items()})
    Hi = pd.DataFrame({t: x["High"] for t, x in got.items()})
    Lo = pd.DataFrame({t: x["Low"] for t, x in got.items()})
    for f in (O, C, V, Hi, Lo):
        f.index = pd.to_datetime(f.index).tz_localize(None)
    fetch_prices.high_low = (Hi, Lo)
    return O, C, V, sorted(todo)


# ---------------------------------------------------------------- analysis
def build(O, C, V):
    O = O.mask(O <= 0)
    C = C.mask(C <= 0)
    ret = C / C.shift(1) - 1
    adv = (C * V).rolling(60, min_periods=40).median().shift(1)
    hist = C.notna().cumsum().shift(1)
    uni = (C.shift(1) >= 2) & (adv >= 2e7) & (hist >= 250)
    r5 = (C / C.shift(5) - 1).where(uni)
    losers = r5.rank(axis=1, pct=True) <= 0.10
    mret = ret.where(uni).mean(axis=1)
    beta = (ret.rolling(120, min_periods=80).cov(mret)
            .div(mret.rolling(120, min_periods=80).var(), axis=0).shift(1).clip(0, 3))

    def trade(delay=0):
        raw = (C.shift(-(5 + delay)) / O.shift(-(1 + delay)) - 1).where(uni)
        mk = raw.mean(axis=1)
        plain = raw.sub(mk, axis=0).where(losers).mean(axis=1)
        matched = (raw - beta.mul(mk, axis=0)).where(losers).mean(axis=1)
        return plain, matched, mk
    return uni, losers, trade


def funding_flags(fred, index):
    if "TARGET_LOW" in fred:
        floor = fred["TARGET_LOW"].ffill(limit=5)
    else:
        floor = fred["IORB"].combine_first(fred["IOER"])
    spread = ((fred["SOFR"] - floor) * 100).dropna()               # basis points
    known = spread.shift(1)                                         # SOFR for day t-1 is published on day t
    q90 = known.rolling(250, min_periods=120).quantile(0.90).shift(1)
    flag = (known > q90).where(q90.notna())
    return (spread.reindex(index).ffill(limit=3), known.reindex(index).ffill(limit=3),
            flag.reindex(index).ffill(limit=3))


def cell(d, mask=None):
    x = d if mask is None else d[mask.reindex(d.index).fillna(False).astype(bool)]
    x = x.dropna()
    if len(x) < 10:
        return dict(n=len(x), mean=np.nan, t=np.nan, pos=np.nan, years="")
    yr = x.groupby(x.index.year).agg(["mean", "count"])
    return dict(n=len(x), mean=x.mean() * 1e4, t=nw_t(x.to_numpy()), pos=float((x > 0).mean()),
                years="  ".join(f"{y}:{r['mean'] * 1e4:+.0f}({int(r['count'])}d)" for y, r in yr.iterrows()),
                by_year={int(y): (r["mean"] * 1e4, int(r["count"])) for y, r in yr.iterrows()})


def analyse(O, C, V, fred, out, missing=(), log_path=None):
    uni, losers, trade = build(O, C, V)
    plain, matched, mk = trade(0)
    _, late, _ = trade(1)
    idx = C.index[C.index >= TEST_FROM]
    plain, matched, late, mk = (s.reindex(idx) for s in (plain, matched, late, mk))
    vix = fred["VIXCLS"].reindex(C.index).ffill(limit=3).reindex(idx)
    spread, known, fs = funding_flags(fred, C.index)
    spread, known, fs = spread.reindex(idx), known.reindex(idx), fs.reindex(idx)
    hi, lo = vix >= 25, vix < 25
    fs1, fs0 = fs == 1, fs == 0

    L1 = cell(matched, hi)
    L1p = cell(plain, hi)
    L1late = cell(late, hi)
    calm = cell(matched, lo)
    by = L1.get("by_year", {})
    big = [y for y, (m, c) in by.items() if c >= 20]
    ok_L1 = bool(L1["mean"] >= 40 and L1["t"] >= 2.0 and L1late["mean"] > 0
                 and len(big) >= 2 and np.mean([by[y][0] > 0 for y in big]) >= 0.6)

    F1a = cell(matched, lo & fs1)
    F1a0 = cell(matched, lo & fs0)
    ok_F1a = bool(F1a["mean"] >= 30 and F1a["t"] >= 2.0)
    F1b1, F1b0 = cell(matched, hi & fs1), cell(matched, hi & fs0)
    ok_F1b = bool(F1b1["n"] >= 20 and F1b1["mean"] - F1b0["mean"] >= 30)

    # F2 quarter-end window: last 3 and first 2 trading days of a quarter
    q = pd.Series(idx.quarter, index=idx)
    last3 = (q != q.shift(-1)) | (q != q.shift(-2)) | (q != q.shift(-3))
    first2 = (q != q.shift(1)) | (q != q.shift(2))
    qe = (last3 | first2)
    qe.iloc[:2] = False
    qe.iloc[-3:] = False
    F2 = cell(matched, qe)
    F2o = cell(matched, ~qe)

    u = uni.reindex(idx)
    lines = [
        f"# Fresh-data tests, {idx[0].date()} to {idx[-1].date()}",
        "",
        f"Run {datetime.datetime.utcnow().isoformat(timespec='seconds')} UTC. Rules fixed in PREREG02.md before this data was seen.",
        f"Universe: {int(u.sum(axis=1).median())} stocks/day (median). Tickers requested {C.shape[1] + len(missing)}, "
        f"unavailable {len(missing)} (mostly delisted or renamed: a survivorship hole).",
        f"Days: {len(idx)} total, VIX >= 25 on {int(hi.sum())}, funding-stress flag on {int(fs1.sum())} "
        f"(of {int(fs.notna().sum())} with a flag).",
        "Returns: bps per 5-day trade, hedged to each stock's market exposure, before costs (budget 15 bps).",
        "",
        "| Test | Days | Mean bps | t | Share of days > 0 | Verdict |",
        "|---|---|---|---|---|---|",
    ]

    def row(name, m, verdict=""):
        lines.append(f"| {name} | {m['n']} | {m['mean']:+.0f} | {m['t']:.2f} | {m['pos']:.0%} | {verdict} |"
                     if m["n"] >= 10 else f"| {name} | {m['n']} | n/a | n/a | n/a | {verdict or 'too few days'} |")
    row("L1 snap-back, VIX >= 25 (primary)", L1, "PASS" if ok_L1 else "FAIL")
    row("L1 with the simple hedge", L1p, "info")
    row("L1 entering one day late", L1late, "info")
    row("Same trade, VIX < 25", calm, "info")
    row("F1a funding stress on, VIX < 25", F1a, "PASS" if ok_F1a else "FAIL")
    row("    funding stress off, VIX < 25", F1a0, "info")
    row("F1b VIX >= 25 and funding stress on", F1b1, "PASS" if ok_F1b else "FAIL")
    row("    VIX >= 25 and funding stress off", F1b0, "info")
    row("F2 quarter-end window", F2, "info")
    row("    other days", F2o, "info")
    lines += ["", f"L1 by year (bps, days): {L1['years']}", f"F1a by year: {F1a['years']}",
              f"Funding-stress days by year: {dict(fs1.groupby(idx.year).sum().astype(int))}",
              f"VIX >= 25 days by year: {dict(hi.groupby(idx.year).sum().astype(int))}",
              "", "Pass marks. L1: mean >= 40, t >= 2.0, one-day-late > 0, positive in >= 60% of years with 20+ stressed days "
              "(at least two such years). F1a: mean >= 30, t >= 2.0. F1b: on-minus-off >= 30 with 20+ days on."]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "funding_results.md"), "w").write("\n".join(lines) + "\n")
    pd.DataFrame({"snapback_matched": matched, "snapback_plain": plain, "snapback_late": late, "market_hold": mk,
                  "vix": vix, "sofr_minus_floor_bps": spread, "funding_flag": fs, "quarter_end": qe.astype(int),
                  "universe": u.sum(axis=1)}).round(6).to_csv(os.path.join(out, "daily_series.csv"))
    if missing:
        open(os.path.join(out, "unavailable_tickers.txt"), "w").write("\n".join(missing) + "\n")
    if log_path:
        with open(log_path, "a", newline="") as f:
            w = csv.writer(f)
            now = datetime.datetime.utcnow().isoformat(timespec="seconds")
            for name, spec, m, ok in (("L1", "liquid losers decile, VIX>=25, beta-matched, hold5, 2018+", L1, ok_L1),
                                      ("F1a", "same trade, funding flag on, VIX<25", F1a, ok_F1a),
                                      ("F1b", "same trade, VIX>=25, funding on", F1b1, ok_F1b),
                                      ("F2", "same trade, quarter-end window", F2, "info")):
                w.writerow([now, "fresh2018", name, spec, m["n"], f"{m['mean']:.1f}", f"{m['t']:.2f}", ok])
    print("\n".join(lines))
    return dict(L1=ok_L1, F1a=ok_F1a, F1b=ok_F1b)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    a = ap.parse_args()
    if not a.fetch:
        raise SystemExit("Run with --fetch on a machine with open internet (GitHub Actions).")
    tickers = [t.strip() for t in open(os.path.join(HERE, "data", "spx_members_2017_on.txt")) if t.strip()]
    fred = fetch_rates(os.path.join(HERE, "data", "public_data"))
    O, C, V, missing = fetch_prices(tickers)
    if C.shape[1] < 300:
        raise SystemExit(f"Only {C.shape[1]} tickers downloaded; not running the test on a partial universe.")
    analyse(O, C, V, fred, a.out, missing, os.path.join(HERE, "reports", "attempts.csv"))
