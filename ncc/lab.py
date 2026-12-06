"""Strategy lab on the research database.

  python -m ncc.lab setup --facts-zip Z --tickers-json J   build everything in one go from the files already on disk
  python -m ncc.lab init                                   create the database and the metric dictionary
  python -m ncc.lab sources                                list data sources
  python -m ncc.lab ingest <source> [--path FILE_OR_DIR] [--tickers FILE]
  python -m ncc.lab status                                 what is loaded
  python -m ncc.lab fields                                 everything a formula can use
  python -m ncc.lab run "rank(fcf/mcap)" [--neutral] [--when stress] [--long-only] [--q 0.2] [--note "..."] [--parent ID]
  python -m ncc.lab event "ftd_shares / monthly('shares') > 0.005" --hold 5 --side 1
  python -m ncc.lab cal month_end --before 3 --after 2
  python -m ncc.lab log                                    every strategy and run
  python -m ncc.lab sql "select * from v_tries"
Add --check or --final to a run to open the locked periods (once each per strategy).
"""
import argparse
import os
import sys

import pandas as pd

from . import db, sources
from .research import engine, frame as frame_mod, ledger, report

RESEARCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research")
DOMAIN = {"cross_section": "large_fundamentals", "event": "settlement", "calendar": "calendar"}


def _run(con, kind, spec, a):
    f = frame_mod.load(con, a.universe)
    domain = a.domain or DOMAIN[kind]
    sid = ledger.strategy_id(kind, spec)
    stage = "final" if a.final else "check" if a.check else "explore"
    ledger.may_open(con, sid, stage)
    out = engine.run(f, kind, spec)
    ledger.register(con, kind, spec, domain, a.note, a.parent)
    text, metrics = report.explain(f, kind, spec, out, stage, sid, ledger.tries(con, domain), domain)
    daily = pd.DataFrame({"gross": out["gross"], "net": out["net"], "turnover": out["turnover"]})
    ledger.record(con, sid, stage, metrics, daily)
    print(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd")
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--db")
    ap.add_argument("--path")
    ap.add_argument("--facts-zip")
    ap.add_argument("--tickers-json")
    ap.add_argument("--prices", default=os.path.join(RESEARCH, "cache_fund.pkl"))
    ap.add_argument("--tickers")
    ap.add_argument("--universe", default="sp500")
    ap.add_argument("--domain")
    ap.add_argument("--neutral", action="store_true")
    ap.add_argument("--long-only", action="store_true")
    ap.add_argument("--q", type=float, default=0.2)
    ap.add_argument("--when", default="")
    ap.add_argument("--cost", type=float)
    ap.add_argument("--hold", type=int, default=5)
    ap.add_argument("--side", type=float, default=1)
    ap.add_argument("--before", type=int, default=0)
    ap.add_argument("--after", type=int, default=0)
    ap.add_argument("--note", default="")
    ap.add_argument("--parent")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args(argv)
    con = db.connect(a.db)
    when = [w for w in a.when.split(",") if w]
    if a.cmd == "init":
        db.init(con)
        sources.run(con, "reference")
        print("database ready:", a.db or db.core.DEFAULT_PATH)
    elif a.cmd == "setup":
        for label, f in (("--facts-zip", a.facts_zip), ("--tickers-json", a.tickers_json), ("--prices", a.prices)):
            if not f or not os.path.isfile(f):
                raise SystemExit(f"{label}: file not found: {f}")
        db.init(con)
        steps = [("reference", {}), ("sec_tickers", dict(path=a.tickers_json)), ("prices_cache", dict(path=a.prices)),
                 ("sp500_membership", dict(path=os.path.join(RESEARCH, "spx_membership.csv.gz"))),
                 ("sectors", dict(path=os.path.join(RESEARCH, "spx_sectors.csv"))),
                 ("sec_companyfacts", dict(path=a.facts_zip, tickers=[t.strip() for t in open(os.path.join(RESEARCH, "spx_members_2010_on.txt")) if t.strip()]))]
        for name, kw in steps:
            print(f"{name}: {sources.run(con, name, **kw):,} rows", flush=True)
        frame_mod.load(con, "sp500", rebuild=True)
        print("ready. Try:  python -m ncc.lab fields")
    elif a.cmd == "sources":
        for k, s in sources.REGISTRY.items():
            print(f"{k:18s} {s['description']}  [{s['known_at_rule']}]")
    elif a.cmd == "ingest":
        kw = {}
        if a.path:
            kw["path"] = a.path
        if a.tickers:
            kw["tickers"] = [t.strip() for t in open(a.tickers) if t.strip()]
        print(f"{a.arg}: {sources.run(con, a.arg, **kw):,} rows")
    elif a.cmd == "status":
        print(con.execute("""SELECT dataset_id, count(*) AS loads, sum(row_count) AS total_rows, max(finished_at) AS last_load
                             FROM meta_load WHERE status = 'done' GROUP BY 1 ORDER BY 1""").df().to_string(index=False))
        for t in ("ref_entity", "ref_security", "fact_price_daily", "raw_xbrl_fact", "fact_observation", "ref_calendar_event", "res_strategy", "res_run"):
            print(f"{t:22s} {con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>12,}")
    elif a.cmd == "fields":
        f = frame_mod.load(con, a.universe)
        print("Monthly company fields (add _l for a year earlier):\n  " + ", ".join(sorted(k for k in f["fields"] if not k.endswith("_l"))))
        print("Daily tables for `event`:\n  " + ", ".join(sorted(f["daily"])) + "   plus monthly('<field>')")
        print("Calendar events for `cal`:\n  " + ", ".join(f["calendar"].columns))
        print("Conditions for --when:\n  " + ", ".join(f["switches"].columns))
    elif a.cmd == "run":
        _run(con, "cross_section", dict(signal=a.arg, neutral=a.neutral, q=a.q, long_only=a.long_only, when=when, cost_bps=a.cost or 10), a)
    elif a.cmd == "event":
        _run(con, "event", dict(flag=a.arg, hold=a.hold, side=a.side, when=when, cost_bps=a.cost or 10), a)
    elif a.cmd == "cal":
        _run(con, "calendar", dict(event=a.arg, before=a.before, after=a.after, side=a.side, when=when, cost_bps=a.cost or 1), a)
    elif a.cmd == "log":
        print(con.execute("""SELECT s.strategy_id AS id, s.kind, r.stage, round(a.value * 100, 1) AS edge_pct, round(t.value, 2) AS t,
                                    round(f.value, 2) AS t_after_factors, s.parent_id AS parent, left(CAST(s.spec AS VARCHAR), 70) AS spec, s.hypothesis
                             FROM res_run r JOIN res_strategy s USING (strategy_id)
                             LEFT JOIN res_run_metric a ON a.run_id = r.run_id AND a.metric = 'alpha'
                             LEFT JOIN res_run_metric t ON t.run_id = r.run_id AND t.metric = 't'
                             LEFT JOIN res_run_metric f ON f.run_id = r.run_id AND f.metric = 'factor_adj_t'
                             ORDER BY r.run_id""").df().to_string(index=False))
        print(con.execute("SELECT * FROM v_tries ORDER BY domain").df().to_string(index=False))
    elif a.cmd == "sql":
        print(con.execute(a.arg).df().to_string(index=False))
    else:
        ap.error(f"unknown command {a.cmd}")


if __name__ == "__main__":
    main()
