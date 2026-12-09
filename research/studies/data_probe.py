"""Inventory of candidate filing-text sources before any extraction. No study; nothing is tested.
    python research/studies/data_probe.py          (run on GitHub Actions)
"""
import io
import json
import os
import zipfile

import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT = os.path.join(HERE, "out")
L = []
SOURCES = ["eloukas/edgar-corpus", "chiheemwong/cleaned_sec_docs", "kapilrao/SEC-EDGAR", "mikedd/EDGAR_FILINGS_DATASET", "arthrod/SEC_filings_1994_2024"]


def save():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "data_probe.md"), "w").write("\n".join(L) + "\n")


def peek(repo, f):
    """First record(s) of a file without downloading all of it where possible."""
    from huggingface_hub import hf_hub_download, HfFileSystem
    fs = HfFileSystem()
    path = f"datasets/{repo}/{f}"
    if f.endswith(".parquet"):
        import pyarrow.parquet as pq
        with fs.open(path, "rb") as fh:
            pf = pq.ParquetFile(fh)
            t = next(pf.iter_batches(batch_size=3)).to_pandas()
            return f"rows {pf.metadata.num_rows:,}; columns {list(t.columns)}; first row: " + json.dumps({k: str(v)[:160] for k, v in t.iloc[0].items()})
    if f.endswith((".jsonl", ".json")):
        with fs.open(path, "rb") as fh:
            line = fh.readline(5_000_000).decode("utf-8", "replace")
        rec = json.loads(line)
        return "keys " + str(list(rec)) + "; " + json.dumps({k: (str(v)[:120] + f" [len {len(str(v)):,}]") for k, v in rec.items()})
    if f.endswith(".zip"):
        p = hf_hub_download(repo, f, repo_type="dataset")
        z = zipfile.ZipFile(p)
        names = z.namelist()
        first = names[0]
        head = z.open(first).readline(5_000_000).decode("utf-8", "replace")
        out = f"{len(names):,} members, e.g. {names[:3]}; first line of {first}: {head[:400]}"
        os.remove(p)
        return out
    return "format not peeked"


def main():
    from huggingface_hub import HfApi
    api = HfApi()
    L.extend(["## Filing-text sources: inventory", ""])
    for repo in SOURCES:
        L.extend([f"### {repo}", ""])
        try:
            info = api.dataset_info(repo, files_metadata=True)
        except Exception as e:  # noqa: BLE001
            L.append(f"Not reachable: {type(e).__name__}: {str(e)[:150]}")
            save()
            continue
        files = [(s.rfilename, s.size or 0) for s in info.siblings]
        df = pd.DataFrame(files, columns=["file", "size"])
        df["ext"] = df.file.str.extract(r"(\.[a-z0-9]+)$", expand=False).fillna("")
        df["top"] = df.file.str.split("/").str[:2].str.join("/")
        L.append(f"{len(df):,} files, {df['size'].sum()/1e9:.1f} GB. By type: " + ", ".join(f"{k} {v:,}" for k, v in df.ext.value_counts().head(6).items()))
        g = df.groupby("top").agg(n=("file", "size"), gb=("size", lambda s: s.sum() / 1e9)).sort_values("gb", ascending=False)
        L.append("Largest folders: " + "; ".join(f"{k} ({int(r.n)} files, {r.gb:.1f} GB)" for k, r in g.head(12).iterrows()))
        L.append("Sample files: " + ", ".join(df.file.head(8)))
        data = df[df.ext.isin([".parquet", ".jsonl", ".json", ".zip"]) & (df["size"] > 0)].sort_values("size")
        if len(data):
            f = data.iloc[len(data) // 2].file
            try:
                L.append(f"Peek at {f}: " + peek(repo, f))
            except Exception as e:  # noqa: BLE001
                L.append(f"Peek at {f} failed: {type(e).__name__}: {str(e)[:150]}")
        L.append("")
        save()
    print("\n".join(L))


if __name__ == "__main__":
    try:
        main()
    finally:
        save()
