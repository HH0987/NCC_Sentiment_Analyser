"""Data probe for PREREG40 (no returns are looked at): column schemas of the ZipLime fundamentals tables."""
import json
import os

from huggingface_hub import HfApi, hf_hub_download
import pyarrow.parquet as pq

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
L = []
repo = "ZipLime/company-fundamentals"
sib = [s for s in HfApi().dataset_info(repo, files_metadata=True).siblings]
want = ["data/fundamentals_wide/period_year=2015", "data/fundamentals/period_year=2015", "data/facts/knowledge_quarter=2015q2",
        "data/pit/knowledge_year=2015", "data/quarters", "data/filings"]
for w in want:
    fs = sorted([s for s in sib if s.rfilename.startswith(w) and s.rfilename.endswith(".parquet")], key=lambda s: -(s.size or 0))
    if not fs:
        L.append(f"## {w}: no parquet files")
        continue
    p = hf_hub_download(repo, fs[0].rfilename, repo_type="dataset")
    pf = pq.ParquetFile(p)
    L.append(f"## {fs[0].rfilename}: rows {pf.metadata.num_rows:,}")
    L.append("columns: " + ", ".join(pf.schema_arrow.names))
    t = pf.read_row_group(0).to_pandas().head(3)
    for r in t.to_dict("records"):
        L.append("  " + json.dumps({k: str(v)[:80] for k, v in r.items()})[:3000])
    if "tag" in pf.schema_arrow.names:
        tags = pf.read(columns=["tag"]).to_pandas()["tag"].value_counts()
        hits = [x for x in tags.index if any(k in x for k in ("AccountsPayable", "CostOf", "AccountsReceivable", "Revenue", "SupplierFinance"))]
        L.append("payables/receivables/revenue tags: " + ", ".join(f"{h} ({tags[h]})" for h in hits[:40]))
    L.append("")
other = sorted({s.rfilename for s in sib if not s.rfilename.startswith("data/")})
L.append("Top-level files: " + ", ".join(other))
open(os.path.join(OUT, "probe_supplier_data2.md"), "w").write("\n".join(L))
print("\n".join(L))
