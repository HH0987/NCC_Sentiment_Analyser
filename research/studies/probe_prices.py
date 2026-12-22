"""Probe: does the FNSPID archive carry daily stock prices, including companies that later delisted? No returns analysed."""
import io
import os
import zipfile

from huggingface_hub import HfApi, hf_hub_download

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
L = []
sib = HfApi().dataset_info("Zihan1004/FNSPID", files_metadata=True).siblings
for s in sib:
    L.append(f"- {s.rfilename}: {(s.size or 0) / 1e6:,.0f} MB")
pz = [s for s in sib if "price" in s.rfilename.lower() and s.rfilename.endswith(".zip")]
if pz:
    p = hf_hub_download("Zihan1004/FNSPID", pz[0].rfilename, repo_type="dataset")
    z = zipfile.ZipFile(p)
    names = z.namelist()
    L.append(f"\n{pz[0].rfilename}: {len(names):,} files; first: {names[:5]}")
    import pandas as pd
    for n in names[1:4]:
        try:
            d = pd.read_csv(io.BytesIO(z.read(n)))
            L.append(f"{n}: {len(d)} rows, columns {list(d.columns)}, {d.iloc[0].to_dict()} ... {d.iloc[-1].to_dict()}")
        except Exception as e:  # noqa: BLE001
            L.append(f"{n}: {e}")
    # how many series end well before 2023 (likely delisted or acquired)?
    ends = []
    for n in names[:600]:
        if not n.lower().endswith(".csv"):
            continue
        try:
            d = pd.read_csv(io.BytesIO(z.read(n)), usecols=[0])
            ends.append(str(d.iloc[:, 0].max()))
        except Exception:  # noqa: BLE001
            pass
    import collections
    L.append("year of last row, first 600 files: " + str(sorted(collections.Counter(e[:4] for e in ends).items())))
open(os.path.join(OUT, "probe_prices.md"), "w").write("\n".join(L))
print("\n".join(L))
