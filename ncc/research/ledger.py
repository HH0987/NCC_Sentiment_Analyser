"""The research record. Every strategy, run and opening of a locked period is written to the database."""
import hashlib
import json
from statistics import NormalDist

PERIODS = {"explore": ("2012-01-01", "2019-12-31"), "check": ("2020-01-01", "2022-12-31"), "final": ("2023-01-01", "2026-12-31")}


def strategy_id(kind, spec):
    return hashlib.sha1((kind + json.dumps(spec, sort_keys=True)).encode()).hexdigest()[:8]


def register(con, kind, spec, domain, hypothesis="", parent=None):
    sid = strategy_id(kind, spec)
    con.execute("""INSERT INTO res_strategy (strategy_id, kind, spec, domain, hypothesis, parent_id) VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT DO NOTHING""", [sid, kind, json.dumps(spec, sort_keys=True), domain, hypothesis, parent])
    return sid


def tries(con, domain):
    row = con.execute("SELECT lab_tries, prior_tries, total_tries FROM v_tries WHERE domain = ?", [domain]).fetchone()
    return row or (0, 0, 0)


def luck_bar(n):
    return NormalDist().inv_cdf(1 - 0.025 / max(n, 1))


def may_open(con, sid, stage):
    """Explore is free. Check opens once. Final opens once and only after check."""
    if stage == "explore":
        return
    done = {r[0] for r in con.execute("SELECT stage FROM res_stage_ledger WHERE strategy_id = ?", [sid]).fetchall()}
    if stage in done:
        raise SystemExit(f"{stage.upper()} has already been opened for strategy {sid}. It opens once.")
    if stage == "final" and "check" not in done:
        raise SystemExit("Run this exact strategy with --check before --final.")


def record(con, sid, stage, metrics, daily):
    p = PERIODS[stage]
    from ..db import code_version
    run_id = con.execute("""INSERT INTO res_run (strategy_id, stage, period_start, period_end, data_load_max, code_version)
                            VALUES (?, ?, ?, ?, (SELECT max(load_id) FROM meta_load), ?) RETURNING run_id""",
                         [sid, stage, p[0], p[1], code_version()]).fetchone()[0]
    con.executemany("INSERT INTO res_run_metric VALUES (?, ?, ?)", [(run_id, k, float(v)) for k, v in metrics.items()])
    d = daily.loc[p[0]:p[1]].reset_index()
    d.columns = ["dt", "gross", "net", "turnover"]
    d["dt"] = d["dt"].dt.date
    con.register("_d", d)
    con.execute(f"INSERT INTO res_run_daily SELECT {run_id}, dt, gross, net, turnover FROM _d")
    con.unregister("_d")
    if stage != "explore":
        con.execute("INSERT INTO res_stage_ledger (strategy_id, stage, run_id) VALUES (?, ?, ?)", [sid, stage, run_id])
    return run_id
