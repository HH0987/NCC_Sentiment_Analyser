"""Probe: do the filings archives carry CFO certifications (Exhibit 31.2) with names? No returns are looked at."""
import json
import os
import re

import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
CERT = re.compile(r"I,\s+([A-Z][A-Za-z.\-' ]{3,60}?),\s+(?:hereby\s+)?certify", re.S)
L = []
sib = HfApi().dataset_info("kapilrao/SEC-EDGAR", files_metadata=True).siblings
for folder in ("10-K/", "10-Q/"):
    fs = sorted([s for s in sib if s.rfilename.startswith(folder) and s.rfilename.endswith(".parquet")], key=lambda s: s.rfilename)
    L.append(f"## {folder}: {len(fs)} files, {sum(s.size or 0 for s in fs)/1e9:.1f} GB; first {fs[0].rfilename if fs else '-'}, last {fs[-1].rfilename if fs else '-'}")
    for s in (fs[len(fs) // 2], fs[-1]) if fs else ():
        p = hf_hub_download("kapilrao/SEC-EDGAR", s.rfilename, repo_type="dataset")
        pf = pq.ParquetFile(p)
        L.append(f"\n{s.rfilename}: rows {pf.metadata.num_rows:,}; columns {pf.schema_arrow.names}")
        b = next(pf.iter_batches(batch_size=60))
        rows = b.to_pylist()
        r0 = rows[0]
        L.append("example metadata: " + json.dumps({k: str(v)[:200] for k, v in r0.items() if k != "text"})[:1500])
        hits, cfo = 0, 0
        for r in rows:
            t = str(r.get("text", ""))
            names = CERT.findall(t)
            if names:
                hits += 1
            for m in CERT.finditer(t):
                if re.search(r"(?:Chief|Principal)\s+Financial\s+Officer", t[m.end():m.end() + 6000]):
                    cfo += 1
                    break
        t = str(rows[0].get("text", ""))
        L.append(f"text length of first row: {len(t):,}; rows with a certification: {hits}/{len(rows)}; with a CFO certification: {cfo}/{len(rows)}")
        m = CERT.search(t)
        if m:
            L.append("snippet: " + t[max(0, m.start() - 200):m.start() + 400].replace("\n", " "))
        L.append("names found in first 10 rows: " + "; ".join(", ".join(CERT.findall(str(r.get('text', ''))))[:120] for r in rows[:10]))
        os.remove(p)
open(os.path.join(OUT, "probe_cfo_names.md"), "w").write("\n".join(L))
print("\n".join(L))
