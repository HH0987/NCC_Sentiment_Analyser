"""Build two event tables from free filing archives. Data preparation only: no returns are computed and nothing is tested.

A. research/data/events_8k.csv.gz: one row per 8-K (current report) with the item codes it reports and a flag for a finance chief leaving.
   Source: kapilrao/SEC-EDGAR (Hugging Face), folder 8-K.
B. research/data/tenk_language.csv.gz: one row per annual report with counts of treasury and stress language in the
   management discussion (section 7) and risk factors (section 1A). Source: eloukas/edgar-corpus, 1993-2020.

    python research/studies/filing_events.py          (run on GitHub Actions)
"""
import json
import os
import re
import time

import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT, DATA = os.path.join(HERE, "out"), os.path.join(HERE, "data")
L = []

# 8-K items that bear on a company's treasury state (Form 8-K item list, 2004 onward)
ITEMS = ["1.01", "1.02", "1.03", "2.02", "2.03", "2.04", "2.05", "2.06", "3.01", "3.02", "4.01", "4.02", "5.02", "8.01"]
ITEM_RX = re.compile(r"item\s*(\d)\s*\.\s*(\d{2})", re.I)
CFO_RX = re.compile(r"(chief financial officer|\bcfo\b|principal financial officer)", re.I)
LEAVE_RX = re.compile(r"(resign|retire|step(ped|s)? down|terminat|depart|will leave|separat|not stand for)", re.I)

# Treasury and stress language in annual reports (counts per filing). Fixed here, before any use.
PHRASES = {
    "going_concern": r"substantial doubt[^.]{0,80}going concern",
    "covenant_breach": r"(not in compliance|non-?compliance|breach(ed)?|violat\w*|default)[^.]{0,60}covenant|covenant[^.]{0,60}(not in compliance|breach|violat|default)",
    "covenant_waiver": r"waiver[^.]{0,60}covenant|covenant[^.]{0,60}waiv|amend\w*[^.]{0,40}covenant",
    "revolver_draw": r"(borrow\w*|drew|draw\w*)[^.]{0,60}(revolving credit|revolver|credit facility|line of credit)",
    "refinancing": r"refinanc\w*",
    "maturity": r"\bmatur\w*",
    "liquidity": r"\bliquidity\b",
    "supplier_finance": r"supply chain financ\w*|supplier financ\w*|reverse factoring|structured payables",
    "factoring": r"factoring|sale of (trade )?receivables|receivables? (securiti[sz]ation|purchase facility)",
    "rating_downgrade": r"(downgrad\w*)[^.]{0,60}(rating|moody|s&p|fitch)|(rating|moody|s&p|fitch)[^.]{0,60}downgrad\w*",
    "material_weakness": r"material weakness",
    "restatement": r"\brestat(e|ed|ement)\b",
    "dividend_cut": r"(suspend\w*|eliminat\w*|reduc\w*|cut)[^.]{0,30}dividend",
}
PRX = {k: re.compile(v, re.I) for k, v in PHRASES.items()}


def save():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "filing_events.md"), "w").write("\n".join(L) + "\n")


def eightk_rows(df):
    rows = []
    for acc, date, filer, text in zip(df["metadata_accession-number"], df["metadata_filing-date"], df["metadata_filer"], df["text"]):
        m = re.search(r'"cik"\s*:\s*"?(\d+)', str(filer))
        cik = int(m.group(1)) if m else int(str(acc)[:10]) if str(acc)[:10].isdigit() else -1
        t = str(text)[:200_000]
        items = sorted({f"{a}.{b}" for a, b in ITEM_RX.findall(t[:60_000])} & set(ITEMS))
        cfo = False
        if "5.02" in items:
            for mm in CFO_RX.finditer(t[:60_000]):
                if LEAVE_RX.search(t[max(0, mm.start() - 300): mm.end() + 300]):
                    cfo = True
                    break
        rows.append((cik, str(date), str(acc), ";".join(items), cfo))
    return rows


def part_a(budget):
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    files = sorted(s.rfilename for s in HfApi().dataset_info("kapilrao/SEC-EDGAR").siblings if s.rfilename.startswith("8-K/") and s.rfilename.endswith(".parquet"))
    t0, rows, done = time.time(), [], 0
    for f in files:
        if time.time() - t0 > budget:
            break
        p = hf_hub_download("kapilrao/SEC-EDGAR", f, repo_type="dataset")
        pf = pq.ParquetFile(p)
        cols = [c for c in ("metadata_accession-number", "metadata_filing-date", "metadata_filer", "text") if c in pf.schema_arrow.names]
        for b in pf.iter_batches(batch_size=2000, columns=cols):
            rows += eightk_rows(b.to_pandas())
        os.remove(p)
        done += 1
    E = pd.DataFrame(rows, columns=["cik", "filed", "accession", "items", "cfo_leaving"]).drop_duplicates("accession")
    E["filed"] = pd.to_datetime(E.filed, format="%Y%m%d", errors="coerce")
    E = E.dropna(subset=["filed"]).sort_values(["cik", "filed"])
    E.to_csv(os.path.join(DATA, "events_8k.csv.gz"), index=False)
    L.extend([f"### A. 8-K items ({done} of {len(files)} files read in {(time.time()-t0)/60:.0f} minutes)", "",
              f"{len(E):,} 8-Ks from {E.cik.nunique():,} companies, {E.filed.min().date() if len(E) else '-'} to {E.filed.max().date() if len(E) else '-'}.", "",
              "| Item | Meaning | Filings |", "|---|---|---|"])
    names = {"1.01": "material agreement entered", "1.02": "material agreement ended", "1.03": "bankruptcy", "2.02": "results", "2.03": "new debt or obligation",
             "2.04": "event accelerating a debt", "2.05": "exit or restructuring costs", "2.06": "impairment", "3.01": "delisting notice", "3.02": "unregistered share sale",
             "4.01": "auditor change", "4.02": "past accounts no longer reliable", "5.02": "director or officer change", "8.01": "other events"}
    for it in ITEMS:
        L.append(f"| {it} | {names[it]} | {E['items'].str.contains(re.escape(it)).sum():,} |")
    L.append(f"| 5.02 with a finance chief leaving | | {int(E.cfo_leaving.sum()):,} |")
    L.append("Filings by year: " + "  ".join(f"{y}:{n:,}" for y, n in E.groupby(E.filed.dt.year).size().items()))
    L.append("")
    save()


def tenk_counts(rec):
    out = {"cik": rec.get("cik"), "year": rec.get("year"), "filename": rec.get("filename")}
    for sec in ("section_7", "section_1A"):
        t = rec.get(sec) or ""
        out[f"{sec}_chars"] = len(t)
        for k, rx in PRX.items():
            out[f"{sec[8:]}_{k}"] = len(rx.findall(t)) if t else 0
    return out


def part_b(budget):
    from huggingface_hub import HfApi, hf_hub_download
    files = sorted(s.rfilename for s in HfApi().dataset_info("eloukas/edgar-corpus").siblings if s.rfilename.endswith(".jsonl"))
    t0, rows, done = time.time(), [], 0
    for f in files:
        if time.time() - t0 > budget:
            break
        p = hf_hub_download("eloukas/edgar-corpus", f, repo_type="dataset")
        with open(p, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    rows.append(tenk_counts(json.loads(line)))
                except Exception:  # noqa: BLE001
                    continue
        os.remove(p)
        done += 1
    T = pd.DataFrame(rows).drop_duplicates("filename")
    T.to_csv(os.path.join(DATA, "tenk_language.csv.gz"), index=False)
    L.extend([f"### B. Annual-report language ({done} of {len(files)} files read in {(time.time()-t0)/60:.0f} minutes)", "",
              f"{len(T):,} annual reports from {T.cik.nunique():,} companies, {T.year.min()} to {T.year.max()}. Section 7 present in {(T.section_7_chars > 500).mean()*100:.0f}%, section 1A in {(T.section_1A_chars > 500).mean()*100:.0f}%.", "",
              "| Phrase | Share of reports with it (section 7) | Share (section 1A) |", "|---|---|---|"])
    for k in PHRASES:
        L.append(f"| {k} | {(T[f'7_{k}'] > 0).mean()*100:.1f}% | {(T[f'1A_{k}'] > 0).mean()*100:.1f}% |")
    L.append("Reports by year: " + "  ".join(f"{y}:{n:,}" for y, n in T.groupby("year").size().items()))
    save()


def main():
    os.makedirs(DATA, exist_ok=True)
    L.extend(["## Filing event tables (data preparation, no test)", ""])
    for part in (part_a, part_b):
        try:
            part(100 * 60)
        except Exception as e:  # noqa: BLE001
            L.append(f"{part.__name__} stopped: {type(e).__name__}: {str(e)[:200]}")
        save()
    print("\n".join(L))


if __name__ == "__main__":
    try:
        main()
    finally:
        save()
