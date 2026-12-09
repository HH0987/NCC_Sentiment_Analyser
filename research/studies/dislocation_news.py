"""Sharp moves with and without news. Rules: research/prereg/PREREG33.md.
    python research/studies/dislocation_news.py          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
from battery import nw_t  # noqa: E402
from dividend_flow import membership  # noqa: E402

MIRROR = "sabareesh88/FNSPID_external"
LO, HI = "2010-01-01", "2019-12-31"


def prices():
    import yfinance as yf
    tick = open(os.path.join(HERE, "data", "spx_members_2010_on.txt")).read().split()
    O, C = [], []
    for i in range(0, len(tick), 100):
        ch = tick[i:i + 100]
        y = [t.replace(".", "-") for t in ch]
        raw = yf.download(y, start="2008-10-01", end="2020-02-01", auto_adjust=True, progress=False, threads=True)
        ren = dict(zip(y, ch))
        O.append(raw["Open"].rename(columns=ren)); C.append(raw["Close"].rename(columns=ren))
    cat = lambda b: pd.concat(b, axis=1).loc[:, lambda x: ~x.columns.duplicated()]
    O, C = cat(O), cat(C)
    O.index = C.index = pd.to_datetime(C.index).tz_localize(None)
    keep = C.columns[C.notna().sum() > 250]
    return O[keep], C[keep]


def news_matrix(idx, cols):
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    pos_of = {t: j for j, t in enumerate(cols)}
    N = np.zeros((len(idx), len(cols)), dtype=bool)        # any item
    T = np.zeros((len(idx), len(cols)), dtype=bool)        # any timed item
    for sh in sorted(s.rfilename for s in HfApi().dataset_info(MIRROR).siblings if s.rfilename.endswith(".parquet")):
        p = hf_hub_download(MIRROR, sh, repo_type="dataset")
        for b in pq.ParquetFile(p).iter_batches(batch_size=500_000, columns=["Date", "Stock_symbol"]):
            ch = b.to_pandas()
            tk = ch["Stock_symbol"].astype(str).str.upper()
            ch = ch[tk.isin(pos_of)]
            if ch.empty:
                continue
            ts = pd.to_datetime(ch["Date"], errors="coerce", utc=True)
            ok = ts.notna() & (ts.dt.year >= 2008) & (ts.dt.year <= 2020)
            ts, tk = ts[ok], tk[ch.index][ok]
            timed = (ts.dt.hour != 0) | (ts.dt.minute != 0) | (ts.dt.second != 0)
            et = ts.dt.tz_convert("America/New_York")
            eff = et.dt.tz_localize(None).dt.normalize()
            eff = eff.where(~(timed & (et.dt.hour >= 16)), eff + pd.Timedelta(days=1))
            eff = eff.where(timed, ts.dt.tz_localize(None).dt.normalize())
            r = idx.searchsorted(eff.to_numpy())
            c = tk.map(pos_of).to_numpy()
            m = r < len(idx)
            N[r[m], c[m]] = True
            tm = m & timed.to_numpy()
            T[r[tm], c[tm]] = True
        os.remove(p)
    return pd.DataFrame(N, index=idx, columns=cols), pd.DataFrame(T, index=idx, columns=cols)


def analyse(O, C, N, thr=2.5, hold=5, elig=None):
    ret = C.pct_change()
    ret = ret.where(ret.abs() < 0.6)
    if elig is None:
        elig = membership(C.index, C.columns) & (C.shift(1) >= 5)
    mkt = ret.where(elig).mean(axis=1)
    abn = ret.sub(mkt, axis=0)
    oc = (C / O - 1).where(lambda d: d.abs() < 0.6)
    abn_oc = oc.sub(oc.where(elig).mean(axis=1), axis=0)
    sd = abn.rolling(60, min_periods=40).std().shift(1)
    z = abn / sd
    covered = N.rolling(250, min_periods=120).sum().shift(1) >= 20
    ev = (z.abs() >= thr) & elig & covered & sd.notna()
    fwd = abn_oc.shift(-1) + sum(abn.shift(-k) for k in range(2, hold + 1))      # open of D+1 to close of D+hold
    fwd1 = abn_oc.shift(-1)
    return dict(ret=ret, abn=abn, abn_oc=abn_oc, z=z, ev=ev, fwd=fwd, fwd1=fwd1, elig=elig)


def events(A, N, T):
    e = A["ev"].stack()
    e = e[e].index.to_frame(index=False)
    e.columns = ["date", "ticker"]
    look = lambda df: df.stack().reindex(pd.MultiIndex.from_frame(e)).to_numpy()
    e["z"], e["fwd"], e["fwd1"], e["news"], e["timed"] = look(A["z"]), look(A["fwd"]), look(A["fwd1"]), look(N).astype(bool), look(T).astype(bool)
    e = e.dropna(subset=["fwd"])
    e["cont"], e["cont1"] = np.sign(e.z) * e.fwd, np.sign(e.z) * e.fwd1
    return e[(e.date >= LO) & (e.date <= HI)]


def by_day_t(e, col="cont", lags=4):
    d = e.groupby("date")[col].mean()
    return d.mean(), nw_t(d.to_numpy(), lags=lags), len(e)


def diff_t(e, col="cont", lags=4):
    a = e[e.news].groupby("date")[col].mean()
    b = e[~e.news].groupby("date")[col].mean()
    d = (a - b).dropna()
    return d.mean(), nw_t(d.to_numpy(), lags=lags), len(d)


def portfolio(A, e, direction, cost):
    """Day-by-day book: each position at most 20% of capital, held from the open after the event for five days."""
    idx, cols = A["abn"].index, A["abn"].columns
    pos = np.zeros((len(idx), len(cols)))
    r, c = idx.get_indexer(e.date), cols.get_indexer(e.ticker)
    s = direction * np.sign(e.z.to_numpy())
    for k in range(1, 6):
        ok = r + k < len(idx)
        pos[r[ok] + k, c[ok]] += s[ok]
    pos = np.clip(pos, -1, 1)
    n = np.abs(pos).sum(axis=1)
    w = pos * np.minimum(1 / np.maximum(n, 1), 0.2)[:, None]
    first = np.zeros_like(pos, dtype=bool)
    ok = r + 1 < len(idx)
    first[r[ok] + 1, c[ok]] = True
    day = np.where(first, A["abn_oc"].fillna(0).to_numpy(), A["abn"].fillna(0).to_numpy())
    gross = (w * day).sum(axis=1)
    wdf = pd.DataFrame(w, index=idx)
    turn = (wdf - wdf.shift(1).fillna(0)).abs().sum(axis=1).to_numpy()
    net = pd.Series(gross - turn * cost - np.abs(w).sum(axis=1) * 0.005 / 252 / 2, index=idx).loc[LO:HI]
    return net, pd.Series(n, index=idx).loc[LO:HI]


def verdict(x):
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    t = nw_t(x.to_numpy(), lags=5)
    s, lo, hi = t / np.sqrt(yrs), (t - 1.645) / np.sqrt(yrs), (t + 1.645) / np.sqrt(yrs)
    v = "REJECT" if hi < 0.5 else ("CONTINUE" if (s >= 0.5 and lo > 0) else "UNDETERMINED")
    cum = (1 + x).cumprod()
    return f"{x.mean()*252*100:+.1f}% | {t:.2f} | {s:+.2f} ({lo:+.2f} to {hi:+.2f}) | {(cum/cum.cummax()-1).min()*100:.0f}% | {v}"


def main():
    O, C = prices()
    N, T = news_matrix(C.index, list(C.columns))
    A = analyse(O, C, N)
    e = events(A, N, T)
    days = e.date.nunique()
    L = [f"## Sharp moves with and without news: {len(C.columns)} companies with prices, {LO[:4]}-{HI[:4]}", "",
         f"{len(e):,} sharp moves ({len(e)/ (pd.Timestamp(HI)-pd.Timestamp(LO)).days*365.25/252:.1f} a trading day); {e.news.mean()*100:.0f}% had news that day. "
         f"Share of all covered company-days with news: {N.where(A['elig']).loc[LO:HI].stack().mean()*100:.0f}%.", "",
         "### A. Does the text add information?", "", "Continuation = the next five days' return beyond the market, in the direction of the move (positive = it kept going, negative = it reversed).", "",
         "| Group | Moves | Continuation bps | t |", "|---|---|---|---|"]
    for name, sub in (("With news", e[e.news]), ("Without news", e[~e.news])):
        m, t, n = by_day_t(sub)
        L.append(f"| {name} | {n:,} | {m*1e4:+.0f} | {t:.2f} |")
    m, t, n = diff_t(e)
    h1, h2 = diff_t(e[e.date < "2015-01-01"]), diff_t(e[e.date >= "2015-01-01"])
    okA = bool(m > 0 and t >= 2.0 and h1[0] > 0 and h2[0] > 0)
    L += [f"| With minus without | {n:,} days | {m*1e4:+.0f} | {t:.2f} |", "",
          f"2010-14: {h1[0]*1e4:+.0f} bps (t {h1[1]:.2f}); 2015-19: {h2[0]*1e4:+.0f} bps (t {h2[1]:.2f}). Test A: {'PASS' if okA else 'FAIL'}.", ""]
    # placebo
    rng = np.random.default_rng(0)
    Ns = pd.DataFrame(np.column_stack([rng.permutation(N[c].to_numpy()) for c in N.columns]), index=N.index, columns=N.columns)
    ep = e.copy()
    ep["news"] = Ns.stack().reindex(pd.MultiIndex.from_frame(ep[["date", "ticker"]])).to_numpy().astype(bool)
    mp, tp, _ = diff_t(ep)
    L += [f"### C. Placebo (news flags shuffled in time): difference {mp*1e4:+.0f} bps, t {tp:.2f}.", "",
          "### B. Is it profitable?", "", "| Portfolio | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |", "|---|---|---|---|---|---|---|"]
    for name, sub, d in (("Fade moves without news", e[~e.news], -1), ("Follow moves with news", e[e.news], +1)):
        for cost in (0.0010, 0.0003):
            net, npos = portfolio(A, sub, d, cost)
            L.append(f"| {name} | {cost*1e4:.0f} bps | {verdict(net)} |")
        L.append(f"| (positions held on a typical day: {npos.median():.0f}) | | | | | | |")
    L += ["", "### Information", "", "| Split | With news: bps (t) | Without news: bps (t) | Difference (t) |", "|---|---|---|---|"]

    def line(name, sub, col="cont"):
        a, b, d = by_day_t(sub[sub.news], col), by_day_t(sub[~sub.news], col), diff_t(sub, col)
        L.append(f"| {name} | {a[0]*1e4:+.0f} ({a[1]:.2f}) | {b[0]*1e4:+.0f} ({b[1]:.2f}) | {d[0]*1e4:+.0f} ({d[1]:.2f}) |")
    line("Sharp rises", e[e.z > 0]); line("Sharp falls", e[e.z < 0]); line("One day only", e, "cont1")
    et = e[e.timed | ~e.news]
    line("News counted only if it has a time of day", et)
    for thr in (2.0, 3.0):
        line(f"Threshold {thr}", events(analyse(O, C, N, thr), N, T))
    L += ["", "Moves by year: " + "  ".join(f"{y}:{n}" for y, n in e.groupby(e.date.dt.year).size().items())]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "dislocation_news.md"), "w").write(text + "\n")
    e.drop(columns=["timed"]).round(5).to_csv(os.path.join(OUT, "dislocation_events.csv.gz"), index=False)
    print(text)


if __name__ == "__main__":
    main()
