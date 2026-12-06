"""Built-in sources."""
import glob
import json
import os
import pickle
import zipfile

import numpy as np
import pandas as pd

from .. import db
from . import source
from .concepts import DOMAINS, FUNDAMENTALS, SERIES, STALE


@source("reference", "reference", "Metric dictionary, series and research domains", "not applicable")
def load_reference(con):
    for code, (kind, unit, tags) in FUNDAMENTALS.items():
        db.register_metric(con, code, code, "entity", kind, "sec_companyfacts", unit=unit, stale_days=STALE[kind], tags=tags, tag_unit=unit)
    for i, (code, name) in enumerate(SERIES.items(), start=1):
        con.execute("INSERT INTO ref_series VALUES (?, ?, ?, NULL) ON CONFLICT DO NOTHING", [i, code, name])
        db.register_metric(con, code, name, "series", "daily", "macro", unit="level", stale_days=10)
    for dom, (desc, prior) in DOMAINS.items():
        con.execute("INSERT INTO res_domain VALUES (?, ?, ?) ON CONFLICT DO NOTHING", [dom, desc, prior])
    return len(FUNDAMENTALS)


@source("sec_tickers", "sec_tickers", "SEC list of companies and their tickers", "current snapshot; no history", origin="sec.gov/files/company_tickers.json")
def load_tickers(con, path):
    m = json.load(open(path, encoding="utf-8"))
    df = pd.DataFrame([(int(v["cik_str"]), v["ticker"].upper().replace("-", "."), v.get("title")) for v in m.values()], columns=["cik", "ticker", "name"])
    con.register("_t", df)
    con.execute("INSERT INTO ref_entity (cik, name) SELECT cik, any_value(name) FROM _t WHERE cik NOT IN (SELECT cik FROM ref_entity) GROUP BY cik")
    con.execute("""INSERT INTO ref_security (entity_id) SELECT e.entity_id FROM ref_entity e
                   WHERE e.cik IN (SELECT cik FROM _t) AND e.entity_id NOT IN (SELECT entity_id FROM ref_security)""")
    con.execute("""INSERT INTO ref_ticker (security_id, ticker, source)
                   SELECT s.security_id, t.ticker, 'sec_tickers' FROM _t t JOIN ref_entity e USING (cik) JOIN ref_security s USING (entity_id)
                   ON CONFLICT DO NOTHING""")
    con.unregister("_t")
    return len(df)


@source("sec_companyfacts", "sec_companyfacts", "SEC XBRL company facts (10-K, 10-Q)", "known_at = filing date of the report that carried the number",
        frequency="quarterly", origin="sec.gov bulk file companyfacts.zip")
def load_companyfacts(con, path, tickers=None, limit=None):
    wanted = set(con.execute("SELECT DISTINCT source_tag FROM ref_metric_source").df()["source_tag"])
    if tickers:
        con.register("_want", pd.DataFrame({"ticker": [t.upper() for t in tickers]}))
        ciks = con.execute("SELECT DISTINCT cik FROM v_security WHERE ticker IN (SELECT ticker FROM _want)").df()["cik"].tolist()
        con.unregister("_want")
    else:
        ciks = con.execute("SELECT DISTINCT cik FROM v_security").df()["cik"].tolist()
    load_id = db.start_load(con, "sec_companyfacts", path)
    total, buf = 0, []

    def flush():
        nonlocal total, buf
        if buf:
            df = pd.DataFrame(buf, columns=["cik", "tag", "unit", "period_start", "period_end", "value", "filed", "form"])
            for c in ("period_start", "period_end", "filed"):
                df[c] = pd.to_datetime(df[c], errors="coerce").dt.date
            df = df.dropna(subset=["period_end", "filed"])
            con.register("_raw", df)
            con.execute(f"INSERT INTO raw_xbrl_fact SELECT cik, tag, unit, period_start, period_end, value, filed, form, {load_id} FROM _raw")
            con.unregister("_raw")
            total += len(df)
            buf = []
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        todo = [c for c in ciks if f"CIK{int(c):010d}.json" in names][:limit]
        for i, c in enumerate(todo):
            try:
                js = json.loads(z.read(f"CIK{int(c):010d}.json"))
            except Exception:  # noqa: BLE001
                continue
            for tax in ("us-gaap", "dei"):
                for tag, body in js.get("facts", {}).get(tax, {}).items():
                    if tag not in wanted:
                        continue
                    for unit, facts in body.get("units", {}).items():
                        if unit not in ("USD", "shares"):
                            continue
                        for f in facts:
                            if f.get("form") in ("10-K", "10-Q") and f.get("val") is not None and f.get("filed") and f.get("end"):
                                buf.append((int(c), tag, unit, f.get("start"), f["end"], float(f["val"]), f["filed"], f["form"]))
            if len(buf) > 400_000:
                flush()
            if i % 250 == 0:
                print(f"company facts {i}/{len(todo)}", flush=True)
        flush()
    db.finish_load(con, load_id, total)
    n = normalize(con, load_id)
    print(f"raw facts {total:,}; point-in-time observations {n:,}")
    return total


def normalize(con, load_id=None):
    """raw_xbrl_fact -> fact_observation, using the tag priorities in ref_metric_source. Safe to re-run."""
    where = f"r.load_id = {int(load_id)} AND" if load_id else ""
    before = con.execute("SELECT count(*) FROM fact_observation").fetchone()[0]
    con.execute(f"""
        INSERT INTO fact_observation
        SELECT 'entity', e.entity_id, m.metric_id, r.period_start, r.period_end, r.filed, r.value, s.priority, r.load_id
        FROM raw_xbrl_fact r
        JOIN ref_metric_source s ON s.source_tag = r.tag AND s.unit = r.unit
        JOIN ref_metric m ON m.metric_id = s.metric_id
        JOIN ref_entity e ON e.cik = r.cik
        WHERE {where} ((m.kind = 'instant' AND r.period_start IS NULL)
            OR (m.kind = 'flow_annual' AND date_diff('day', r.period_start, r.period_end) BETWEEN 350 AND 380)
            OR (m.kind = 'flow_quarter' AND date_diff('day', r.period_start, r.period_end) BETWEEN 80 AND 100))
        QUALIFY row_number() OVER (PARTITION BY e.entity_id, m.metric_id, r.period_end, r.filed ORDER BY s.priority, r.value) = 1
        ON CONFLICT DO NOTHING""")
    return con.execute("SELECT count(*) FROM fact_observation").fetchone()[0] - before


@source("normalize", "sec_companyfacts", "Rebuild observations from raw facts after the metric dictionary changes", "as sec_companyfacts")
def load_normalize(con):
    return normalize(con)


@source("prices_cache", "yahoo_prices", "Daily prices saved by an earlier Yahoo download", "known_at = the trading day", frequency="daily", origin="Yahoo Finance")
def load_prices_cache(con, path):
    obj = pickle.load(open(path, "rb"))
    O, C, V, px = obj[0], obj[1], obj[2], obj[3]
    macro = next((x for x in obj if isinstance(x, dict) and "vix" in x), None)
    load_id = db.start_load(con, "yahoo_prices", path)
    sec = con.execute("SELECT ticker, security_id FROM v_security").df().drop_duplicates("ticker").set_index("ticker")["security_id"]
    cols = [c for c in C.columns if c in sec.index]
    rows = 0
    for i in range(0, len(cols), 200):
        part = cols[i:i + 200]
        long = pd.DataFrame({"open_adj": O[part].stack(future_stack=True), "close_adj": C[part].stack(future_stack=True),
                             "close_raw": px[part].stack(future_stack=True), "volume": V[part].stack(future_stack=True)}).dropna(subset=["close_adj"])
        long.index.names = ["dt", "ticker"]
        long = long.reset_index()
        long["security_id"] = long["ticker"].map(sec)
        long["dt"] = pd.to_datetime(long["dt"]).dt.date
        con.register("_px", long)
        con.execute(f"""INSERT INTO fact_price_daily SELECT security_id, dt, open_adj, close_adj, close_raw, volume, {load_id} FROM _px
                        ON CONFLICT DO NOTHING""")
        con.unregister("_px")
        rows += len(long)
    cal = pd.DataFrame({"dt": pd.DatetimeIndex(C.index).date, "seq": np.arange(len(C.index))})
    con.register("_cal", cal)
    con.execute("INSERT INTO ref_calendar SELECT dt, TRUE, seq FROM _cal ON CONFLICT DO NOTHING")
    con.unregister("_cal")
    if macro:
        for code, s in macro.items():
            mid = db.metric_id(con, code)
            sid = con.execute("SELECT series_id FROM ref_series WHERE code = ?", [code]).fetchone()[0]
            df = pd.DataFrame({"dt": pd.DatetimeIndex(s.index).date, "v": s.to_numpy()}).dropna()
            con.register("_m", df)
            con.execute(f"INSERT INTO fact_observation SELECT 'series', {sid}, {mid}, NULL, dt, dt, v, 0, {load_id} FROM _m ON CONFLICT DO NOTHING")
            con.unregister("_m")
    db.finish_load(con, load_id, rows)
    load_calendar_events(con)
    print(f"price rows {rows:,} for {len(cols)} securities ({len(C.columns) - len(cols)} tickers not in the security master)")
    return rows


@source("calendar_events", "calendar", "Dates on which some investors must trade", "known in advance", frequency="daily")
def load_calendar_events(con):
    d = db.trading_days(con)
    if len(d) == 0:
        return 0
    s = pd.Series(d, index=d)
    m, q = pd.Series(d.month, index=d), pd.Series(d.quarter, index=d)
    gap = (s.shift(-1) - s).dt.days
    fri = (d + pd.to_timedelta(4 - d.dayofweek, unit="D")).day
    ev = {"month_end": m != m.shift(-1), "month_start": m != m.shift(1), "quarter_end": q != q.shift(-1), "quarter_start": q != q.shift(1),
          "year_end": pd.Series(d.year, index=d) != pd.Series(d.year, index=d).shift(-1),
          "pre_holiday": (gap == 2) | (gap >= 4) | ((gap == 3) & (d.dayofweek != 4)),
          "opex_friday": pd.Series((d.dayofweek == 4) & (fri >= 15) & (fri <= 21), index=d),
          "tax_day_us": pd.Series((d.month == 4) & (d.day >= 15), index=d) & ~pd.Series((d.month == 4) & (d.day >= 15), index=d).shift(1, fill_value=False)}
    rows = []
    for name, flag in ev.items():
        f = flag.fillna(False).astype(bool)
        f.iloc[-1] = False if name in ("month_end", "quarter_end", "year_end", "pre_holiday") else f.iloc[-1]
        rows += [(name, x.date()) for x in d[f.to_numpy()]]
    df = pd.DataFrame(rows, columns=["event_type", "dt"])
    con.register("_ev", df)
    con.execute("INSERT INTO ref_calendar_event (event_type, dt) SELECT event_type, dt FROM _ev ON CONFLICT DO NOTHING")
    con.unregister("_ev")
    return len(df)


@source("sp500_membership", "sp500_membership", "S&P 500 membership history", "valid_from = date the change took effect",
        origin="github.com/fja05680/sp500")
def load_sp500(con, path):
    m = pd.read_csv(path, parse_dates=["date"]).sort_values("date")
    sec = con.execute("SELECT ticker, security_id FROM v_security").df().drop_duplicates("ticker").set_index("ticker")["security_id"]
    con.execute("INSERT INTO ref_universe VALUES ('sp500', 'S&P 500 members on each date') ON CONFLICT DO NOTHING")
    open_, rows = {}, []
    for dt, tick in zip(m["date"], m["tickers"]):
        now = {sec[t] for t in tick.split(",") if t in sec.index}
        for sid in set(open_) - now:
            rows.append((sid, open_.pop(sid), dt.date()))
        for sid in now - set(open_):
            open_[sid] = dt.date()
    rows += [(sid, start, pd.Timestamp("9999-12-31").date()) for sid, start in open_.items()]
    df = pd.DataFrame(rows, columns=["security_id", "valid_from", "valid_to"])
    con.register("_u", df)
    con.execute("DELETE FROM ref_universe_member WHERE universe_id = 'sp500'")
    con.execute("INSERT INTO ref_universe_member SELECT 'sp500', security_id, valid_from, valid_to FROM _u")
    con.unregister("_u")
    return len(df)


@source("sectors", "sectors", "GICS sector of current S&P 500 members", "today's label applied to the past", origin="github.com/datasets/s-and-p-500-companies")
def load_sectors(con, path):
    df = pd.read_csv(path)
    con.register("_s", df)
    con.execute("""INSERT INTO ref_classification (entity_id, scheme, value)
                   SELECT DISTINCT v.entity_id, 'gics_sector', s.sector FROM _s s JOIN v_security v ON v.ticker = s.ticker ON CONFLICT DO NOTHING""")
    con.unregister("_s")
    return len(df)


@source("sec_ftd", "sec_ftd", "SEC fails-to-deliver files", "known_at = settlement date + 15 calendar days (the SEC publishes about two weeks in arrears)",
        frequency="daily", origin="sec.gov fails-to-deliver data (text files downloaded by hand)")
def load_ftd(con, path):
    """path = a folder of the SEC's cnsfailsYYYYMMa/b.txt (or .zip) files."""
    mid = db.register_metric(con, "ftd_shares", "Shares failed to deliver", "security", "daily", "sec_ftd", unit="shares", stale_days=5)
    load_id = db.start_load(con, "sec_ftd", path)
    total = 0
    for fn in sorted(glob.glob(os.path.join(path, "*"))):
        try:
            df = pd.read_csv(fn, sep="|", dtype=str, encoding="latin-1", on_bad_lines="skip")
        except Exception as e:  # noqa: BLE001
            print("skipped", fn, e)
            continue
        df.columns = [c.strip().upper() for c in df.columns]
        if "SETTLEMENT DATE" not in df or "SYMBOL" not in df:
            continue
        qty = next(c for c in df.columns if c.startswith("QUANTITY"))
        df = pd.DataFrame({"dt": pd.to_datetime(df["SETTLEMENT DATE"], format="%Y%m%d", errors="coerce").dt.date,
                           "ticker": df["SYMBOL"].str.upper().str.replace("-", ".", regex=False), "v": pd.to_numeric(df[qty], errors="coerce")}).dropna()
        con.register("_f", df)
        con.execute(f"""INSERT INTO fact_observation
                        SELECT 'security', t.security_id, {mid}, NULL, f.dt, f.dt + INTERVAL 15 DAY, sum(f.v), 0, {load_id}
                        FROM _f f JOIN ref_ticker t ON t.ticker = f.ticker AND f.dt >= t.valid_from AND f.dt < t.valid_to
                        GROUP BY ALL ON CONFLICT DO NOTHING""")
        con.unregister("_f")
        total += len(df)
    db.finish_load(con, load_id, total)
    return total
