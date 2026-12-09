"""What the headlines say. Rules: research/prereg/PREREG34.md, research/headline_types.py.
    python research/studies/headline_test.py          (run on GitHub Actions)
"""
import os
import sys
from statistics import NormalDist

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
from battery import nw_t  # noqa: E402
import dislocation_news as dn  # noqa: E402
from filing_scan import bh  # noqa: E402
from headline_types import RX, SIGNED  # noqa: E402

LO, HI = dn.LO, dn.HI


def read_news(idx, cols):
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    va = SentimentIntensityAnalyzer()
    pos_of = {t: j for j, t in enumerate(cols)}
    M = {k: np.zeros((len(idx), len(cols)), dtype=bool) for k in RX}
    ts_sum, ts_n = np.zeros((len(idx), len(cols)), dtype="float32"), np.zeros((len(idx), len(cols)), dtype="float32")
    counts, total = {k: 0 for k in RX}, 0
    for sh in sorted(s.rfilename for s in HfApi().dataset_info(dn.MIRROR).siblings if s.rfilename.endswith(".parquet")):
        p = hf_hub_download(dn.MIRROR, sh, repo_type="dataset")
        for b in pq.ParquetFile(p).iter_batches(batch_size=400_000, columns=["Date", "Stock_symbol", "Article_title"]):
            ch = b.to_pandas()
            tk = ch["Stock_symbol"].astype(str).str.upper()
            ch = ch[tk.isin(pos_of)]
            if ch.empty:
                continue
            ts = pd.to_datetime(ch["Date"], errors="coerce", utc=True)
            ok = ts.notna() & (ts.dt.year >= 2009) & (ts.dt.year <= 2019)
            ch, ts = ch[ok], ts[ok]
            tk = ch["Stock_symbol"].astype(str).str.upper()
            timed = (ts.dt.hour != 0) | (ts.dt.minute != 0) | (ts.dt.second != 0)
            et = ts.dt.tz_convert("America/New_York")
            eff = et.dt.tz_localize(None).dt.normalize()
            eff = eff.where(~(timed & (et.dt.hour >= 16)), eff + pd.Timedelta(days=1))
            eff = eff.where(timed, ts.dt.tz_localize(None).dt.normalize())
            r, c = idx.searchsorted(eff.to_numpy()), tk.map(pos_of).to_numpy()
            m = r < len(idx)
            title = ch["Article_title"].astype(str)
            total += int(m.sum())
            for k, rx in RX.items():
                hit = title.str.contains(rx).to_numpy() & m
                M[k][r[hit], c[hit]] = True
                counts[k] += int(hit.sum())
            tone = np.fromiter((va.polarity_scores(t)["compound"] for t in title), dtype="float32", count=len(title))
            np.add.at(ts_sum, (r[m], c[m]), tone[m])
            np.add.at(ts_n, (r[m], c[m]), 1.0)
        os.remove(p)
    with np.errstate(invalid="ignore", divide="ignore"):
        tone = np.where(ts_n > 0, ts_sum / ts_n, np.nan)
    return {k: pd.DataFrame(v, index=idx, columns=cols) for k, v in M.items()}, pd.DataFrame(tone, index=idx, columns=cols), counts, total


def by_day(e, col, lags):
    d = e.groupby("date")[col].mean()
    return d.mean() * 1e4, (nw_t(d.to_numpy(), lags=lags) if len(d) > 30 else np.nan), len(e)


def main():
    O, C = dn.prices()
    M, tone, counts, total = read_news(C.index, list(C.columns))
    anyn = pd.DataFrame(np.logical_or.reduce([m.to_numpy() for m in M.values()]) | tone.notna().to_numpy(), index=C.index, columns=C.columns)
    A = dn.analyse(O, C, anyn)
    abn, abn_oc, elig = A["abn"], A["abn_oc"], A["elig"]
    f5 = abn_oc.shift(-1) + sum(abn.shift(-k) for k in range(2, 6))
    f20 = abn_oc.shift(-1) + sum(abn.shift(-k) for k in range(2, 21))

    def ev(flag):
        fresh = flag & ~(flag.shift(1).rolling(5, min_periods=1).max().fillna(0).astype(bool)) & elig
        e = fresh.stack()
        e = e[e].index.to_frame(index=False)
        e.columns = ["date", "ticker"]
        ix = pd.MultiIndex.from_frame(e)
        for name, df in (("a0", abn), ("f5", f5), ("f20", f20)):
            e[name] = df.stack(future_stack=True).reindex(ix).to_numpy()
        e = e.dropna(subset=["a0", "f5"])
        return e[(e.date >= LO) & (e.date <= HI)]

    L = [f"## What the headlines say: {len(C.columns)} companies, {LO[:4]}-{HI[:4]}", "", f"{total:,} headlines for these companies. Share matched by each rule: " +
         ", ".join(f"{k} {v/total*100:.1f}%" for k, v in counts.items()) + ".", "",
         "### A. Under-reaction by type", "", "Does the share keep moving, over the next five days, in the direction it moved on the news day? (bps; positive = it kept going)", "",
         "| Type | Events | News-day move, average size | Next 5 days | t | Next 20 days | t |", "|---|---|---|---|---|---|---|"]
    rowsA, E = [], {}
    for k in RX:
        e = ev(M[k])
        E[k] = e
        if len(e) < 100:
            L.append(f"| {k} | {len(e)} | too few | | | | |")
            continue
        e = e.assign(c5=np.sign(e.a0) * e.f5, c20=np.sign(e.a0) * e.f20)
        a, b = by_day(e, "c5", 4), by_day(e.dropna(subset=["c20"]), "c20", 19)
        rowsA.append((k, a[1]))
        L.append(f"| {k} | {len(e):,} | {e.a0.abs().mean()*1e4:.0f} | {a[0]:+.0f} | {a[1]:.2f} | {b[0]:+.0f} | {b[1]:.2f} |")
    keep = bh([2 * (1 - NormalDist().cdf(abs(t))) for _, t in rowsA])
    L += ["", "Surviving the luck check across types: " + (", ".join(k for (k, _), f in zip(rowsA, keep) if f) or "none") + ".", "",
          "### B. Treasury hypotheses (direction set by the content)", "", "Return in the predicted direction, bps.", "",
          "| Hypothesis | Predicted | Events | News day | Next 5 days | t | Next 20 days | t | 2010-14 / 2015-19 (20 days) | Pass? |", "|---|---|---|---|---|---|---|---|---|---|"]
    rowsB = []
    for k, s in SIGNED.items():
        e = E[k]
        if len(e) < 60:
            L.append(f"| {k} | {'up' if s > 0 else 'down'} | {len(e)} | too few to test | | | | | | |")
            continue
        e = e.assign(p5=s * e.f5, p20=s * e.f20, p0=s * e.a0)
        a, b = by_day(e, "p5", 4), by_day(e.dropna(subset=["p20"]), "p20", 19)
        h1, h2 = e[e.date < "2015-01-01"].p20.mean() * 1e4, e[e.date >= "2015-01-01"].p20.mean() * 1e4
        best = max(a[1], b[1])
        rowsB.append((k, best, bool(best >= 2.0 and h1 > 0 and h2 > 0), s))
        L.append(f"| {k} | {'up' if s > 0 else 'down'} | {len(e):,} | {e.p0.mean()*1e4:+.0f} | {a[0]:+.0f} | {a[1]:.2f} | {b[0]:+.0f} | {b[1]:.2f} | {h1:+.0f} / {h2:+.0f} | |")
    keepB = bh([1 - NormalDist().cdf(t) for _, t, _, _ in rowsB]) if rowsB else []
    passed = [k for (k, t, ok, s), f in zip(rowsB, keepB) if ok and f]
    L += ["", "Passing (t at or above 2.0, same sign in both halves, survives the luck check): " + (", ".join(passed) or "none") + ".", ""]
    # C. tone
    strong = tone.abs() >= 0.3
    e = ev(strong.fillna(False))
    tv = tone.stack(future_stack=True).reindex(pd.MultiIndex.from_frame(e[["date", "ticker"]])).to_numpy()
    e = e.assign(sg=np.sign(tv))
    e["t5"], e["t0"] = e.sg * e.f5, e.sg * e.a0
    a = by_day(e, "t5", 4)
    L += ["### C. Tone (VADER, the original design)", "", f"{len(e):,} company-days with clearly positive or negative headlines. On the day, the share moved {e.t0.mean()*1e4:+.0f} bps in the direction of the tone. "
          f"Over the next five days: {a[0]:+.0f} bps (t {a[1]:.2f}). {'PASS' if (a[0] > 0 and a[1] >= 2.0) else 'FAIL'}.", "",
          "### Portfolios for the signed hypotheses and tone (after 10 bps each way)", "", "| Portfolio | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |", "|---|---|---|---|---|---|"]
    for k, s in SIGNED.items():
        if len(E[k]) >= 60:
            net, _ = dn.portfolio(A, E[k].assign(z=float(s)), +1, 0.0010)
            L.append(f"| {k} ({'buy' if s > 0 else 'sell'}) | {dn.verdict(net)} |")
    net, _ = dn.portfolio(A, e.assign(z=e.sg), +1, 0.0010)
    L.append(f"| tone (follow) | {dn.verdict(net)} |")
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "headline_test.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
