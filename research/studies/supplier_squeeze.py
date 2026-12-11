"""PREREG40: customers stretching payables -> short their dependent suppliers.
    python research/studies/supplier_squeeze.py build     # links, fundamentals, tickers (gate 1)
    python research/studies/supplier_squeeze.py prices    # Yahoo daily closes for linked companies
    python research/studies/supplier_squeeze.py analyse   # gates 2 and 3
"""
import io
import os
import re
import shutil
import sys
import zipfile

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT = os.path.join(HERE, "out")
DATA = os.path.join(HERE, "data", "supplier")
sys.path.insert(0, CODE)
os.makedirs(DATA, exist_ok=True)
ZL = "ZipLime/company-fundamentals"
SCREEN_END, HOLD_START = "2018-12-31", "2019-01-01"
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


# ----------------------------------------------------------------------------- names
LEGAL = {"inc", "incorporated", "corp", "corporation", "co", "company", "ltd", "limited", "llc", "lp", "llp", "plc", "sa", "nv", "ag",
         "se", "the", "de", "del", "na", "bv", "spa", "ab", "asa", "oyj", "kk", "com"}
SOFT = {"holdings", "holding", "group", "companies", "cos", "stores", "international", "intl", "worldwide", "enterprises"}
COMMON = {"general", "united", "american", "national", "first", "federal", "global", "new", "energy", "data", "systems", "services",
          "international", "royal", "southern", "northern", "western", "eastern", "pacific", "atlantic", "central", "standard",
          "capital", "financial", "trust", "bank", "community", "union", "public", "state", "government", "customer", "customers",
          "company", "total", "net", "sales", "revenue", "revenues", "one", "two", "three", "during", "fiscal", "our", "we",
          "service", "services", "city", "atlas", "summit", "pioneer", "liberty", "frontier", "patriot", "eagle", "phoenix", "apex",
          "premier", "advance", "alliance", "access", "select", "progress", "fidelity", "guardian", "heritage", "landmark", "legacy",
          "ventas", "genesis", "olympic", "titan", "vector", "matrix", "unity", "vista", "horizon", "keystone", "sterling",
          "alabama", "alaska", "arizona", "arkansas", "california", "colorado", "connecticut", "delaware", "florida", "georgia",
          "hawaii", "idaho", "illinois", "indiana", "iowa", "kansas", "kentucky", "louisiana", "maine", "maryland", "massachusetts",
          "michigan", "minnesota", "mississippi", "missouri", "montana", "nebraska", "nevada", "new hampshire", "new jersey",
          "new mexico", "new york", "north carolina", "north dakota", "ohio", "oklahoma", "oregon", "pennsylvania", "rhode island",
          "south carolina", "south dakota", "tennessee", "texas", "utah", "vermont", "virginia", "washington", "west virginia",
          "wisconsin", "wyoming", "america", "canada", "china", "japan", "europe", "asia", "chicago", "boston", "houston", "dallas",
          "atlanta", "denver", "seattle", "detroit", "pittsburgh", "cleveland", "philadelphia", "miami", "midwest", "southwest"}
CUE = re.compile(r"\b(?:customers?|clients?|sales to|revenues? from|sold to|distributors?|retailers?|purchase[sd]?|buyers?)\b", re.I)
VERB = re.compile(r"\b(?:accounted|accounts|account|represented|represents|represent|comprised|comprises|constituted|constitutes|"
                  r"were|was|totaled|totalled|made up|amounted|generated|contributed|equal(?:ed|led)?)\b", re.I)
AGG = re.compile(r"\b(?:top|largest|ten|five|three|two|several)\s+(?:\w+\s+){0,2}customers\b[^.]{0,80}\b(?:combined|together|collectively|aggregate|in total)?", re.I)
EXCL = re.compile(r"\b(?:acquir\w*|acquisition|merger|subsidiar\w*|segments?|joint venture|excluded from|spin-?off|royalt\w*)\b", re.I)
TOPN = re.compile(r"\b(?:top|largest)\s+(?:\d+|two|three|four|five|six|seven|eight|nine|ten|twenty)\s+customers", re.I)
INNER = {"and", "of", "the", "&"}
NEG = re.compile(r"\b(?:no|none of|not|neither|nor)\b[^.]{0,50}\bcustomers?\b|\bcustomers?\b[^.]{0,40}\b(?:no|not|did not|does not)\b", re.I)
PCT = re.compile(r"(\d{1,2}(?:\.\d{1,2})?)\s?(?:%|percent)\s+(?:of\s+)(?:the\s+)?(?:our\s+|its\s+|the\s+company'?s\s+|company'?s\s+)?"
                 r"(?:total\s+|net\s+|consolidated\s+|gross\s+|annual\s+|product\s+)*(?:revenues?|sales)", re.I)
BOUND = re.compile(r"(?<!\bInc)(?<!\bCorp)(?<!\bCo)(?<!\bLtd)(?<!\bNo)(?<!\bU\.S)(?<!\b[A-Z])\.\s+(?=[A-Z(\"])")
TOK = re.compile(r"[A-Za-z0-9][A-Za-z0-9&'.\-]*")


def norm_tok(t):
    return re.sub(r"[^a-z0-9&]", "", t.lower()).replace("&", "")


def name_keys(name):
    name = re.sub(r"\.com\b", "", str(name), flags=re.I)
    toks = [norm_tok(t) for t in TOK.findall(name)]
    toks = [t for t in toks if t]
    while toks and toks[-1] in LEGAL:
        toks.pop()
    while toks and toks[0] == "the":
        toks.pop(0)
    keys = set()
    if toks:
        keys.add(" ".join(toks))
        t2 = list(toks)
        while len(t2) > 1 and (t2[-1] in SOFT or t2[-1] in LEGAL):
            t2.pop()
        keys.add(" ".join(t2))
    return keys


def build_dict(filers, big):
    """normalised name -> cik (largest company wins on clashes). Single-word keys only for big companies."""
    d, size = {}, {}
    for (cik, cur), names in filers.groupby(["cik", "current"])["company_name"]:
        for nm in set(names.dropna()):
            for k in name_keys(nm):
                single = " " not in k
                if single and (cik not in big or len(k) < 5 or k in COMMON or (not cur and len(k) < 6)):
                    continue
                if k in COMMON:
                    continue
                s = big.get(cik, 0)
                if k not in d or s > size[k]:
                    d[k], size[k] = cik, s
    return d


def extract(text, own_cik, D, maxn=6):
    """Major-customer disclosures in one 10-K: list of (customer_cik, share, snippet)."""
    out = []
    for m in PCT.finditer(text):
        lo = max(m.start() - 400, 0)
        cuts = [x.end() for x in BOUND.finditer(text, lo, m.start())]
        a = cuts[-1] if cuts else lo
        nb = BOUND.search(text, m.end(), m.end() + 150)
        b = nb.start() + 1 if nb else m.end() + 150
        w = text[a:b]
        if NEG.search(w) or TOPN.search(w) or EXCL.search(w):
            continue
        toks = [(t.group(), t.start()) for t in TOK.finditer(w)]
        nt = [norm_tok(t) for t, _ in toks]
        names, i = [], 0
        while i < len(toks):
            hit = None
            for n in range(min(maxn, len(toks) - i), 0, -1):
                seg = toks[i:i + n]
                if not seg[0][0][0].isupper() and not seg[0][0][0].isdigit():
                    continue
                if any(not (t[0].isupper() or t[0].isdigit() or norm_tok(t) in INNER) for t, _ in seg):
                    continue
                k = " ".join(x for x in nt[i:i + n] if x)
                # also try with trailing legal words dropped
                kk = k.split()
                while kk and kk[-1] in LEGAL:
                    kk.pop()
                for key in (k, " ".join(kk)):
                    if key in D and D[key] != own_cik:
                        hit = (D[key], toks[i][1], n)
                        break
                if hit:
                    break
            if hit:
                names.append(hit)
                i += hit[2]
            else:
                i += 1
        if not names:
            continue
        pcts = [(float(p.group(1)), p.start()) for p in re.finditer(r"(\d{1,2}(?:\.\d{1,2})?)\s?(?:%|percent)", w)
                if not re.search(r"(?:less than|under|below|fewer than|up to)\s*(?:approximately\s*)?$", w[max(0, p.start() - 30):p.start()], re.I)]
        if not pcts:
            continue
        # a reporting verb between the first customer name and the first percentage after it
        first = names[0][1]
        nxt = [p for p in pcts if p[1] > first]
        if not nxt or not VERB.search(w[first:nxt[0][1]]):
            continue
        uniq = list(dict.fromkeys(c for c, _, _ in names))
        if len(uniq) == 1:
            pos = names[0][1]
            after = [p for p in pcts if p[1] >= pos]
            share = (after[0] if after else min(pcts, key=lambda p: abs(p[1] - pos)))[0]
            out.append((uniq[0], share, w[:220].replace("\n", " ")))
        elif len(uniq) == len(pcts):
            for c, p in zip(uniq, pcts):
                out.append((c, p[0], w[:220].replace("\n", " ")))
    return [(c, s, w) for c, s, w in out if 10 <= s <= 100]


# ----------------------------------------------------------------------------- loaders
def hf_files(repo, prefix):
    from huggingface_hub import HfApi
    return sorted(s.rfilename for s in HfApi().dataset_info(repo).siblings if s.rfilename.startswith(prefix) and s.rfilename.endswith(".parquet"))


def hf_read(repo, files, columns, filt=None):
    from huggingface_hub import hf_hub_download
    import pyarrow.parquet as pq
    parts = []
    for f in files:
        p = hf_hub_download(repo, f, repo_type="dataset")
        names = pq.ParquetFile(p).schema_arrow.names
        t = pq.read_table(p, columns=[c for c in columns if c in names]).to_pandas()
        parts.append(filt(t) if filt else t)
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=columns)


def load_filings():
    cols = ["cik", "company_name", "former_name", "form", "filed_date", "accepted_at", "sic", "period_end", "fiscal_period"]
    f = hf_read(ZL, hf_files(ZL, "data/filings/"), cols)
    f["cik"] = pd.to_numeric(f["cik"], errors="coerce").astype("Int64")
    f["filed_date"] = pd.to_datetime(f["filed_date"], errors="coerce")
    f["accepted_at"] = pd.to_datetime(f["accepted_at"], errors="coerce", utc=True)
    return f.dropna(subset=["cik"])


def load_fund():
    cols = ["cik", "accession_number", "period_end", "quarters", "period_kind", "form", "filed_date", "accepted_at", "revenue",
            "cost_of_revenue", "gross_profit", "accounts_payable", "accounts_receivable", "total_assets"]
    files = [f for f in hf_files(ZL, "data/fundamentals_wide/") if int(re.search(r"period_year=(\d{4})", f).group(1)) >= 2007]
    q = hf_read(ZL, files, cols, filt=lambda t: t[(t["period_kind"] == "quarter")])
    q["cik"] = pd.to_numeric(q["cik"], errors="coerce").astype("Int64")
    for c in ("period_end", "filed_date"):
        q[c] = pd.to_datetime(q[c], errors="coerce")
    q["accepted_at"] = pd.to_datetime(q["accepted_at"], errors="coerce", utc=True)
    for c in ("revenue", "cost_of_revenue", "gross_profit", "accounts_payable", "accounts_receivable", "total_assets"):
        q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q.dropna(subset=["cik", "period_end", "accepted_at"]).sort_values("accepted_at")
    # as first reported: for each company and quarter, the first filing that carried the needed fields
    q["cogs"] = q["cost_of_revenue"].fillna(q["revenue"] - q["gross_profit"])
    ok_p = q.dropna(subset=["accounts_payable", "cogs"])
    ok_p = ok_p[ok_p["cogs"] > 0].drop_duplicates(["cik", "period_end"], keep="first")
    ok_r = q.dropna(subset=["accounts_receivable", "revenue"])
    ok_r = ok_r[ok_r["revenue"] > 0].drop_duplicates(["cik", "period_end"], keep="first")
    P = ok_p[["cik", "period_end", "accepted_at", "form", "accounts_payable", "cogs"]].rename(columns={"accepted_at": "acc_p", "form": "form_p"})
    R = ok_r[["cik", "period_end", "accepted_at", "accounts_receivable", "revenue"]].rename(columns={"accepted_at": "acc_r"})
    F = P.merge(R, on=["cik", "period_end"], how="outer")
    F["dpo"] = F["accounts_payable"] / F["cogs"] * 91
    F["dso"] = F["accounts_receivable"] / F["revenue"] * 91
    assets = q.groupby("cik")["total_assets"].max()
    return F, assets


def load_tickers():
    from huggingface_hub import HfApi, hf_hub_download
    out = []
    for repo in ("FinzData/sec-financial-statements", "shaw276/tallyfold-sec-xbrl-financials", "CyberMax-tools/tallyfold-sec-xbrl-financials"):
        try:
            for f in [s.rfilename for s in HfApi().dataset_info(repo).siblings if s.rfilename.endswith(".parquet")]:
                p = hf_hub_download(repo, f, repo_type="dataset")
                import pyarrow.parquet as pq
                names = pq.ParquetFile(p).schema_arrow.names
                if "ticker" in names and "cik" in names:
                    t = pq.read_table(p, columns=["cik", "ticker"]).to_pandas()
                    out.append(t)
        except Exception as e:  # noqa: BLE001
            note(f"Tickers from {repo} failed: {e}")
    T = pd.concat(out).dropna()
    T["cik"] = pd.to_numeric(T["cik"], errors="coerce").astype("Int64")
    T["ticker"] = T["ticker"].astype(str).str.upper().str.strip()
    T = T[T["ticker"].str.match(r"^[A-Z][A-Z0-9.\-]{0,6}$")]
    return T.dropna().drop_duplicates("cik")


# ----------------------------------------------------------------------------- stage: build
def build():
    note("Loading filings table")
    Fl = load_filings()
    filers = pd.concat([Fl[["cik", "company_name"]].assign(current=True),
                        Fl[["cik", "former_name"]].rename(columns={"former_name": "company_name"}).assign(current=False)]).dropna()
    filers = filers[filers["company_name"].astype(str).str.lower() != "nan"]
    sic = Fl.sort_values("filed_date").groupby("cik")["sic"].last()
    tenk = Fl[Fl["form"].isin(["10-K", "10-K405", "10-KT"])][["cik", "filed_date", "accepted_at"]]
    filings_out = Fl[["cik", "form", "filed_date", "accepted_at"]]
    filings_out.to_csv(os.path.join(DATA, "filings.csv.gz"), index=False)
    note(f"Filings: {len(Fl):,} from {Fl.cik.nunique():,} companies")
    note("Loading fundamentals")
    F, assets = load_fund()
    F.to_csv(os.path.join(DATA, "fund_q.csv.gz"), index=False)
    pd.DataFrame({"sic": sic}).to_csv(os.path.join(DATA, "sic.csv.gz"))
    note(f"Fundamentals: {len(F):,} company-quarters; with DPO {F.dpo.notna().sum():,}; with DSO {F.dso.notna().sum():,}")
    big = assets[assets >= 5e9].to_dict()
    D = build_dict(filers, big)
    note(f"Name dictionary: {len(D):,} keys")
    T = load_tickers()
    T.to_csv(os.path.join(DATA, "tickers.csv.gz"), index=False)
    note(f"Tickers: {len(T):,} companies")
    # links from 10-K text
    from huggingface_hub import hf_hub_download
    import pyarrow.parquet as pq
    rows = []
    tmp = os.path.join(DATA, "_tmp")
    for y in range(2009, 2025):
        try:
            p = hf_hub_download("PleIAs/SEC", f"{y}.parquet", repo_type="dataset", local_dir=tmp)
        except Exception as e:  # noqa: BLE001
            note(f"10-K text {y} failed: {e}")
            continue
        pf, n0, nd = pq.ParquetFile(p), len(rows), 0
        for b in pf.iter_batches(batch_size=200, columns=["cik", "year", "text"]):
            for cik, yr, text in zip(*[b.column(i).to_pylist() for i in range(3)]):
                nd += 1
                try:
                    own = int(cik)
                except (TypeError, ValueError):
                    continue
                if not text or "%" not in text and "percent" not in text:
                    continue
                for c, s, w in extract(text, own, D):
                    rows.append((own, int(yr), int(c), s, w))
        shutil.rmtree(tmp, ignore_errors=True)
        note(f"10-K text {y}: {nd:,} reports, {len(rows) - n0:,} customer mentions")
    L = pd.DataFrame(rows, columns=["supplier", "year", "customer", "share", "snippet"])
    L = L.groupby(["supplier", "year", "customer"], as_index=False).agg(share=("share", "median"), snippet=("snippet", "first"))
    # when each link became known: the supplier's 10-K filed in that year (latest one); otherwise 31 December (conservative)
    tenk["year"] = tenk["filed_date"].dt.year
    k = tenk.sort_values("filed_date").groupby(["cik", "year"])["filed_date"].first().rename("known").reset_index()
    L = L.merge(k.rename(columns={"cik": "supplier"}), on=["supplier", "year"], how="left")
    L["known_exact"] = L["known"].notna()
    L["known"] = L["known"].fillna(pd.to_datetime(L["year"].astype(str) + "-12-31"))
    L.to_csv(os.path.join(DATA, "links.csv.gz"), index=False)
    tick = set(T.cik.astype(int))
    rep = ["# PREREG40 gate 1 — customer-supplier links", "", *[f"- {x}" for x in LOG], "",
           f"- Links (supplier-year-customer, share ≥ 10%): {len(L):,}",
           f"- Suppliers: {L.supplier.nunique():,}; customers: {L.customer.nunique():,}",
           f"- Median disclosed share: {L.share.median():.0f}%",
           f"- Links with exact 10-K date: {L.known_exact.mean():.0%}",
           f"- Suppliers with a ticker: {np.mean([s in tick for s in L.supplier.unique()]):.0%}; customers with a ticker: {np.mean([c in tick for c in L.customer.unique()]):.0%}",
           "", "## Most-named customers", ""]
    names = Fl.sort_values("filed_date").groupby("cik")["company_name"].last()
    top = L.groupby("customer").supplier.nunique().sort_values(ascending=False).head(25)
    rep += [f"- {names.get(c, c)}: {n} suppliers" for c, n in top.items()]
    rep += ["", "## Random sample of extracted mentions (for checking)", ""]
    for _, r in L.sample(min(25, len(L)), random_state=1).iterrows():
        rep.append(f"- {names.get(r.supplier, r.supplier)} → {names.get(r.customer, r.customer)} ({r.share:.0f}%): \"{r.snippet[:180]}\"")
    open(os.path.join(OUT, "supplier_gate1.md"), "w").write("\n".join(rep))
    print("\n".join(rep))


# ----------------------------------------------------------------------------- stage: prices
def prices_stage():
    from small_news import prices
    L = pd.read_csv(os.path.join(DATA, "links.csv.gz"))
    T = pd.read_csv(os.path.join(DATA, "tickers.csv.gz"))
    ciks = set(L.supplier) | set(L.customer)
    t = sorted(set(T[T.cik.isin(ciks)].ticker))
    note(f"Fetching {len(t)} tickers")
    O, C, V = prices(t, start="2008-01-01", end=pd.Timestamp.today().strftime("%Y-%m-%d"))
    note(f"Got {C.shape[1]} tickers; passes {prices.passes}")
    C.astype("float32").to_parquet(os.path.join(DATA, "close.parquet"))
    open(os.path.join(OUT, "supplier_prices.md"), "w").write("\n".join(LOG))


# ----------------------------------------------------------------------------- stage: analyse
def excess(F, col, out):
    F = F.copy()
    F["cq"] = F["period_end"].dt.to_period("Q")
    med = None
    for key in (["sic2", "cq"], ["sic1", "cq"], ["cq"]):
        g = F.groupby(key)[col]
        m, n = g.transform("median"), g.transform("count")
        med = m.where(n >= 5) if med is None else med.fillna(m.where(n >= 5))
    x = F[col] - med
    lo, hi = x.groupby(F["cq"]).transform(lambda s: s.quantile(0.01)), x.groupby(F["cq"]).transform(lambda s: s.quantile(0.99))
    F[out] = x.clip(lo, hi)
    return F


def yoy(F):
    F = F.sort_values(["cik", "period_end"]).copy()
    prev = F[["cik", "period_end", "dpo", "dso", "revenue"]].copy()
    prev["key"] = prev["period_end"] + pd.Timedelta(days=365)
    F = pd.merge_asof(F.sort_values("period_end"), prev.sort_values("key").rename(columns={"dpo": "dpo_l", "dso": "dso_l", "revenue": "rev_l", "period_end": "pe_l"}),
                      left_on="period_end", right_on="key", by="cik", tolerance=pd.Timedelta(days=20), direction="nearest")
    F["d_dpo"], F["d_dso"] = F["dpo"] - F["dpo_l"], F["dso"] - F["dso_l"]
    F["g_rev"] = F["revenue"] / F["rev_l"] - 1
    return F


def effective(ts, days):
    """Trading day from which a filing accepted at ts (UTC) is public: same day if before 16:00 New York, else the next trading day."""
    ny = ts.dt.tz_convert("America/New_York")
    d = ny.dt.tz_localize(None).dt.normalize() + pd.to_timedelta((ny.dt.hour >= 16).astype(int), unit="D")
    k = days.searchsorted(d.values)
    return k  # index into trading days


def cluster_ols(y, X, groups):
    X = np.c_[np.ones(len(y)), X]
    XtX = np.linalg.pinv(X.T @ X)
    b = XtX @ X.T @ y
    e = y - X @ b
    meat = np.zeros((X.shape[1], X.shape[1]))
    for g in np.unique(groups):
        s = (X[groups == g] * e[groups == g, None]).sum(0)
        meat += np.outer(s, s)
    G = len(np.unique(groups))
    V = XtX @ meat @ XtX * G / max(G - 1, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return b, b / np.sqrt(np.diag(V)), len(y), G


def french_inputs():
    from event_diary import french_daily
    import requests
    f5 = french_daily("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip")
    mom = french_daily("F-F_Momentum_Factor_daily_CSV.zip").iloc[:, 0].rename("Mom")
    ind = french_daily("12_Industry_Portfolios_Daily_CSV.zip")
    r = requests.get("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Siccodes12.zip", headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
    txt = zipfile.ZipFile(io.BytesIO(r.content)).read(zipfile.ZipFile(io.BytesIO(r.content)).namelist()[0]).decode("latin-1")
    rng, cur = [], None
    for ln in txt.splitlines():
        m = re.match(r"^\s*(\d{1,2})\s+([A-Za-z]+)\s", ln)
        if m:
            cur = m.group(2)
            continue
        m = re.match(r"^\s*(\d{4})-(\d{4})", ln)
        if m and cur:
            rng.append((int(m.group(1)), int(m.group(2)), cur))
    return f5.join(mom, how="inner"), ind, rng


def ind_of(sic, rng):
    try:
        s = int(sic)
    except (TypeError, ValueError):
        return "Other"
    for a, b, n in rng:
        if a <= s <= b:
            return n
    return "Other"


def nw_t(x, lags=5):
    x = np.asarray(x, float)
    d = x - x.mean()
    n = len(x)
    v = d @ d / n
    for l in range(1, lags + 1):
        v += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return x.mean() / np.sqrt(max(v, 1e-18) / n)


def verdict(t, yrs):
    S, lo, hi = t / np.sqrt(yrs), (t - 1.645) / np.sqrt(yrs), (t + 1.645) / np.sqrt(yrs)
    return S, lo, hi, ("REJECT" if hi < 0.5 else ("CONTINUE" if S >= 0.5 and lo > 0 else "UNDETERMINED"))


def analyse():
    F = pd.read_csv(os.path.join(DATA, "fund_q.csv.gz"), parse_dates=["period_end"])
    for c in ("acc_p", "acc_r"):
        F[c] = pd.to_datetime(F[c], utc=True, errors="coerce")
    sic = pd.read_csv(os.path.join(DATA, "sic.csv.gz"), index_col=0)["sic"]
    L = pd.read_csv(os.path.join(DATA, "links.csv.gz"), parse_dates=["known"])
    T = pd.read_csv(os.path.join(DATA, "tickers.csv.gz"))
    Fl = pd.read_csv(os.path.join(DATA, "filings.csv.gz"))
    Fl["accepted_at"] = pd.to_datetime(Fl["accepted_at"], utc=True, errors="coerce")
    C = pd.read_parquet(os.path.join(DATA, "close.parquet")).astype("float64")
    C.index = pd.to_datetime(C.index)
    fac, ind, rng = french_inputs()
    days = C.index.intersection(fac.index)
    C, fac, ind = C.reindex(days), fac.reindex(days), ind.reindex(days)
    R = C.pct_change(fill_method=None).where(lambda x: x.abs() < 0.8)
    tick = T.drop_duplicates("cik").set_index("cik")["ticker"]

    F["sic"] = F["cik"].map(sic)
    F["sic2"] = (pd.to_numeric(F["sic"], errors="coerce") // 100)
    F["sic1"] = (pd.to_numeric(F["sic"], errors="coerce") // 1000)
    F = yoy(F)
    F = excess(F, "d_dpo", "x_dpo")
    F = excess(F, "d_dso", "x_dso")
    F = excess(F, "g_rev", "x_rev")
    F["cq"] = F["period_end"].dt.to_period("Q")

    # -------- gate 2: business link
    Lr = L.sort_values("known")
    cust = F.dropna(subset=["x_dpo", "acc_p"])[["cik", "period_end", "x_dpo", "acc_p"]].rename(columns={"cik": "customer", "period_end": "pe_c"})
    pairs = []
    for (s, c), g in Lr.groupby(["supplier", "customer"]):
        cq = cust[cust.customer == c]
        if cq.empty:
            continue
        acc = cq["acc_p"].dt.tz_localize(None)
        for _, lk in g.iterrows():
            m = (acc > lk.known) & (acc <= lk.known + pd.DateOffset(months=15))
            for _, r in cq[m.values].iterrows():
                pairs.append((s, c, lk.share, r.pe_c, r.x_dpo, r.acc_p))
    P = pd.DataFrame(pairs, columns=["supplier", "customer", "share", "pe_c", "x_dpo", "acc_c"]).drop_duplicates(["supplier", "customer", "pe_c"])
    S_ = F[["cik", "period_end", "x_dso", "x_rev", "acc_r"]].rename(columns={"cik": "supplier", "period_end": "pe_s"})
    S_prev = S_[["supplier", "pe_s", "x_dso"]].copy()
    S_prev["k"] = S_prev["pe_s"] + pd.Timedelta(days=91)
    S_ = pd.merge_asof(S_.sort_values("pe_s"), S_prev.rename(columns={"x_dso": "x_dso_prev", "pe_s": "pe_prev"}).sort_values("k"),
                       left_on="pe_s", right_on="k", by="supplier", tolerance=pd.Timedelta(days=20), direction="nearest")
    G2 = pd.merge_asof(P.sort_values("pe_c"), S_.sort_values("pe_s"), left_on="pe_c", right_on="pe_s", by="supplier",
                       tolerance=pd.Timedelta(days=45), direction="nearest").dropna(subset=["x_dso", "x_rev", "x_dso_prev", "x_dpo"])
    G2["x"] = G2["x_dpo"] * G2["share"] / 100
    G2["cq"] = G2["pe_c"].dt.to_period("Q")
    gate2 = {}
    for lab, sub in (("2010-2018", G2[(G2.pe_c.dt.year >= 2010) & (G2.pe_c.dt.year <= 2018)]), ("2019-", G2[G2.pe_c.dt.year >= 2019])):
        if len(sub) < 30:
            gate2[lab] = None
            continue
        Z = sub[["x_dso", "x", "x_rev", "x_dso_prev"]]
        Z = Z - Z.groupby(sub["cq"]).transform("mean")
        b, t, n, g = cluster_ols(Z["x_dso"].values, Z[["x", "x_rev", "x_dso_prev"]].values, sub["supplier"].values)
        gate2[lab] = (b[1], t[1], n, g)
    after = (G2["acc_r"] > G2["acc_c"])
    gap = (G2["acc_r"] - G2["acc_c"]).dt.days
    g2_pass = gate2.get("2010-2018") is not None and gate2["2010-2018"][0] > 0 and gate2["2010-2018"][1] >= 2 and \
        gate2.get("2019-") is not None and gate2["2019-"][0] > 0

    # -------- events
    Fe = F.dropna(subset=["x_dpo", "d_dpo", "acc_p"]).copy()
    q90 = Fe.groupby("cq")["x_dpo"].transform(lambda s: s.quantile(0.9))
    q10 = Fe.groupby("cq")["x_dpo"].transform(lambda s: s.quantile(0.1))
    Fe["kind"] = np.where((Fe.x_dpo >= q90) & (Fe.x_dpo >= 5), "stretch", np.where((Fe.x_dpo <= q10) & (Fe.x_dpo <= -5), "faster", ""))
    E = Fe[Fe.kind != ""][["cik", "period_end", "x_dpo", "acc_p", "kind"]].rename(columns={"cik": "customer"})
    E["eff"] = effective(E["acc_p"], days)
    Fl["eff"] = effective(Fl["accepted_at"], days)
    sup_eff = Fl.dropna(subset=["accepted_at"]).groupby("cik")["eff"].apply(lambda s: np.sort(s.values))
    ev = []
    for _, e in E.iterrows():
        if e.eff + 1 >= len(days):
            continue
        dt = days[e.eff]
        lk = L[(L.customer == e.customer) & (L.known < dt) & (L.known + pd.DateOffset(months=15) >= dt) & (L.share >= 10)]
        lk = lk.sort_values("known").drop_duplicates("supplier", keep="last")
        for _, l in lk.iterrows():
            ev.append((e.kind, int(l.supplier), int(e.customer), l.share, e.x_dpo, int(e.eff), e.period_end))
    EV = pd.DataFrame(ev, columns=["kind", "supplier", "customer", "share", "x_dpo", "eff", "pe_c"])
    EV["s_tk"], EV["c_tk"] = EV.supplier.map(tick), EV.customer.map(tick)
    n_all = EV.groupby("kind").size().to_dict()
    EV = EV[EV.s_tk.isin(C.columns)]
    n_priced = EV.groupby("kind").size().to_dict()

    def position(row, shift=0, hold=None):
        entry = row.eff + 1 + shift
        if entry + 2 >= len(days):
            return None
        if hold is None:
            se = sup_eff.get(row.supplier, np.array([]))
            nxt = se[se > entry]
            exit_ = min(int(nxt[0]) + 1, entry + 63) if len(nxt) else entry + 63
        else:
            exit_ = entry + hold
        exit_ = min(exit_, len(days) - 1)
        if exit_ <= entry:
            return None
        s = row.s_tk
        est = slice(max(entry - 280, 0), entry - 30)
        X = fac[["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"]].copy()
        X["Ind"] = ind[ind_of(sic.get(row.supplier), rng)] - fac["RF"]
        if isinstance(row.c_tk, str) and row.c_tk in R.columns:
            X["Cust"] = R[row.c_tk] - fac["RF"]
        y = R[s] - fac["RF"]
        d = pd.concat([y.rename("y"), X], axis=1).iloc[est].dropna()
        if len(d) < 120:
            return None
        A = d.drop(columns="y").values
        b, *_ = np.linalg.lstsq(np.c_[np.ones(len(A)), A], d["y"].values, rcond=None)
        hd = pd.concat([y.rename("y"), X], axis=1).iloc[entry + 1:exit_ + 1]
        hd = hd.dropna(subset=["y"]).fillna(0)
        if hd.empty:
            return None
        abn = hd["y"] - hd.drop(columns="y").values @ b[1:]
        return pd.Series(abn.values, index=hd.index), entry, exit_

    def book(sub, shift=0, holds=None):
        pos, cars = {}, []
        busy = {}
        for i, row in sub.sort_values("eff").iterrows():
            r = position(row, shift, None if holds is None else holds.get(i))
            if r is None:
                continue
            abn, entry, exit_ = r
            if busy.get(row.supplier, -1) >= entry:
                continue  # supplier already shorted from an earlier event
            busy[row.supplier] = exit_
            net = -abn - 0.03 / 252
            net.iloc[0] -= 0.0032
            net.iloc[-1] -= 0.0032
            pos[i] = net
            pre_s = R[row.s_tk].iloc[max(entry - 21, 0):entry + 1].add(1).prod() - 1
            pre_c = R[row.c_tk].iloc[max(entry - 21, 0):entry + 1].add(1).prod() - 1 if isinstance(row.c_tk, str) and row.c_tk in R.columns else np.nan
            cars.append(dict(i=i, entry=days[entry], hold=exit_ - entry, car=abn.sum(), x_dpo=row.x_dpo, pre_s=pre_s, pre_c=pre_c))
        return pos, pd.DataFrame(cars)

    def series(pos, start, end, cars):
        if not pos:
            return pd.Series(dtype=float)
        ent = cars.set_index("i")["entry"]
        keep = [k for k in pos if pd.Timestamp(start) <= ent[k] <= pd.Timestamp(end)]
        if not keep:
            return pd.Series(dtype=float)
        M = pd.concat([pos[k] for k in keep], axis=1)
        daily = M.mean(axis=1)
        full = pd.Series(0.0, index=days[(days >= pd.Timestamp(start)) & (days <= M.index.max())])
        full.loc[daily.index] = daily
        return full

    res, ser = {}, {}
    st = EV[EV.kind == "stretch"].copy()
    pos_s, cars_s = book(st)
    hold_map = dict(zip(cars_s.i, cars_s.hold)) if len(cars_s) else {}
    pos_f, cars_f = book(EV[EV.kind == "faster"])
    pos_p, cars_p = book(st, shift=126, holds=hold_map)
    for lab, (pos, cars) in {"Stretch (the strategy)": (pos_s, cars_s), "Placebo: customers paying faster": (pos_f, cars_f),
                             "Placebo: same suppliers, 126 days later": (pos_p, cars_p)}.items():
        for per, (a, b) in {"2010-2018": ("2010-01-01", SCREEN_END), "2019-": (HOLD_START, "2100-01-01")}.items():
            s = series(pos, a, b, cars) if len(cars) else pd.Series(dtype=float)
            if len(s) < 60:
                res[(lab, per)] = None
                continue
            ser[(lab, per)] = s
            t = nw_t(s.values)
            yrs = len(s) / 252
            n = int(((cars.entry >= pd.Timestamp(a)) & (cars.entry <= pd.Timestamp(b))).sum())
            res[(lab, per)] = dict(n=n, ann=s.mean() * 252, t=t, yrs=yrs, v=verdict(t, yrs))
        if len(cars):
            cars["period"] = np.where(cars.entry <= pd.Timestamp(SCREEN_END), "2010-2018", "2019-")

    # cross-event regression of supplier CAR on the signal and momentum
    creg = {}
    if len(cars_s) > 30:
        for per in ("2010-2018", "2019-"):
            d = cars_s[cars_s.period == per].dropna(subset=["car", "x_dpo", "pre_s", "pre_c"])
            if len(d) > 30:
                b, t, n, g = cluster_ols(d["car"].values, d[["x_dpo", "pre_c", "pre_s"]].values, d["entry"].dt.to_period("M").astype(str).values)
                creg[per] = (b, t, n, g, d["car"].mean(), d["car"].mean() / (d["car"].std() / np.sqrt(len(d))))

    # -------- report
    f = lambda v: "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else v
    rep = ["# PREREG40 — Customers stretching payables: short dependent suppliers", "", *[f"- {x}" for x in LOG], "",
           "## Gate 2 — does the customer's stretch reach the supplier's receivables?", "",
           f"Supplier-customer quarter pairs: {len(G2):,}. The supplier reports after the customer in {after.mean():.0%} of pairs; median gap {gap.median():.0f} days.", "",
           "| Period | Coefficient (days of supplier DSO per day of customer DPO × share) | t (clustered by supplier) | Pairs | Suppliers |", "|---|---|---|---|---|"]
    for lab, v in gate2.items():
        rep.append(f"| {lab} | " + (" | ".join(["n/a"] * 4) if v is None else f"{v[0]:.3f} | {v[1]:.2f} | {v[2]:,} | {v[3]:,}") + " |")
    rep += ["", f"Gate 2: {'PASS' if g2_pass else 'FAIL'}.", "",
            "## Gate 3 — price", "",
            f"Events (supplier × customer filing): all {n_all}; with supplier prices {n_priced}. Suppliers already shorted from an earlier event are not shorted again until that position closes.", "",
            "Net of 30 bps each way, 4 bps hedge, 3%/yr borrow. Calendar-time, equal weight, factor-hedged (French 5 + momentum + industry + customer's own return). Abnormal returns exclude the estimated intercept.", "",
            "| Book | Period | Positions | Annual return (net) | NW t | Sharpe (90% range) | Verdict |", "|---|---|---|---|---|---|---|"]
    for (lab, per), v in res.items():
        if v is None:
            rep.append(f"| {lab} | {per} | – | – | – | – | too few |")
        else:
            S, lo, hi, vd = v["v"]
            rep.append(f"| {lab} | {per} | {v['n']} | {v['ann']:+.1%} | {v['t']:.2f} | {S:.2f} ({lo:.2f} to {hi:.2f}) | {vd} |")
    rep += ["", "Stretch minus placebo (same suppliers, 126 days later), on common days:", ""]
    for per in ("2010-2018", "2019-"):
        a_, b_ = ser.get(("Stretch (the strategy)", per)), ser.get(("Placebo: same suppliers, 126 days later", per))
        if a_ is not None and b_ is not None:
            d_ = (a_ - b_.reindex(a_.index).fillna(0)).dropna()
            rep.append(f"- {per}: {d_.mean()*252:+.1%} a year, NW t {nw_t(d_.values):.2f}")
    rep += ["", "## Supplier abnormal return per event, explained (stretch events)", "",
            "| Period | Mean CAR | t | Coef on excess ΔDPO (per day) | t | Coef customer prior 21d | t | Coef supplier prior 21d | t | Events |", "|---|---|---|---|---|---|---|---|---|---|"]
    for per, (b, t, n, g, m, tm) in creg.items():
        rep.append(f"| {per} | {m:+.2%} | {tm:.2f} | {b[1]*1e4:+.1f} bps | {t[1]:.2f} | {b[2]:+.3f} | {t[2]:.2f} | {b[3]:+.3f} | {t[3]:.2f} | {n} |")
    hv = res.get(("Stretch (the strategy)", "2019-"))
    sv = res.get(("Stretch (the strategy)", "2010-2018"))
    rep += ["", "## Decision", "",
            f"- Screen (2010-2018): {'t = %.2f — %s' % (sv['t'], 'pass' if sv['t'] >= 2 else 'fail') if sv else 'too few events'}",
            f"- Hold-out (2019-): {hv['v'][3] + ' (Sharpe %.2f, range %.2f to %.2f)' % hv['v'][:3] if hv else 'too few events'}",
            f"- Business link (gate 2): {'supported' if g2_pass else 'not supported'}"]
    open(os.path.join(OUT, "supplier_squeeze.md"), "w").write("\n".join(rep))
    if len(cars_s):
        cars_s.to_csv(os.path.join(OUT, "supplier_squeeze_events.csv"), index=False)
    print("\n".join(rep))


if __name__ == "__main__":
    {"build": build, "prices": prices_stage, "analyse": analyse}[sys.argv[1] if len(sys.argv) > 1 else "build"]()
