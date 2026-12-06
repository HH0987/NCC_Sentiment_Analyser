"""Research database: point-in-time reads must match the reference implementation, and the stage lock must hold."""
import json
import os
import sys
import zipfile

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
duckdb = pytest.importorskip("duckdb")
from ncc import db, sources  # noqa: E402
from ncc.research import ledger  # noqa: E402


def _facts():
    rows = lambda vals: [{"end": f"{y}-12-31", "val": v, "form": "10-K", "filed": f"{y + 1}-02-20"} for y, v in vals]
    flow = lambda vals: [{"start": f"{y}-01-01", "end": f"{y}-12-31", "val": v, "form": "10-K", "filed": f"{y + 1}-02-20"} for y, v in vals]
    assets = rows([(2018, 100.0), (2019, 110.0), (2020, 130.0)])
    assets.append({"end": "2019-12-31", "val": 111.0, "form": "10-K", "filed": "2021-02-20"})            # restated a year later
    assets.append({"end": "2021-03-31", "val": 135.0, "form": "10-Q", "filed": "2021-05-05"})
    return {"facts": {"us-gaap": {"Assets": {"units": {"USD": assets}},
                                  "Revenues": {"units": {"USD": flow([(2018, 50.0), (2019, 55.0)])}},
                                  "SalesRevenueNet": {"units": {"USD": flow([(2019, 999.0), (2020, 60.0)])}}}}}


@pytest.fixture()
def con(tmp_path):
    c = db.connect(str(tmp_path / "t.duckdb"))
    db.init(c)
    sources.run(c, "reference")
    tj = tmp_path / "ct.json"
    tj.write_text(json.dumps({"0": {"cik_str": 77, "ticker": "AAA", "title": "A"}}))
    sources.run(c, "sec_tickers", path=str(tj))
    z = tmp_path / "cf.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("CIK0000000077.json", json.dumps(_facts()))
    sources.run(c, "sec_companyfacts", path=str(z))
    return c


def _v(con, code, date, **kw):
    p = db.obs_panel(con, code, [pd.Timestamp(date)], **kw)
    return float(p.iloc[0, 0]) if p.shape[1] else float("nan")


def test_value_is_unknown_before_it_is_filed(con):
    assert _v(con, "at", "2020-02-20") != 110.0          # filed that day: usable only from the next day
    assert _v(con, "at", "2020-02-21") == 110.0
    assert _v(con, "at", "2020-09-01", year_ago=True) == 100.0


def test_restatement_applies_only_after_it_is_published(con):
    assert _v(con, "at", "2020-09-01") == 110.0                    # the original figure, while it was the only one published
    assert _v(con, "at", "2021-02-21", year_ago=True) == 111.0     # 2020 is now current; its year-ago is the restated 2019
    assert _v(con, "at", "2021-02-21") == 130.0


def test_quarterly_report_supersedes_and_goes_stale(con):
    assert _v(con, "at", "2021-05-06") == 135.0
    assert np.isnan(_v(con, "at", "2022-06-30"))                   # older than the stale limit


def test_preferred_tag_wins_and_fallback_fills(con):
    assert _v(con, "rev", "2020-03-01") == 55.0                    # Revenues preferred over SalesRevenueNet for 2019
    assert _v(con, "rev", "2021-03-01") == 60.0                    # only SalesRevenueNet reports 2020


def test_final_period_opens_once_and_only_after_check(con):
    sid = ledger.register(con, "cross_section", {"signal": "x"}, "large_fundamentals")
    with pytest.raises(SystemExit):
        ledger.may_open(con, sid, "final")
    d = pd.DataFrame({"gross": 0.0, "net": 0.0, "turnover": 0.0}, index=pd.bdate_range("2020-01-01", "2026-12-01"))
    ledger.record(con, sid, "check", {"t": 1.0}, d)
    ledger.may_open(con, sid, "final")
    ledger.record(con, sid, "final", {"t": 1.0}, d)
    with pytest.raises(SystemExit):
        ledger.may_open(con, sid, "final")
    assert ledger.tries(con, "large_fundamentals")[0] == 1


def test_every_fact_traces_to_a_load(con):
    n = con.execute("""SELECT count(*) FROM fact_observation o LEFT JOIN meta_load l USING (load_id) WHERE l.load_id IS NULL""").fetchone()[0]
    assert n == 0
