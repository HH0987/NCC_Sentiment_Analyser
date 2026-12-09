"""Payout raised in smaller companies, 20-day hold, 2020 onward. Rules: research/prereg/PREREG36.md.
    python research/studies/payout_holdout.py          (run on GitHub Actions)
"""
import csv
import io
import os
import sys
import time

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
from battery import nw_t  # noqa: E402
from dividend_flow import membership  # noqa: E402
from headline_types import RX  # noqa: E402

BIG = "https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/nasdaq_exteral_data.csv"
MIRROR = "sabareesh88/FNSPID_external"
START, HOLD = "2020-01-01", 20
L = []


def save():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "payout_holdout.md"), "w").write("\n".join(L) + "\n")


class Resumable(io.RawIOBase):
    """A download that picks up where it stopped if the connection drops."""
    def __init__(self, url):
        import requests
        self.req, self.url, self.pos, self.retries = requests, url, 0, 0
        self._open()

    def _open(self):
        h = {"Range": f"bytes={self.pos}-"} if self.pos else {}
        self.r = self.req.get(self.url, headers=h, stream=True, timeout=120)
        self.r.raise_for_status()
        self.raw = self.r.raw

    def readable(self):
        return True

    def readinto(self, b):
        for _ in range(8):
            try:
                n = self.raw.readinto(b)
                self.pos += n
                return n
            except Exception:  # noqa: BLE001
                self.retries += 1
                time.sleep(15)
                self._open()
        raise IOError("download kept failing")


def scan(rows, idx_title, idx_date, idx_tk, keep):
    """keep(date_str) -> bool. Returns ticker counts and the payout-raised items."""
    rx = RX["payout raised"]
    counts, hits, n = {}, [], 0
    for row in rows:
        if len(row) <= max(idx_title, idx_date, idx_tk):
            continue
        d = row[idx_date]
        if not keep(d):
            continue
        n += 1
        tk = row[idx_tk].strip().upper()
        counts[tk] = counts.get(tk, 0) + 1
        if rx.search(row[idx_title]):
            hits.append((d, tk, row[idx_title]))
    return counts, hits, n


def read_news():
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    keep = lambda d: d[:4] >= "2020" and d[:4] <= "2024"
    counts, hits, stats = {}, [], {}
    # headline file (Parquet copy)
    n_small = 0
    for sh in sorted(s.rfilename for s in HfApi().dataset_info(MIRROR).siblings if s.rfilename.endswith(".parquet")):
        p = hf_hub_download(MIRROR, sh, repo_type="dataset")
        for b in pq.ParquetFile(p).iter_batches(batch_size=500_000, columns=["Date", "Article_title", "Stock_symbol"]):
            ch = b.to_pandas().astype(str)
            c, h, n = scan(ch[["Article_title", "Date", "Stock_symbol"]].itertuples(index=False, name=None), 0, 1, 2, keep)
            for k, v in c.items():
                counts[k] = counts.get(k, 0) + v
            hits += h
            n_small += n
        os.remove(p)
    stats["headline file, 2020 on"] = n_small
    # larger file, streamed
    csv.field_size_limit(sys.maxsize)
    t0 = time.time()
    src = Resumable(BIG)
    text = io.TextIOWrapper(io.BufferedReader(src, 1 << 22), encoding="utf-8", errors="replace", newline="")
    rd = csv.reader(text)
    head = next(rd)
    col = {c: i for i, c in enumerate(head)}
    c, h, n = scan(rd, col["Article_title"], col["Date"], col["Stock_symbol"], keep)
    for k, v in c.items():
        counts[k] = counts.get(k, 0) + v
    hits += h
    stats["larger file, 2020 on"] = n
    stats["larger file: GB read, minutes, reconnects"] = (round(src.pos / 1e9, 1), round((time.time() - t0) / 60), src.retries)
    H = pd.DataFrame(hits, columns=["date", "ticker", "title"]).drop_duplicates()
    H["ts"] = pd.to_datetime(H.date, errors="coerce", utc=True)
    H = H.dropna(subset=["ts"])
    H["day"] = H.ts.dt.strftime("%Y%m%d")
    H = H.drop_duplicates(["ticker", "day", "title"])
    return counts, H, stats


def effective_day(H, idx):
    ts = H.ts
    timed = (ts.dt.hour != 0) | (ts.dt.minute != 0) | (ts.dt.second != 0)
    et = ts.dt.tz_convert("America/New_York")
    eff = et.dt.tz_localize(None).dt.normalize()
    eff = eff.where(~(timed & (et.dt.hour >= 16)), eff + pd.Timedelta(days=1))
    eff = eff.where(timed, ts.dt.tz_localize(None).dt.normalize())
    return idx.searchsorted(eff.to_numpy())


def book(w_events, R, Roc, idx, cols, cap, cost):
    """Equal weight across open positions, each at most `cap`; position held open of day 1 to close of day HOLD."""
    pos = np.zeros((len(idx), len(cols)))
    first = np.zeros_like(pos, dtype=bool)
    for r, c in w_events:
        a, b = r + 1, min(r + HOLD, len(idx) - 1)
        if a >= len(idx):
            continue
        pos[a:b + 1, c] = 1
        first[a, c] = True
    n = pos.sum(axis=1)
    w = pos * np.minimum(1 / np.maximum(n, 1), cap)[:, None]
    day = np.where(first, Roc, R)
    gross = np.nansum(w * day, axis=1)
    wdf = pd.DataFrame(w)
    turn = (wdf - wdf.shift(1).fillna(0)).abs().sum(axis=1).to_numpy() + np.abs(w).sum(axis=1) * 0  # exit is counted by the drop in weight
    return pd.Series(gross - turn * cost, index=idx), pd.Series(n, index=idx), pd.Series(np.abs(w).sum(axis=1), index=idx)


def verdict(x):
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    t = nw_t(x.to_numpy(), lags=5)
    s, lo, hi = t / np.sqrt(yrs), (t - 1.645) / np.sqrt(yrs), (t + 1.645) / np.sqrt(yrs)
    v = "REJECT" if hi < 0.5 else ("CONTINUE" if (s >= 0.5 and lo > 0) else "UNDETERMINED")
    cum = (1 + x).cumprod()
    return f"{x.mean()*252*100:+.1f}% | {t:.2f} | {s:+.2f} ({lo:+.2f} to {hi:+.2f}) | {(cum/cum.cummax()-1).min()*100:.0f}% | {v}", v, t


def main(news_fn=None, prices_fn=None):
    import small_news as sn
    counts, H, stats = (news_fn or read_news)()
    L.extend([f"## Payout raised in smaller companies, 20-day hold, {START[:4]} onward (unseen data)", "",
              "Headlines read from 2020 on: " + "; ".join(f"{k}: {v}" for k, v in stats.items()) + ".",
              f"Payout-raised headlines (distinct ticker, day, headline): {len(H):,}; dates {H.ts.min().date() if len(H) else '-'} to {H.ts.max().date() if len(H) else '-'}."])
    save()
    tickers = sorted(k for k, v in counts.items() if v >= 20 and k.replace(".", "").replace("-", "").isalnum() and len(k) <= 6)
    O, C, V = (prices_fn or sn.prices)(tickers + ["IWM"], start="2019-06-01", end="2024-06-30")
    iwm = C["IWM"] if "IWM" in C else None
    C, O, V = C.drop(columns=["IWM"], errors="ignore"), O.drop(columns=["IWM"], errors="ignore"), V.drop(columns=["IWM"], errors="ignore")
    idx, cols = C.index, C.columns
    member = membership(idx, cols)
    dvol = (C * V).rolling(60, min_periods=40).median().shift(1)
    elig = ~member & (C.shift(1) >= 2) & (dvol >= 5e5)
    ret = (C / C.shift(1) - 1).where(lambda d: d.abs() < 0.6)
    oc = (C / O - 1).where(lambda d: d.abs() < 0.6)
    mkt, mkt_oc = ret.where(elig).mean(axis=1), oc.where(elig).mean(axis=1)
    abn, abn_oc = ret.sub(mkt, axis=0), oc.sub(mkt_oc, axis=0)
    L.extend([f"Tickers with at least 20 headlines from 2020: {len(tickers):,}; with prices: {len(cols):,}. Download: {getattr(sn.prices, 'passes', '')}.",
              f"Eligible companies on a typical day: {int(elig.loc[START:].sum(axis=1).median())}.", ""])
    save()
    # events
    H = H[H.ticker.isin(set(cols))].copy()
    H["r"] = effective_day(H, idx)
    H["c"] = cols.get_indexer(H.ticker)
    H = H[(H.r < len(idx)) & (H.c >= 0)].drop_duplicates(["r", "c"]).sort_values(["c", "r"])
    prev = H.groupby("c").r.shift(1)
    H = H[prev.isna() | (H.r - prev > 5)]
    E = elig.to_numpy()
    H = H[E[H.r, H.c] & (idx[H.r] >= pd.Timestamp(START))]
    A, Aoc = abn.to_numpy(), abn_oc.to_numpy()
    rows = []
    for r, c in zip(H.r, H.c):
        if r + HOLD >= len(idx):
            continue
        f = Aoc[r + 1, c] + np.nansum(A[r + 2: r + HOLD + 1, c])
        if np.isfinite(Aoc[r + 1, c]):
            rows.append((idx[r], cols[c], A[r, c], Aoc[r + 1, c] + np.nansum(A[r + 2: r + 6, c]), f))
    ev = pd.DataFrame(rows, columns=["date", "ticker", "a0", "f5", "f20"])
    d = ev.groupby("date").f20.mean()
    t20 = nw_t(d.to_numpy(), lags=19) if len(d) > 30 else np.nan
    d5 = ev.groupby("date").f5.mean()
    m20 = d.mean()                                   # the t-statistic is on the by-day average, so the range must use the same average
    ok1 = bool(m20 > 0 and t20 >= 1.5)
    se = m20 / t20 if t20 and np.isfinite(t20) and t20 != 0 else np.nan
    lo90, hi90 = m20 - 1.645 * abs(se), m20 + 1.645 * abs(se)
    stat = "PASS" if ok1 else ("UNDETERMINED (range still includes +44 bps)" if hi90 >= 0.0044 else "REJECT (range excludes +44 bps)")
    yr = ev.groupby(ev.date.dt.year).f20.agg(["mean", "count"])
    L.extend(["### 1. Statistical test", "", f"{len(ev):,} events. On the news day: {np.nanmean(ev.a0)*1e4:+.0f} bps beyond the average. "
              f"Next 5 days: {d5.mean()*1e4:+.0f} bps (t {nw_t(d5.to_numpy(), lags=4):.2f}). Next 20 days: {m20*1e4:+.0f} bps (t {t20:.2f}). "
              f"90% range {lo90*1e4:+.0f} to {hi90*1e4:+.0f} bps. {stat} (mark: t 1.5). For comparison, 2010-2019: +44 bps, t 2.71.",
              "By year (bps, events): " + "  ".join(f"{y}: {r['mean']*1e4:+.0f} ({int(r['count'])})" for y, r in yr.iterrows()), "",
              "### 2. Profit test", "", "| Book | Cost each way | Return a year | t | Sharpe (90% range) | Worst fall | Verdict |", "|---|---|---|---|---|---|---|"])
    save()
    evs = list(zip(idx.get_indexer(ev.date), cols.get_indexer(ev.ticker)))
    R, Roc = abn.to_numpy(), abn_oc.to_numpy()
    res = {}
    for cost in (0.0030, 0.0010, 0.0):
        net, n, gross_exp = book(evs, R, Roc, idx, cols, 0.10, cost)
        net = net.loc[START:idx[-HOLD - 1]]
        line, v, t = verdict(net)
        res[cost] = (net.mean() * 252, v)
        L.append(f"| Beyond the eligible average | {cost*1e4:.0f} bps | {line} |")
    if iwm is not None:
        Rraw, Rroc = ret.to_numpy(), oc.to_numpy()
        net, n, ex = book(evs, Rraw, Rroc, idx, cols, 0.10, 0.0030)
        hedge = (iwm.pct_change().reindex(idx).fillna(0) * ex).fillna(0)
        x = (net - hedge).loc[START:idx[-HOLD - 1]]
        L.append(f"| Against IWM (tradable hedge) | 30 bps | {verdict(x)[0]} |")
    g, c30 = res[0.0][0], res[0.0030][0]
    be = 30 * g / (g - c30) if g > c30 else np.nan
    L.extend(["", f"Positions held on a typical day: {int(n.loc[START:].median())}. Break-even cost: about {be:.0f} bps each way.", "",
              f"## Verdict: statistical {stat}; profit at 30 bps {res[0.0030][1]}."])
    ev.round(6).to_csv(os.path.join(OUT, "payout_holdout_events.csv"), index=False)
    save()
    print("\n".join(L))


if __name__ == "__main__":
    try:
        main()
    finally:
        save()
