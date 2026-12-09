"""The headline tests on companies outside the S&P 500. Rules: research/prereg/PREREG35.md.
    python research/studies/small_news.py          (run on GitHub Actions)
"""
import os
import sys
import time
from statistics import NormalDist

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
from battery import nw_t  # noqa: E402
import dislocation_news as dn  # noqa: E402
from dividend_flow import membership  # noqa: E402
from filing_scan import bh  # noqa: E402
from headline_types import RX, SIGNED  # noqa: E402

LO, HI = dn.LO, dn.HI
L = []


def save():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "small_news.md"), "w").write("\n".join(L) + "\n")


def news_tickers(min_n=50):
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    cnt = {}
    for sh in sorted(s.rfilename for s in HfApi().dataset_info(dn.MIRROR).siblings if s.rfilename.endswith(".parquet")):
        p = hf_hub_download(dn.MIRROR, sh, repo_type="dataset")
        for b in pq.ParquetFile(p).iter_batches(batch_size=500_000, columns=["Date", "Stock_symbol"]):
            ch = b.to_pandas()
            y = ch["Date"].astype(str).str[:4]
            tk = ch["Stock_symbol"].astype(str).str.upper()[(y >= "2010") & (y <= "2019")]
            for k, v in tk.value_counts().items():
                cnt[k] = cnt.get(k, 0) + int(v)
        os.remove(p)
    return sorted(k for k, v in cnt.items() if v >= min_n and k.replace(".", "").replace("-", "").isalnum() and len(k) <= 6)


def prices(tickers, start="2009-01-01", end="2020-02-01"):
    """Batches of 25 with short pauses. Only tickers refused for rate limiting are retried (after a pause); tickers Yahoo reports as
    delisted or without data are not retried. Stops fetching after 100 minutes so the run cannot be killed mid-way."""
    import yfinance as yf
    import yfinance.shared as ysh
    got = {"Open": [], "Close": [], "Volume": []}
    have, status = set(), {"rate limited": 0, "no data": 0}
    queue, t_begin = list(tickers), time.time()
    retry = []
    while (queue or retry) and time.time() - t_begin < 100 * 60:
        if not queue:
            time.sleep(90)
            queue, retry = retry, []
        batch, queue = queue[:25], queue[25:]
        y = [t.replace(".", "-") for t in batch]
        ren = dict(zip(y, batch))
        try:
            raw = yf.download(y, start=start, end=end, auto_adjust=True, progress=False, threads=True)
        except Exception:  # noqa: BLE001
            raw = None
        errs = dict(getattr(ysh, "_ERRORS", {}) or {})
        limited = [ren[t] for t, m in errs.items() if t in ren and ("rate" in str(m).lower() or "too many" in str(m).lower())]
        if raw is not None and not raw.empty:
            cl = raw["Close"].rename(columns=ren)
            ok = [c for c in cl.columns if cl[c].notna().sum() > 250 and c not in have]
            for k in got:
                got[k].append(raw[k].rename(columns=ren)[ok])
            have.update(ok)
        limited = [t for t in limited if t not in have]
        status["rate limited"] += len(limited)
        status["no data"] += len([t for t in batch if t not in have and t not in limited])
        retry += limited
        time.sleep(30 if limited else 2)
    prices.passes = [len(have), status, len(queue) + len(retry)]
    cat = lambda b: pd.concat(b, axis=1).loc[:, lambda x: ~x.columns.duplicated()]
    O, C, V = cat(got["Open"]), cat(got["Close"]), cat(got["Volume"])
    for x in (O, C, V):
        x.index = pd.to_datetime(x.index).tz_localize(None)
    return O.astype("float32"), C.astype("float64"), V.astype("float32")


def pick(df, e):
    """Values of df at the (date, ticker) pairs in e, by position."""
    r, c = df.index.get_indexer(e.date), df.columns.get_indexer(e.ticker)
    return df.to_numpy()[r, c]


def frame(flag, elig):
    a = (flag & elig).to_numpy()
    r, c = np.nonzero(a)
    return pd.DataFrame({"date": flag.index[r], "ticker": flag.columns[c]})


def by_day(e, col, lags):
    d = e.groupby("date")[col].mean()
    return d.mean() * 1e4, (nw_t(d.to_numpy(), lags=lags) if len(d) > 30 else np.nan), len(e)


def main(prices_fn=None, news_fn=None, tickers=None):
    import headline_test as ht
    t0 = time.time()
    tickers = tickers or news_tickers()
    O, C, V = (prices_fn or prices)(tickers)
    sp_list = set(open(os.path.join(HERE, "data", "spx_members_2010_on.txt")).read().split())
    L.extend([f"## Headline tests on companies outside the S&P 500, {LO[:4]}-{HI[:4]}", "",
              f"Tickers with at least 50 headlines: {len(tickers):,}; with Yahoo prices: {C.shape[1]:,} ({C.shape[1]/max(len(tickers),1)*100:.0f}%). "
              f"Download: found, refusals and no-data counts, tickers left unfetched: {getattr(prices, 'passes', [])}. Of these tickers, past or present S&P members found: "
              f"{len(set(C.columns) & sp_list)} of {len(set(tickers) & sp_list)} (a check on how much is missing for reasons other than delisting)."])
    save()
    member = membership(C.index, C.columns)
    dvol = (C * V).rolling(60, min_periods=40).median().shift(1)
    elig = ~member & (C.shift(1) >= 2) & (dvol >= 5e5)
    M, tone, counts, total = (news_fn or ht.read_news)(C.index, list(C.columns))
    anyn = pd.DataFrame(np.logical_or.reduce([m.to_numpy() for m in M.values()]) | tone.notna().to_numpy(), index=C.index, columns=C.columns)
    A = dn.analyse(O.astype("float64"), C, anyn, elig=elig)
    eli = elig.loc[LO:HI]
    L.extend([f"Eligible company-days a year: about {eli.sum().sum()/10:,.0f} (typical day: {int(eli.sum(axis=1).median())} companies; median dollar trading of those: ${float(dvol.where(elig).loc[LO:HI].stack().median())/1e6:.1f}m).",
              f"{total:,} headlines for these tickers. Share of eligible company-days with any headline: {anyn.where(elig).loc[LO:HI].stack().mean()*100:.0f}%.", ""])
    save()
    # A. presence
    e = frame(A["ev"], pd.DataFrame(True, index=C.index, columns=C.columns))
    for k in ("z", "fwd"):
        e[k] = pick(A[k], e)
    e["news"] = pick(anyn, e).astype(bool)
    e = e.dropna(subset=["fwd"])
    e = e[(e.date >= LO) & (e.date <= HI)]
    e["cont"] = np.sign(e.z) * e.fwd
    L.extend(["### A. News presence: sharp moves with and without news", "", f"{len(e):,} sharp moves; {e.news.mean()*100:.0f}% had news that day.", "",
              "| Group | Moves | Continuation over 5 days, bps | t |", "|---|---|---|---|"])
    for name, sub in (("With news", e[e.news]), ("Without news", e[~e.news])):
        m, t, n = dn.by_day_t(sub)
        L.append(f"| {name} | {n:,} | {m*1e4:+.0f} | {t:.2f} |")
    m, t, n = dn.diff_t(e)
    h1, h2 = dn.diff_t(e[e.date < "2015-01-01"]), dn.diff_t(e[e.date >= "2015-01-01"])
    okA = bool(m > 0 and t >= 2.0 and h1[0] > 0 and h2[0] > 0)
    rng = np.random.default_rng(0)
    sh = pd.DataFrame(np.column_stack([rng.permutation(anyn[c].to_numpy()) for c in anyn.columns]), index=anyn.index, columns=anyn.columns)
    ep = e.assign(news=pick(sh, e).astype(bool))
    mp, tp, _ = dn.diff_t(ep)
    L.extend([f"| With minus without | {n:,} days | {m*1e4:+.0f} | {t:.2f} |", "",
              f"2010-14: {h1[0]*1e4:+.0f} bps (t {h1[1]:.2f}); 2015-19: {h2[0]*1e4:+.0f} bps (t {h2[1]:.2f}). Placebo: {mp*1e4:+.0f} bps (t {tp:.2f}). Test A: {'PASS' if okA else 'FAIL'}.", ""])
    save()
    # B, C. types and treasury hypotheses
    abn, abn_oc = A["abn"], A["abn_oc"]
    f5 = abn_oc.shift(-1) + sum(abn.shift(-k) for k in range(2, 6))
    f20 = abn_oc.shift(-1) + sum(abn.shift(-k) for k in range(2, 21))

    def ev(flag):
        fresh = flag & ~(flag.shift(1).rolling(5, min_periods=1).max().fillna(0).astype(bool))
        x = frame(fresh, elig)
        x["a0"], x["f5"], x["f20"] = pick(abn, x), pick(f5, x), pick(f20, x)
        x = x.dropna(subset=["a0", "f5"])
        return x[(x.date >= LO) & (x.date <= HI)]

    L.extend(["### B. Under-reaction by type", "", "Share matched by each rule: " + ", ".join(f"{k} {v/max(total,1)*100:.1f}%" for k, v in counts.items()) + ".", "",
              "| Type | Events | News-day move, average size | Next 5 days | t | Next 20 days | t |", "|---|---|---|---|---|---|---|"])
    rowsA, E = [], {}
    for k in RX:
        x = ev(M[k])
        E[k] = x
        if len(x) < 100:
            L.append(f"| {k} | {len(x)} | too few | | | | |")
            continue
        x = x.assign(c5=np.sign(x.a0) * x.f5, c20=np.sign(x.a0) * x.f20)
        a, b = by_day(x, "c5", 4), by_day(x.dropna(subset=["c20"]), "c20", 19)
        rowsA.append((k, a[1]))
        L.append(f"| {k} | {len(x):,} | {x.a0.abs().mean()*1e4:.0f} | {a[0]:+.0f} | {a[1]:.2f} | {b[0]:+.0f} | {b[1]:.2f} |")
    keep = bh([2 * (1 - NormalDist().cdf(abs(t))) for _, t in rowsA]) if rowsA else []
    L.extend(["", "Surviving the luck check across types: " + (", ".join(k for (k, _), f in zip(rowsA, keep) if f) or "none") + ".", "",
              "### C. Treasury hypotheses (direction set by the content)", "", "Return in the predicted direction, bps.", "",
              "| Hypothesis | Predicted | Events | News day | Next 5 days | t | Next 20 days | t | 2010-14 / 2015-19 (20 days) |", "|---|---|---|---|---|---|---|---|---|"])
    save()
    rowsB = []
    for k, s in SIGNED.items():
        x = E[k]
        if len(x) < 60:
            L.append(f"| {k} | {'up' if s > 0 else 'down'} | {len(x)} | too few to test | | | | | |")
            continue
        x = x.assign(p5=s * x.f5, p20=s * x.f20, p0=s * x.a0)
        a, b = by_day(x, "p5", 4), by_day(x.dropna(subset=["p20"]), "p20", 19)
        h1, h2 = x[x.date < "2015-01-01"].p20.mean() * 1e4, x[x.date >= "2015-01-01"].p20.mean() * 1e4
        best = np.nanmax([a[1], b[1]])
        rowsB.append((k, best, bool(best >= 2.0 and h1 > 0 and h2 > 0)))
        L.append(f"| {k} | {'up' if s > 0 else 'down'} | {len(x):,} | {x.p0.mean()*1e4:+.0f} | {a[0]:+.0f} | {a[1]:.2f} | {b[0]:+.0f} | {b[1]:.2f} | {h1:+.0f} / {h2:+.0f} |")
    keepB = bh([1 - NormalDist().cdf(t) for _, t, _ in rowsB]) if rowsB else []
    passed = [k for (k, t, ok), f in zip(rowsB, keepB) if ok and f]
    L.extend(["", "Passing (t at or above 2.0, same sign in both halves, survives the luck check): " + (", ".join(passed) or "none") + ".", ""])
    # D. tone
    x = ev((tone.abs() >= 0.3).fillna(False))
    x["sg"] = np.sign(pick(tone, x))
    x["t5"], x["t0"] = x.sg * x.f5, x.sg * x.a0
    a = by_day(x, "t5", 4)
    okD = bool(a[0] > 0 and a[1] >= 2.0)
    L.extend(["### D. Tone (VADER)", "", f"{len(x):,} company-days with clearly positive or negative headlines. On the day: {x.t0.mean()*1e4:+.0f} bps in the direction of the tone. "
              f"Next five days: {a[0]:+.0f} bps (t {a[1]:.2f}). {'PASS' if okD else 'FAIL'}.", "",
              "### Portfolios (each position at most 20% of capital)", "", "| Portfolio | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |", "|---|---|---|---|---|---|---|"])
    save()
    books = [("Fade moves without news", e[~e.news], -1), ("Follow moves with news", e[e.news], +1), ("Follow tone", x.assign(z=x.sg), +1)]
    books += [(f"{k} ({'buy' if s > 0 else 'sell'})", E[k].assign(z=float(s)), +1) for k, s in SIGNED.items() if len(E[k]) >= 60]
    for name, sub, d in books:
        for cost in (0.0030, 0.0010):
            net, npos = dn.portfolio(A, sub, d, cost)
            L.append(f"| {name} | {cost*1e4:.0f} bps | {dn.verdict(net)} |")
    L.extend(["", f"Run time {(time.time()-t0)/60:.0f} minutes."])
    save()
    print("\n".join(L))


if __name__ == "__main__":
    try:
        main()
    finally:
        save()
