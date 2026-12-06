"""Connection, schema set-up and point-in-time reads. All SQL that touches fact tables lives here."""
import hashlib
import os
import subprocess

import duckdb
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "research", "ncc.duckdb")
SCHEMA_VERSION = 1


class _Result:
    """Result whose fetchone() finishes the query, so the connection is free for the next statement."""
    def __init__(self, raw):
        self._raw = raw

    def fetchone(self):
        rows = self._raw.fetchall()
        return rows[0] if rows else None

    def __getattr__(self, name):
        return getattr(self._raw, name)


class Connection:
    def __init__(self, raw):
        self._raw = raw

    def execute(self, *a, **k):
        return _Result(self._raw.execute(*a, **k))

    def __getattr__(self, name):
        return getattr(self._raw, name)


def connect(path=None, read_only=False):
    return Connection(duckdb.connect(path or os.environ.get("NCC_DB", DEFAULT_PATH), read_only=read_only))


def init(con):
    con.execute(open(os.path.join(HERE, "schema.sql"), encoding="utf-8").read())
    con.execute("INSERT INTO meta_schema_version (version) VALUES (?) ON CONFLICT DO NOTHING", [SCHEMA_VERSION])
    return con


def code_version():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, stderr=subprocess.DEVNULL).decode().strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def start_load(con, dataset_id, source_file=None, hash_file=False):
    digest = sha256(source_file) if (source_file and hash_file and os.path.isfile(source_file)) else None
    return con.execute("INSERT INTO meta_load (dataset_id, source_file, source_sha256, code_version) VALUES (?, ?, ?, ?) RETURNING load_id",
                       [dataset_id, source_file, digest, code_version()]).fetchone()[0]


def finish_load(con, load_id, rows):
    con.execute("UPDATE meta_load SET finished_at = now(), row_count = ?, status = 'done' WHERE load_id = ?", [int(rows), load_id])


def register_metric(con, code, name, subject_type, kind, dataset_id, unit="USD", stale_days=400, tags=(), tag_unit="USD"):
    row = con.execute("SELECT metric_id FROM ref_metric WHERE code = ?", [code]).fetchone()
    if row:
        mid = row[0]
    else:
        mid = con.execute("SELECT coalesce(max(metric_id), 0) + 1 FROM ref_metric").fetchone()[0]
        con.execute("INSERT INTO ref_metric VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [mid, code, name, subject_type, kind, unit, dataset_id, stale_days])
    for i, tag in enumerate(tags):
        con.execute("INSERT INTO ref_metric_source VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING", [mid, tag, i, tag_unit])
    return mid


def metric_id(con, code):
    row = con.execute("SELECT metric_id FROM ref_metric WHERE code = ?", [code]).fetchone()
    if not row:
        raise KeyError(f"Unknown metric '{code}'. See ref_metric.")
    return row[0]


# ------------------------------------------------------------------ calendars
def trading_days(con, start=None, end=None):
    q = "SELECT dt FROM ref_calendar WHERE is_trading_day"
    if start:
        q += f" AND dt >= DATE '{start}'"
    if end:
        q += f" AND dt <= DATE '{end}'"
    return pd.DatetimeIndex(con.execute(q + " ORDER BY dt").df()["dt"])


def month_ends(con, start=None, end=None):
    d = trading_days(con, start, end)
    s = pd.Series(d.month, index=d)
    keep = (s != s.shift(-1)).to_numpy()
    keep[-1] = False                                   # the last day on file is not a completed month
    return d[keep]


# ------------------------------------------------------------------ point-in-time reads
def obs_panel(con, code, dates, lag_days=1, year_ago=False):
    """Value of a metric for every subject as it was known on each date (minus lag_days).

    For each date: take facts published on or before that date, keep the most recent period,
    prefer the best source tag, then the latest restatement. Drop values older than the metric's stale limit.
    year_ago=True returns the value for the period one year before the one in force.
    Returns a table: rows = dates, columns = subject_id."""
    mid, stale = con.execute("SELECT metric_id, stale_days FROM ref_metric WHERE code = ?", [code]).fetchone() or (None, None)
    if mid is None:
        raise KeyError(f"Unknown metric '{code}'")
    grid = pd.DataFrame({"dt": pd.DatetimeIndex(dates).date})
    con.register("_grid", grid)
    cur = f"""
        SELECT g.dt, o.subject_id, o.period_end, o.value
        FROM _grid g JOIN fact_observation o
          ON o.metric_id = {mid} AND o.known_at <= g.dt - INTERVAL {int(lag_days)} DAY
         AND o.period_end >= g.dt - INTERVAL {int(stale)} DAY
        QUALIFY row_number() OVER (PARTITION BY g.dt, o.subject_id ORDER BY o.period_end DESC, o.src_priority, o.known_at DESC) = 1"""
    if not year_ago:
        df = con.execute(f"SELECT dt, subject_id, value FROM ({cur})").df()
    else:
        df = con.execute(f"""
            WITH cur AS ({cur})
            SELECT c.dt, c.subject_id, p.value
            FROM cur c JOIN fact_observation p
              ON p.metric_id = {mid} AND p.subject_id = c.subject_id AND p.known_at <= c.dt - INTERVAL {int(lag_days)} DAY
             AND p.period_end BETWEEN c.period_end - INTERVAL 385 DAY AND c.period_end - INTERVAL 345 DAY
            QUALIFY row_number() OVER (PARTITION BY c.dt, c.subject_id
                                       ORDER BY abs(date_diff('day', p.period_end, c.period_end) - 365), p.src_priority, p.known_at DESC) = 1""").df()
    con.unregister("_grid")
    if df.empty:
        return pd.DataFrame(index=pd.DatetimeIndex(dates))
    out = df.pivot(index="dt", columns="subject_id", values="value")
    out.index = pd.DatetimeIndex(out.index)
    return out.reindex(pd.DatetimeIndex(dates))


def price_panel(con, field="close_adj", start=None, end=None):
    where = "WHERE TRUE" + (f" AND dt >= DATE '{start}'" if start else "") + (f" AND dt <= DATE '{end}'" if end else "")
    df = con.execute(f"SELECT dt, security_id, {field} AS v FROM fact_price_daily {where}").df()
    out = df.pivot(index="dt", columns="security_id", values="v")
    out.index = pd.DatetimeIndex(out.index)
    return out.sort_index()


def universe_panel(con, universe_id, dates):
    """True where a security belonged to the universe on that date."""
    grid = pd.DataFrame({"dt": pd.DatetimeIndex(dates).date})
    con.register("_grid", grid)
    df = con.execute("""SELECT g.dt, m.security_id FROM _grid g JOIN ref_universe_member m
                        ON m.universe_id = ? AND g.dt >= m.valid_from AND g.dt < m.valid_to""", [universe_id]).df()
    con.unregister("_grid")
    df["v"] = True
    out = df.pivot(index="dt", columns="security_id", values="v")
    out.index = pd.DatetimeIndex(out.index)
    return out.reindex(pd.DatetimeIndex(dates)).fillna(False).astype(bool)


def classification(con, scheme):
    """security_id -> current value of a classification scheme (e.g. gics_sector)."""
    df = con.execute("""SELECT s.security_id, c.value FROM ref_security s JOIN ref_classification c USING (entity_id)
                        WHERE c.scheme = ? AND c.valid_to = DATE '9999-12-31'""", [scheme]).df()
    return df.set_index("security_id")["value"]
