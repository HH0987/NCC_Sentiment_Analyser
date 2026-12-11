"""Data probe for PREREG40 (no returns are looked at): schemas of the fundamentals and 10-K text datasets."""
import json
import os

from huggingface_hub import HfApi, hf_hub_download
import pyarrow.parquet as pq

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
L = []
api = HfApi()
for repo in ["ZipLime/company-fundamentals", "PleIAs/SEC", "FinzData/sec-financial-statements"]:
    L.append(f"## {repo}")
    try:
        sib = [s for s in api.dataset_info(repo, files_metadata=True).siblings]
        L.append(f"{len(sib)} files, {sum((s.size or 0) for s in sib)/1e9:.1f} GB")
        folders = {}
        for s in sib:
            k = s.rfilename.rsplit("/", 1)[0] if "/" in s.rfilename else "."
            folders.setdefault(k, [0, 0])
            folders[k][0] += 1
            folders[k][1] += s.size or 0
        for k, (n, b) in sorted(folders.items()):
            L.append(f"- {k}: {n} files, {b/1e9:.2f} GB")
        seen = set()
        for s in sib:
            k = s.rfilename.rsplit("/", 1)[0] if "/" in s.rfilename else "."
            if s.rfilename.endswith(".parquet") and k not in seen and (s.size or 0) < 3e9:
                seen.add(k)
                p = hf_hub_download(repo, s.rfilename, repo_type="dataset")
                pf = pq.ParquetFile(p)
                L.append(f"\n{s.rfilename}: rows {pf.metadata.num_rows:,}; columns {pf.schema_arrow.names}")
                b = next(pf.iter_batches(batch_size=3))
                for r in b.to_pylist()[:2]:
                    L.append("  " + json.dumps({k2: (str(v)[:150]) for k2, v in r.items()}))
                os.remove(p)
            if s.rfilename.lower().endswith((".md", ".json")) and (s.size or 0) < 200000 and "readme" in s.rfilename.lower():
                p = hf_hub_download(repo, s.rfilename, repo_type="dataset")
                L.append("README excerpt: " + open(p, encoding="utf-8", errors="ignore").read()[:3000].replace("\n", " "))
    except Exception as e:
        L.append(f"failed: {type(e).__name__}: {e}")
    L.append("")
open(os.path.join(OUT, "probe_supplier_data.md"), "w").write("\n".join(L))
print("\n".join(L))
