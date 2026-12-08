"""Describe the FNSPID news archive before any back-test (research/STOCKTAKE.md, first step). No data is stored in the repo.
    python research/news_describe.py          (run on GitHub Actions)
"""
import os
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = "Zihan1004/FNSPID"
BUDGET = 45 * 60


def find(cols, *names):
    low = {c.lower(): c for c in cols}
    for n in names:
        if n in low:
            return low[n]
    return None


def main():
    from huggingface_hub import HfApi
    t0 = time.time()
    info = HfApi().dataset_info(REPO, files_metadata=True)
    files = sorted(((s.rfilename, s.size or 0) for s in info.siblings), key=lambda x: x[0])
    L = [f"## The FNSPID news archive ({REPO}), described {pd.Timestamp.now('UTC').date()}", "", "### Files", "", "| File | Size |", "|---|---|"]
    for f, sz in files:
        L.append(f"| {f} | {sz/1e9:.2f} GB |" if sz > 5e7 else f"| {f} | {sz/1e6:.1f} MB |")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "news_archive.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L), flush=True)
    sp = set(open(os.path.join(HERE, "spx_members_2010_on.txt")).read().split())
    news = [(f, sz) for f, sz in files if f.lower().startswith("stock_news") and f.lower().endswith(".csv")]
    for f, sz in sorted(news, key=lambda x: x[1]):
        url = f"https://huggingface.co/datasets/{REPO}/resolve/main/{f}"
        L += ["", f"### {f} ({sz/1e9:.2f} GB)", ""]
        try:
            head = pd.read_csv(url, nrows=2000, dtype=str, on_bad_lines="skip")
        except Exception as e:  # noqa: BLE001
            L.append(f"Could not read: {type(e).__name__}: {str(e)[:120]}")
            continue
        cols = list(head.columns)
        dcol, tcol, hcol = find(cols, "date", "datetime", "time"), find(cols, "stock_symbol", "symbol", "ticker"), find(cols, "article_title", "title", "headline")
        xcol, pcol, ucol = find(cols, "article", "text", "content"), find(cols, "publisher", "source"), find(cols, "url", "link")
        L.append("Columns: " + ", ".join(cols))
        L.append("Date examples: " + "; ".join(head[dcol].dropna().astype(str).head(3)) if dcol else "No date column found.")
        if not (dcol and tcol and hcol):
            continue
        use = [c for c in (dcol, tcol, hcol, pcol, ucol) if c]
        n = bad = dup = timed = dup_n = 0
        has_text = head[xcol].notna().mean() if xcol else 0
        per_year, tick_year, sp_days, pubs, seen, title_len = {}, {}, {}, {}, set(), []
        complete = True
        try:
            for ch in pd.read_csv(url, chunksize=100_000, usecols=lambda c: c in use, dtype=str, on_bad_lines="skip"):   # article text is not read: too large
                d = pd.to_datetime(ch[dcol], errors="coerce", utc=True)
                bad += d.isna().sum()
                ch = ch[d.notna()].assign(_d=d[d.notna()])
                n += len(ch)
                timed += ((ch._d.dt.hour != 0) | (ch._d.dt.minute != 0)).sum()
                ch["_y"], ch["_day"] = ch._d.dt.year, ch._d.dt.strftime("%Y%m%d")
                tk = ch[tcol].astype(str).str.upper()
                key = pd.util.hash_pandas_object(tk + "|" + ch._day + "|" + ch[hcol].astype(str).str[:80], index=False)
                key = key[key % 10 == 0]                               # a one-in-ten sample of items is enough to estimate repeats
                isdup = key.isin(seen) | key.duplicated()
                dup += isdup.sum()
                dup_n += len(key)
                seen.update(key[~isdup].tolist())
                for y, g in ch.groupby("_y"):
                    per_year[y] = per_year.get(y, 0) + len(g)
                    tick_year.setdefault(y, set()).update(tk[g.index].unique())
                    m = tk[g.index].isin(sp)
                    sp_days.setdefault(y, set()).update((tk[g.index][m] + g._day[m]).unique())
                if pcol:
                    for k, v in ch[pcol].value_counts().head(30).items():
                        pubs[k] = pubs.get(k, 0) + v
                if len(title_len) < 20000:
                    title_len += ch[hcol].astype(str).str.len().head(2000).tolist()
                if time.time() - t0 > BUDGET:
                    complete = False
                    break
        except Exception as e:  # noqa: BLE001
            L.append(f"Stopped early: {type(e).__name__}: {str(e)[:120]}")
            complete = False
        if n == 0:
            L.append("No dated rows read.")
            continue
        L += [f"Rows read: {n:,}{'' if complete else ' (partial: time budget reached, so yearly counts are incomplete)'}; rows with an unreadable date: {bad:,}.",
              f"Items carrying a time of day: {timed/n*100:.0f}%. Repeats of the same ticker, day and headline: {dup/max(dup_n,1)*100:.0f}%.",
              (f"Rows with article text (first 2,000 rows only): {has_text*100:.0f}%." if xcol else "No article-text column."),
              f"Typical headline length: {int(np.median(title_len))} characters.", "",
              "| Year | Items | Tickers | S&P members covered | Share of S&P member trading days with at least one item |", "|---|---|---|---|---|"]
        for y in sorted(per_year):
            spt = {k[:-8] for k in sp_days.get(y, ())}
            share = len(sp_days.get(y, ())) / (max(len(spt), 1) * 252)
            L.append(f"| {y} | {per_year[y]:,} | {len(tick_year[y]):,} | {len(spt)} | {min(share, 1)*100:.0f}% |")
        if pubs:
            L += ["", "Largest sources: " + ", ".join(f"{k} ({v:,})" for k, v in sorted(pubs.items(), key=lambda z: -z[1])[:8])]
        open(os.path.join(OUT, "news_archive.md"), "w").write("\n".join(L) + "\n")
        print("\n".join(L[-40:]), flush=True)
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "news_archive.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
