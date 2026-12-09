"""Describe the FNSPID news archive before any back-test (research/reports/STOCKTAKE.md, first step). No data is stored in the repo.
Full pass uses a Parquet copy of the headline file so that only the small columns are read; the original files are listed and sampled.
    python research/studies/news_describe.py          (run on GitHub Actions)
"""
import os

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
REPO, MIRROR = "Zihan1004/FNSPID", "sabareesh88/FNSPID_external"
L = []


def save():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "news_archive.md"), "w").write("\n".join(L) + "\n")


def find(cols, *names):
    low = {c.lower(): c for c in cols}
    return next((low[n] for n in names if n in low), None)


def main():
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    api = HfApi()
    L.extend([f"## The FNSPID news archive, described {pd.Timestamp.now('UTC').date()}", "", f"### Original files ({REPO})", "", "| File | Size |", "|---|---|"])
    files = sorted(((s.rfilename, s.size or 0) for s in api.dataset_info(REPO, files_metadata=True).siblings))
    for f, sz in files:
        L.append(f"| {f} | {sz/1e9:.2f} GB |" if sz > 5e7 else f"| {f} | {sz/1e6:.1f} MB |")
    save()
    for f, sz in files:                                             # first rows of each original news file: columns and date format only
        if not (f.lower().startswith("stock_news") and f.lower().endswith(".csv")):
            continue
        try:
            import io, requests                                 # only the first 3 MB: pandas would otherwise download the whole file into memory
            raw = requests.get(f"https://huggingface.co/datasets/{REPO}/resolve/main/{f}", headers={"Range": "bytes=0-3000000"}, timeout=120).content[:3_000_001]
            h = pd.read_csv(io.BytesIO(raw[: raw.rfind(b"\n")]), dtype=str, on_bad_lines="skip", engine="python").iloc[:-1].head(300)
            d = find(h.columns, "date", "datetime", "time")
            x = find(h.columns, "article", "text", "content")
            L.extend(["", f"{f}: columns {', '.join(h.columns)}. Date examples: {'; '.join(h[d].dropna().astype(str).head(3)) if d else 'none'}. "
                      f"Rows with article text in the first 300: {h[x].notna().mean()*100:.0f}%." if x else f"{f}: columns {', '.join(h.columns)}."])
        except Exception as e:  # noqa: BLE001
            L.extend(["", f"{f}: could not read the first rows ({type(e).__name__})."])
        save()
    shards = sorted(s.rfilename for s in api.dataset_info(MIRROR).siblings if s.rfilename.endswith(".parquet"))
    L.extend(["", f"### Full pass over the headline file (Parquet copy: {MIRROR}, {len(shards)} parts)", ""])
    sp = set(open(os.path.join(HERE, "data", "spx_members_2010_on.txt")).read().split())
    n = bad = timed = 0
    per_year, tick_year, days, nulls, rows_meta, tlen, dup, dupn, hours = {}, {}, [], {}, 0, [], 0, 0, {}
    seen = set()
    for sh in shards:
        p = hf_hub_download(MIRROR, sh, repo_type="dataset")
        pf = pq.ParquetFile(p)
        cols = pf.schema_arrow.names
        if not rows_meta:
            L.append("Columns: " + ", ".join(cols))
        for i in range(pf.metadata.num_row_groups):
            rg = pf.metadata.row_group(i)
            rows_meta += rg.num_rows
            for j in range(rg.num_columns):
                c = rg.column(j)
                if c.statistics is not None and c.statistics.null_count is not None:
                    nulls[c.path_in_schema] = nulls.get(c.path_in_schema, 0) + c.statistics.null_count
        dcol, tcol, hcol = find(cols, "date"), find(cols, "stock_symbol", "symbol"), find(cols, "article_title", "title")
        for b in pf.iter_batches(batch_size=500_000, columns=[dcol, tcol, hcol]):
            ch = b.to_pandas()
            if n == 0:
                L.append("Date examples: " + "; ".join(ch[dcol].dropna().astype(str).head(3)))
            d = pd.to_datetime(ch[dcol], errors="coerce", utc=True)
            bad += int(d.isna().sum())
            ch, d = ch[d.notna()], d[d.notna()]
            n += len(ch)
            has_time = (d.dt.hour != 0) | (d.dt.minute != 0)
            timed += int(has_time.sum())
            for hh, v in d[has_time].dt.hour.value_counts().items():
                hours[hh] = hours.get(hh, 0) + int(v)
            tk, day, yr = ch[tcol].astype(str).str.upper(), (d.dt.year * 10000 + d.dt.month * 100 + d.dt.day).astype("int32"), d.dt.year
            key = pd.util.hash_pandas_object(tk + "|" + day.astype(str) + "|" + ch[hcol].astype(str).str[:80], index=False)
            key = key[key % 10 == 0]
            isdup = key.isin(seen) | key.duplicated()
            dup, dupn = dup + int(isdup.sum()), dupn + len(key)
            seen.update(key[~isdup].tolist())
            for y, c in yr.value_counts().items():
                per_year[y] = per_year.get(y, 0) + int(c)
            for y, g in tk.groupby(yr):
                tick_year.setdefault(y, set()).update(g.unique())
            m = tk.isin(sp)
            days.append(pd.DataFrame({"t": tk[m].to_numpy(), "d": day[m].to_numpy()}).drop_duplicates())
            if len(tlen) < 20000:
                tlen += ch[hcol].astype(str).str.len().head(3000).tolist()
        os.remove(p)
        L.append(f"(read {sh}: {n:,} rows so far)")
        save()
    D = pd.concat(days).drop_duplicates()
    D["y"] = D.d // 10000
    L[:] = [x for x in L if not x.startswith("(read ")]
    L.extend([f"Rows: {rows_meta:,}; with a readable date: {n:,}; unreadable: {bad:,}.",
              f"Items carrying a time of day: {timed/max(n,1)*100:.0f}%" + (" (most common hours, UTC: " + ", ".join(f"{h:02d}h {v/timed*100:.0f}%" for h, v in sorted(hours.items(), key=lambda z: -z[1])[:5]) + ")." if timed else "."),
              f"Repeats of the same ticker, day and headline: {dup/max(dupn,1)*100:.0f}%. Typical headline length: {int(np.median(tlen))} characters.",
              "Share of rows with a value, by column: " + ", ".join(f"{k} {100 - v/rows_meta*100:.0f}%" for k, v in nulls.items()), "",
              "| Year | Items | Tickers | S&P members covered | Days with at least one item, per covered member | Share of their trading days |", "|---|---|---|---|---|---|"])
    for y in sorted(per_year):
        g = D[D.y == y]
        k = g.t.nunique()
        per = len(g) / max(k, 1)
        L.append(f"| {y} | {per_year[y]:,} | {len(tick_year[y]):,} | {k} | {per:.0f} | {min(per/252, 1)*100:.0f}% |")
    save()
    print("\n".join(L))


if __name__ == "__main__":
    try:
        main()
    finally:
        save()
