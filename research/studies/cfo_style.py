"""PREREG44: CFO style vs genuine concern in MD&A wording, and whether deviations from a CFO's own norm leak trouble.
    python research/studies/cfo_style.py build     # MD&A features and CFO names from 10-K text (PleIAs/SEC)
    python research/studies/cfo_style.py analyse   # movers (style transfer, phrase transport) and leaks
"""
import math
import os
import re
import shutil
import sys
import zlib

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT = os.path.join(HERE, "out")
DATA = os.path.join(HERE, "data", "cfo")
os.makedirs(DATA, exist_ok=True)
YEARS = range(1997, 2025)
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


# ------------------------------------------------------------------ extraction
H7 = re.compile(r"item\s*7\s*[\.\:\-–—]?\s*management.{0,3}s?\s+discussion", re.I)
H7B = re.compile(r"management.{0,3}s?\s+discussion\s+and\s+analysis", re.I)
END = re.compile(r"item\s*(?:7a|8)\s*[\.\:\-–—]?\s", re.I)
SIG = re.compile(r"/s/\s*([A-Z][A-Za-z\.'\-]+(?:\s+[A-Z][A-Za-z\.'\-]*\.?){1,3})")
CFO_T = re.compile(r"(?:Chief|Principal)\s+Financial\s+Officer", re.I)
SUFFIX = {"jr", "sr", "ii", "iii", "iv", "cpa", "phd", "esq", "mba"}
STOP_NAME = {"chief", "principal", "president", "executive", "vice", "director", "officer", "chairman", "senior", "financial", "treasurer", "controller", "secretary", "and", "by"}


def mdna(text):
    best = ""
    for rx in (H7, H7B):
        for m in rx.finditer(text):
            e = END.search(text, m.end() + 500)
            seg = text[m.end(): e.start() if e else m.end() + 300000]
            if len(seg) > len(best):
                best = seg
        if len(best) > 2000:
            break
    return best[:400000] if len(best) > 2000 else ""


def cfo_name(text):
    tail = text[int(len(text) * 0.75):]
    for m in SIG.finditer(tail):
        after = tail[m.end(): m.end() + 200]
        nxt = after.find("/s/")
        win = after if nxt < 0 else after[:nxt]
        if not CFO_T.search(win):
            continue
        toks = [t.strip(".,").lower() for t in m.group(1).split()]
        toks = [t for t in toks if t and t not in SUFFIX]
        toks = [t for t in toks if t not in STOP_NAME] if len(toks) > 2 else toks
        if len(toks) < 2 or any(t in STOP_NAME for t in toks[:2]):
            continue
        first, last = toks[0], toks[-1]
        mi = toks[1][0] if len(toks) > 2 else ""
        if len(first) < 2 or len(last) < 2:
            continue
        return f"{first} {last}", mi, m.group(1)
    return None, None, None


P = {k: re.compile(v) for k, v in {
    "unc": r"\b(?:may|might|could|possibly|possible|uncertain\w*|approximately|believes?|believed|anticipat\w*|depend\w*|assum\w*|appears?|unclear|unknown)\b",
    "first": r"\b(?:we|our|us|ours)\b",
    "passive": r"\b(?:is|are|was|were|been|being|be)\s+(?:\w+ly\s+)?\w+ed\b",
    "neg": r"\b(?:declin\w*|decreas\w*|loss|losses|advers\w*|difficult\w*|weak\w*|unfavorabl\w*|challeng\w*|deteriorat\w*|negative\w*|lower|reduc\w*|shortfall\w*|delay\w*)\b",
    "pos": r"\b(?:strong\w*|improv\w*|increas\w*|record|growth|favorabl\w*|gains?|higher|exceed\w*|success\w*|benefit\w*|robust)\b",
    "covenant": r"\bcovenant\w*",
    "refinance": r"\brefinanc\w*",
    "revolver": r"\b(?:revolv\w*|credit facilit\w*|line of credit)\b",
    "liquidity": r"\bliquidity\b",
    "going_concern": r"\b(?:going concern|substantial doubt)\b",
    "impairment": r"\bimpairment\w*",
    "restructuring": r"\brestructur\w*",
    "material_weakness": r"\bmaterial weakness\w*",
    "no_assurance": r"\b(?:no assurance|cannot assure|can be no assurance)\b",
    "supplier_finance": r"\b(?:supplier financ\w*|supply chain financ\w*|factoring|sales? of receivables|receivables? securiti\w*)\b",
    "downgrade": r"\b(?:downgrad\w*|credit ratings?)\b",
}.items()}
FUNC = ["the", "of", "and", "to", "in", "a", "for", "that", "is", "on", "as", "by", "with", "which", "from", "this", "be", "are", "at", "or"]
WORD = re.compile(r"[a-z][a-z'\-]*")
SENT = re.compile(r"[.!?](?:\s|$)")
STYLE = ["wps", "wlen", "passive_ps", "unc", "first", "num_p100"] + [f"fw_{w}" for w in FUNC]
CONCERN = ["covenant", "refinance", "revolver", "liquidity", "going_concern", "impairment", "restructuring", "material_weakness",
           "no_assurance", "supplier_finance", "downgrade", "tone_negpos"]
INDEX_ITEMS = ["covenant", "refinance", "going_concern", "impairment", "restructuring", "material_weakness", "no_assurance", "tone_negpos"]


def features(m):
    low = m.lower()
    words = WORD.findall(low)
    n = len(words)
    if n < 500:
        return None
    sents = max(len(SENT.findall(m)), 1)
    f = {"words": n, "wps": n / sents, "wlen": sum(len(w) for w in words) / n,
         "num_p100": len(re.findall(r"\b\d[\d,\.]*\b", m)) / n * 100}
    c = {k: len(rx.findall(low)) for k, rx in P.items()}
    f["passive_ps"] = c["passive"] / sents
    for k in ("unc", "first") + tuple(CONCERN[:-1]):
        f[k] = c[k] / n * 1e4
    f["tone_negpos"] = (c["neg"] - c["pos"]) / n * 1e4
    from collections import Counter
    cnt = Counter(words)
    for w in FUNC:
        f[f"fw_{w}"] = cnt[w] / n * 1e4
    return f


def pleias_year(y, tmp):
    from huggingface_hub import hf_hub_download
    return hf_hub_download("PleIAs/SEC", f"{y}.parquet", repo_type="dataset", local_dir=tmp)


def build():
    import pyarrow.parquet as pq
    rows, samples = [], []
    tmp = os.path.join(DATA, "_tmp")
    for y in YEARS:
        try:
            p = pleias_year(y, tmp)
        except Exception as e:  # noqa: BLE001
            note(f"{y}: download failed {e}")
            continue
        n = nm = nc = 0
        for b in pq.ParquetFile(p).iter_batches(batch_size=200, columns=["cik", "year", "text"]):
            for cik, yr, text in zip(*[b.column(i).to_pylist() for i in range(3)]):
                n += 1
                if not text:
                    continue
                try:
                    cik = int(cik)
                except (TypeError, ValueError):
                    continue
                key, mi, raw = cfo_name(text)
                md = mdna(text)
                f = features(md) if md else None
                if f is None and key is None:
                    continue
                nm += f is not None
                nc += key is not None
                r = {"cik": cik, "year": int(yr), "cfo_key": key, "cfo_mi": mi, "cfo_raw": raw}
                if f:
                    r.update(f)
                rows.append(r)
                if key and len(samples) < 400 and np.random.random() < 0.01:
                    samples.append(f"{y} {cik}: {raw} -> {key} ({mi})")
        shutil.rmtree(tmp, ignore_errors=True)
        note(f"{y}: {n:,} 10-Ks; MD&A found {nm:,}; CFO name found {nc:,}")
    D = pd.DataFrame(rows)
    D.to_csv(os.path.join(DATA, "filings_features.csv.gz"), index=False)
    rep = ["# PREREG44 build — MD&A features and CFO names", "", *[f"- {x}" for x in LOG], "",
           f"Rows: {len(D):,}; with MD&A features: {D['words'].notna().sum():,}; with CFO name: {D['cfo_key'].notna().sum():,}; distinct CFO name keys: {D['cfo_key'].nunique():,}", "",
           "## Random sample of extracted names (for checking)", ""] + [f"- {s}" for s in samples[:40]]
    open(os.path.join(OUT, "cfo_build.md"), "w").write("\n".join(rep))
    print("\n".join(rep))


# ------------------------------------------------------------------ analysis
def adjust(D, cols):
    sic = pd.read_csv(os.path.join(HERE, "data", "supplier", "sic.csv.gz"), index_col=0)["sic"]
    D["sic2"] = (pd.to_numeric(D["cik"].map(sic), errors="coerce") // 100).fillna(-1).astype(int)
    for c in cols:
        D[c + "_a"] = D[c] - D.groupby(["sic2", "year"])[c].transform("median")
    z = []
    for c in INDEX_ITEMS:
        s = D[c + "_a"]
        z.append((s - s.mean()) / s.std())
    D["concern_index_a"] = pd.concat(z, axis=1).mean(axis=1)
    return D


def movers(D):
    d = D.dropna(subset=["cfo_key"])
    amb = d.groupby(["cfo_key", "year"])["cik"].nunique()
    amb = set(k for (k, y), v in amb.items() if v > 1)
    d = d[~d.cfo_key.isin(amb)]
    note(f"Name keys dropped as ambiguous (two firms in one year): {len(amb):,}")
    sp = d.groupby(["cfo_key", "cik"]).agg(y0=("year", "min"), y1=("year", "max"), mi=("cfo_mi", lambda s: "".join(sorted(set(x for x in s if isinstance(x, str) and x))))).reset_index()
    M = []
    for key, g in sp.groupby("cfo_key"):
        g = g.sort_values("y0")
        rows = g.to_dict("records")
        for a, b in zip(rows, rows[1:]):
            gap = b["y0"] - a["y1"]
            if a["cik"] == b["cik"] or not (1 <= gap <= 2):
                continue
            if a["mi"] and b["mi"] and a["mi"] != b["mi"]:
                continue
            M.append(dict(key=key, A=a["cik"], a0=a["y0"], a1=a["y1"], B=b["cik"], yb=b["y0"]))
    return pd.DataFrame(M), d


def test_a(D, M, feats, draws=500, seed=0):
    rng = np.random.default_rng(seed)
    V = D.dropna(subset=["words"]).set_index(["cik", "year"])
    keyed = D.set_index(["cik", "year"])["cfo_key"]
    sic2 = D.groupby("cik")["sic2"].first()
    by_sic = D.dropna(subset=["words"]).groupby("sic2")["cik"].apply(lambda s: np.array(sorted(set(s))))
    years_of = D.dropna(subset=["words"]).groupby("cik")["year"].apply(set)

    cache = {}

    def fmean(c, ys, cols):
        k = (c, tuple(ys))
        if k not in cache:
            idx = [(c, y) for y in ys if (c, y) in V.index]
            cache[k] = V.loc[idx, cols].mean() if idx else None
        return cache[k]

    rows, cand = [], []
    for _, m in M.iterrows():
        pre = [y for y in (m.yb - 2, m.yb - 1) if (m.B, y) in V.index and keyed.get((m.B, y)) != m.key]
        post = [y for y in (m.yb, m.yb + 1) if (m.B, y) in V.index and keyed.get((m.B, y)) == m.key]
        ay = list(range(int(m.a0), int(m.a1) + 1))
        a_ = fmean(m.A, ay, feats)
        b0, b1 = fmean(m.B, pre, feats), fmean(m.B, post, feats)
        if a_ is None or b0 is None or b1 is None or a_.isna().all():
            continue
        pool = by_sic.get(sic2.get(m.A, -1), np.array([]))
        pool = [c for c in pool if c not in (m.A, m.B) and years_of.get(c, set()) & set(ay)]
        if len(pool) < 3:
            continue
        rows.append(dict(key=m.key, A=m.A, B=m.B, ay=ay, pre=pre, post=post, a=a_, b0=b0, b1=b1))
        cand.append(pool)
    note(f"Movers usable for test A: {len(rows)}")
    res = []
    dB = pd.DataFrame([r["b1"] - r["b0"] for r in rows])
    G = pd.DataFrame([r["a"] - r["b0"] for r in rows])
    pick = [[rng.choice(c) for c in cand] for _ in range(draws)]
    pmeans = {}
    for k in range(draws):
        pm = []
        for r, pc in zip(rows, pick[k]):
            v = fmean(pc, r["ay"], feats)
            pm.append((v if v is not None else pd.Series(np.nan, index=feats)) - r["b0"])
        pmeans[k] = pd.DataFrame(pm)
    for f in feats:
        y, x = dB[f].values, G[f].values
        ok = ~np.isnan(x) & ~np.isnan(y)
        if ok.sum() < 30:
            continue
        lam = np.polyfit(x[ok], y[ok], 1)[0]
        se = np.std(y[ok] - np.polyval(np.polyfit(x[ok], y[ok], 1), x[ok])) / (np.std(x[ok]) * math.sqrt(ok.sum()))
        lp = []
        for k in range(draws):
            xp = pmeans[k][f].values
            o2 = ok & ~np.isnan(xp)
            if o2.sum() > 30:
                lp.append(np.polyfit(xp[o2], y[o2], 1)[0])
        lp = np.array(lp)
        res.append(dict(feature=f, group="style" if f in STYLE else ("concern" if f in CONCERN or f == "concern_index" else "other"),
                        n=int(ok.sum()), lam=lam, lam_se=se, placebo=lp.mean(), share=lam - lp.mean(), p=(lp >= lam).mean()))
    return pd.DataFrame(res), rows, (pick[0] if pick else [])


def shingles(text, k=5):
    w = WORD.findall(text.lower())
    return {zlib.crc32(" ".join(w[i:i + k]).encode()) for i in range(len(w) - k + 1)}


def phrase_transport(rows, placebo_pick):
    import pyarrow.parquet as pq
    need = {}
    for r, pc in zip(rows, placebo_pick):
        for c, ys in ((r["A"], r["ay"]), (r["B"], r["pre"] + r["post"]), (pc, r["ay"])):
            for y in ys:
                need.setdefault(y, set()).add(c)
    store = {}
    tmp = os.path.join(DATA, "_tmp")
    for y in sorted(need):
        try:
            p = pleias_year(y, tmp)
        except Exception as e:  # noqa: BLE001
            note(f"phrase pass {y} failed: {e}")
            continue
        for b in pq.ParquetFile(p).iter_batches(batch_size=200, columns=["cik", "text"]):
            for cik, text in zip(b.column(0).to_pylist(), b.column(1).to_pylist()):
                try:
                    cik = int(cik)
                except (TypeError, ValueError):
                    continue
                if cik in need[y] and text:
                    md = mdna(text)
                    if md:
                        store[(cik, y)] = shingles(md)
        shutil.rmtree(tmp, ignore_errors=True)
    out = []
    for r, pc in zip(rows, placebo_pick):
        u = lambda c, ys: set().union(*[store[(c, y)] for y in ys if (c, y) in store]) if any((c, y) in store for y in ys) else None
        A, B0, B1, Pp = u(r["A"], r["ay"]), u(r["B"], r["pre"]), u(r["B"], r["post"]), u(pc, r["ay"])
        if None in (A, B0, B1, Pp):
            continue
        dA, dP = A - B0, Pp - B0
        if len(dA) < 200 or len(dP) < 200:
            continue
        out.append((len(dA & B1) / len(dA), len(dP & B1) / len(dP)))
    return np.array(out)


def test_b(D):
    import statsmodels.api as sm
    from sklearn.metrics import roc_auc_score
    ev = pd.read_csv(os.path.join(HERE, "data", "events_8k.csv.gz"), usecols=["cik", "filed", "items"], dtype=str)
    ev["year"] = pd.to_datetime(ev["filed"], errors="coerce").dt.year
    ev["cik"] = pd.to_numeric(ev["cik"], errors="coerce")
    items = ["1.03", "2.04", "2.05", "2.06", "3.01", "4.02"]
    for it in items:
        ev[it] = ev["items"].fillna("").str.contains(rf"\b{re.escape(it)}\b")
    E = ev.groupby(["cik", "year"])[items].any()
    E["bad"] = E[items].any(axis=1)
    d = D.dropna(subset=["words"]).sort_values("year").copy()
    feats = ["concern_index"] + ["unc", "wps", "passive_ps", "wlen", "first"]
    for f in feats:
        a = d[f + "_a"]
        d[f + "_L"] = a
        d[f + "_F"] = a - d.groupby("cik")[f + "_a"].transform(lambda s: s.expanding().mean().shift(1))
        k = d.dropna(subset=["cfo_key"])
        prior = k.groupby("cfo_key")[f + "_a"].transform(lambda s: s.expanding().mean().shift(1))
        cntp = k.groupby("cfo_key")[f + "_a"].transform(lambda s: s.expanding().count().shift(1))
        d.loc[k.index, f + "_D"] = (k[f + "_a"] - prior).where(cntp >= 2)
    d["y1"] = d["year"] + 1
    d = d.merge(E.reset_index().rename(columns={"year": "y1"}), on=["cik", "y1"], how="left")
    for c in items + ["bad"]:
        d[c] = d[c].fillna(False).astype(bool)
    d = d[(d.year >= 2004) & (d.year <= 2023)]
    specs = {"(i) concern level": ["concern_index_L"],
             "(ii) + firm change": ["concern_index_L", "concern_index_F"],
             "(iii) + CFO-norm deviation (concern)": ["concern_index_L", "concern_index_F", "concern_index_D"],
             "(iv) + CFO-norm deviation (style)": ["concern_index_L", "concern_index_F", "concern_index_D"] + [f + "_D" for f in feats[1:]]}
    allc = sorted(set(sum(specs.values(), [])))
    S = d.dropna(subset=allc).copy()
    tr, te = S[S.year <= 2013], S[S.year >= 2014]
    mu, sd = tr[allc].mean(), tr[allc].std()
    Z = lambda X: (X[allc] - mu) / sd
    out, coefs = {}, {}
    for outcome in ["bad"] + items:
        for name, cols in specs.items():
            Xtr = pd.concat([Z(tr)[cols], pd.get_dummies(tr["year"], prefix="y", drop_first=True, dtype=float)], axis=1)
            try:
                m = sm.Logit(tr[outcome].astype(float), sm.add_constant(Xtr)).fit(disp=0, maxiter=200)
            except Exception:  # noqa: BLE001
                continue
            lin = Z(te)[cols].values @ m.params[cols].values
            aucs = []
            for y, g in te.assign(lin=lin).groupby("year"):
                if g[outcome].nunique() == 2:
                    aucs.append(roc_auc_score(g[outcome], g["lin"]))
            out[(outcome, name)] = np.mean(aucs) if aucs else np.nan
            if outcome == "bad":
                Xte = pd.concat([Z(te)[cols], pd.get_dummies(te["year"], prefix="y", drop_first=True, dtype=float)], axis=1)
                try:
                    m2 = sm.Logit(te[outcome].astype(float), sm.add_constant(Xte)).fit(disp=0, maxiter=200)
                    coefs[name] = (m.params[cols], m.tvalues[cols], m2.params[cols], m2.tvalues[cols])
                except Exception:  # noqa: BLE001
                    pass
    return out, coefs, len(tr), len(te), tr["bad"].mean(), te["bad"].mean()


MONTHS = {"january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december",
          "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec"}
DROP = STOP_NAME | MONTHS | SUFFIX | {"evp", "svp", "cfo", "ceo", "coo", "date", "dated", "group", "corporate", "assistant", "acting", "interim", "global", "general", "partner", "manager", "member", "the"}


def rekey(raw):
    """Amendment 1: first name, optional initials, then the next full word as surname; stop there."""
    if not isinstance(raw, str):
        return None, None
    toks = [t.strip(".,;:'").lower() for t in raw.split()]
    toks = [t for t in toks if t and t not in DROP and not any(ch.isdigit() for ch in t)]
    if len(toks) < 2:
        return None, None
    first, mi, last = toks[0], "", None
    for t in toks[1:]:
        if len(t) == 1:
            mi = mi or t
            continue
        if t == first:
            break
        last = t
        break
    if not last or len(first) < 2:
        return None, None
    return f"{first} {last}", mi


def analyse():
    D = pd.read_csv(os.path.join(DATA, "filings_features.csv.gz"))
    kk = D["cfo_raw"].map(rekey)
    D["cfo_key"], D["cfo_mi"] = kk.map(lambda x: x[0]), kk.map(lambda x: x[1])
    D = D.sort_values("words", ascending=False).drop_duplicates(["cik", "year"])
    cols = STYLE + CONCERN
    D = adjust(D, cols)
    D["concern_index"] = D["concern_index_a"]
    note(f"Filings with MD&A: {D['words'].notna().sum():,}; with CFO name: {D['cfo_key'].notna().sum():,}")
    M, _ = movers(D)
    note(f"CFO moves between firms (gap 1-2 years): {len(M):,}")
    feats_a = [c + "_a" for c in cols] + ["concern_index_a"]
    Da = D.copy()
    for c in cols + ["concern_index"]:
        Da[c] = D[c + "_a"] if c != "concern_index" else D["concern_index_a"]
    A, rows, ppick = test_a(Da, M, cols + ["concern_index"])
    A.to_csv(os.path.join(OUT, "cfo_style_transfer.csv"), index=False)
    pt = phrase_transport(rows, ppick) if rows else np.zeros((0, 2))
    B, coefs, ntr, nte, btr, bte = test_b(D)

    f2 = lambda v: "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.3f}"
    L = ["# PREREG44 — CFO style vs genuine concern, and leaks", "", *[f"- {x}" for x in LOG], "",
         "## Test A — what moves with the CFO (style transfer, adjusted for industry-year)", "",
         "λ = how far firm B's wording moves towards the CFO's old firm A after arrival (0 none, 1 fully). Placebo = a random firm in A's industry instead of A (500 draws).", "",
         "| Feature | Group | Movers | λ | Placebo λ | Style share | p |", "|---|---|---|---|---|---|---|"]
    for _, r in A.sort_values(["group", "share"], ascending=[True, False]).iterrows():
        L.append(f"| {r.feature} | {r.group} | {r.n} | {r.lam:.3f} | {r.placebo:.3f} | {r.share:+.3f} | {r.p:.3f} |")
    if len(A):
        g = A.groupby("group")["share"].agg(["mean", "median", "count"])
        L += ["", "Mean style share by group: " + "; ".join(f"{k} {v['mean']:+.3f} (median {v['median']:+.3f}, {int(v['count'])} features)" for k, v in g.iterrows()),
              f"Features passing (share > 0, p < 0.05): style {int(((A.group == 'style') & (A.share > 0) & (A.p < 0.05)).sum())}/{int((A.group == 'style').sum())}; concern {int(((A.group == 'concern') & (A.share > 0) & (A.p < 0.05)).sum())}/{int((A.group == 'concern').sum())}"]
    if len(pt):
        dlt = pt[:, 0] - pt[:, 1]
        t = dlt.mean() / (dlt.std(ddof=1) / math.sqrt(len(dlt)))
        L += ["", "## Phrase transport", "",
              f"Share of the old firm's distinctive 5-word phrases appearing at the new firm after the CFO arrives: {pt[:, 0].mean():.2%}; same for a random same-industry firm: {pt[:, 1].mean():.2%}. Difference {dlt.mean():+.2%} (paired t {t:.2f}, {len(dlt)} movers)."]
    L += ["", "## Test B — do departures from a CFO's own norm leak trouble? (adverse 8-K next year)", "",
          f"Training filings 2004-2013: {ntr:,} (adverse-event rate {btr:.1%}); test 2014-2023: {nte:,} ({bte:.1%}). AUC = mean within-year out-of-sample AUC.", "",
          "| Outcome | (i) level | (ii) + firm change | (iii) + CFO-norm concern | (iv) + CFO-norm style |", "|---|---|---|---|---|"]
    for oc in ["bad", "1.03", "2.04", "2.05", "2.06", "3.01", "4.02"]:
        L.append(f"| {oc} | " + " | ".join(f2(B.get((oc, n))) for n in ["(i) concern level", "(ii) + firm change", "(iii) + CFO-norm deviation (concern)", "(iv) + CFO-norm deviation (style)"]) + " |")
    if "(iv) + CFO-norm deviation (style)" in coefs:
        p1, t1, p2, t2 = coefs["(iv) + CFO-norm deviation (style)"]
        L += ["", "Coefficients, full model (iv), standardised (train | refit on test):", ""]
        for c in p1.index:
            L.append(f"- {c}: {p1[c]:+.3f} (t {t1[c]:.1f}) | {p2[c]:+.3f} (t {t2[c]:.1f})")
    g_iii = (B.get(("bad", "(iii) + CFO-norm deviation (concern)"), np.nan) - B.get(("bad", "(ii) + firm change"), np.nan))
    g_iv = (B.get(("bad", "(iv) + CFO-norm deviation (style)"), np.nan) - B.get(("bad", "(iii) + CFO-norm deviation (concern)"), np.nan))
    stable = []
    if "(iv) + CFO-norm deviation (style)" in coefs:
        p1, t1, p2, t2 = coefs["(iv) + CFO-norm deviation (style)"]
        stable = [c for c in p1.index if c.endswith("_D") and np.sign(p1[c]) == np.sign(p2[c]) and abs(t2[c]) >= 2]
    L += ["", "## Reading", "",
          f"- AUC gain from CFO-norm concern deviation: {f2(g_iii)}; from CFO-norm style deviations: {f2(g_iv)}",
          f"- Deviation terms stable in sign with |t| ≥ 2 on the test refit: {', '.join(stable) if stable else 'none'}",
          f"- Leak (pre-registered: gain ≥ 0.01 and a stable deviation term): {'YES' if ((g_iii >= 0.01 or g_iv >= 0.01) and stable) else 'NO'}"]
    open(os.path.join(OUT, "cfo_style.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    {"build": build, "analyse": analyse}[sys.argv[1] if len(sys.argv) > 1 else "build"]()
