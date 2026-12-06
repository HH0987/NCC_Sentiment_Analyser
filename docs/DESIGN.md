# NCC research system: design

One DuckDB file (`research/ncc.duckdb`) holds all data and the full research record. Code is split so that a new
dataset, a new measurable item, or a new kind of strategy is an addition in one place, never a rewrite.

## Principles
1. **Identity is not a ticker.** Company = entity, listing = security, ticker = a dated label on a security.
2. **Two dates on every fact.** `period_end` says what the number describes. `known_at` says when it became public. Every read is "as of" a date.
3. **Append only.** A restatement is a new row with a later `known_at`. Nothing is overwritten, so any past run can be reproduced.
4. **One narrow fact table.** Fundamentals, rates, fails-to-deliver and text scores all live in `fact_observation`, told apart by `metric_id`. New data adds rows to the metric dictionary, not columns.
5. **Lineage.** Every row carries a `load_id`; every load names its dataset, source file, file hash and code version.
6. **The research record is data.** Strategies, runs, results and the opening of locked periods are tables, and the lock is a primary key.

## Layers
| Layer | Tables | Written by | Read by |
|---|---|---|---|
| meta | `meta_dataset`, `meta_load`, `meta_schema_version` | every source | status, audits |
| ref | `ref_entity`, `ref_security`, `ref_ticker`, `ref_classification`, `ref_universe(_member)`, `ref_metric`, `ref_metric_source`, `ref_series`, `ref_calendar`, `ref_calendar_event` | reference, tickers, membership, sectors, calendar sources | frame builder |
| raw | `raw_xbrl_fact` | `sec_companyfacts` | `normalize` |
| fact | `fact_price_daily`, `fact_observation`, `fact_event`, `fact_document` | sources | frame builder |
| res | `res_domain`, `res_strategy`, `res_run`, `res_run_metric`, `res_run_daily`, `res_stage_ledger` | ledger | log, luck bar |

```mermaid
erDiagram
  ref_entity ||--o{ ref_security : lists
  ref_security ||--o{ ref_ticker : "labelled by (dated)"
  ref_entity ||--o{ ref_classification : "classified (dated)"
  ref_universe ||--o{ ref_universe_member : has
  ref_security ||--o{ ref_universe_member : "member (dated)"
  ref_security ||--o{ fact_price_daily : priced
  ref_metric ||--o{ ref_metric_source : "fed by tags"
  ref_metric ||--o{ fact_observation : measures
  meta_dataset ||--o{ meta_load : loads
  meta_load ||--o{ fact_observation : produced
  raw_xbrl_fact }o--|| meta_load : landed
  res_domain ||--o{ res_strategy : counts
  res_strategy ||--o{ res_run : runs
  res_strategy ||--o{ res_stage_ledger : "opened once"
  res_run ||--o{ res_run_metric : scored
  res_run ||--o{ res_run_daily : returns
```

## The point-in-time read (`db.obs_panel`)
For each requested date: take facts with `known_at <= date - lag`, keep the latest `period_end`, prefer the best source tag
(`src_priority`), then the latest restatement; drop it if older than the metric's `stale_days`. The year-ago value is the
same rule applied to the period one year before. Tests in `tests/test_db.py` pin this behaviour.

## How code maps to tables
| Module | Role | Reads | Writes |
|---|---|---|---|
| `ncc/db/core.py` | connection, schema, all point-in-time SQL | fact, ref | meta |
| `ncc/sources/concepts.py` | the metric dictionary | | (via `reference`) `ref_metric`, `ref_metric_source`, `res_domain` |
| `ncc/sources/loaders.py` | one function per dataset, registered with `@source` | raw files | raw, fact, ref, meta |
| `ncc/research/frame.py` | turns rows into aligned tables for a universe; cached per load | fact, ref | `frame_<universe>.pkl` |
| `ncc/research/engine.py` | strategy kinds: cross_section, event, calendar | frame | |
| `ncc/research/report.py` | the five-part explanation | frame | |
| `ncc/research/ledger.py` | registers strategies, records runs, enforces the lock | res | res |
| `ncc/lab.py` | command line | all | all |

## Extending
- **New measurable item from filings:** add a line to `FUNDAMENTALS` in `concepts.py`; run `ingest reference`, then `ingest normalize`.
- **New dataset:** write a function in `loaders.py` decorated with `@source(...)` that registers its metric(s) and inserts into `fact_observation` (numbers), `fact_event` (dated happenings) or `fact_document` (texts). State its `known_at` rule in the decorator.
- **New calendar:** insert rows into `ref_calendar_event`; it appears as a `cal` event automatically.
- **New strategy kind:** add a method to `Engine` returning `gross`, `net`, `turnover`, `active`; add it to `KINDS` and a command in `lab.py`.
- **New universe:** insert into `ref_universe` and `ref_universe_member`; pass `--universe`.

## Research discipline, enforced by the database
- Strategy id = hash of kind + spec. `parent_id` records what it was changed from.
- Tries are counted per data domain (`v_tries`), including tests made before the lab existed.
- Explore 2012-2019 is free. Check 2020-22 and final 2023-26 each open once per strategy: `res_stage_ledger` has `(strategy_id, stage)` as its key.
- Each run stores the highest `load_id` and the code version it used.

## Known limits (data, not design)
- Only companies listed today are present. `ref_security.delisted_on` and dated `ref_ticker` rows are ready for a source that includes dead companies.
- Sector labels are current ones. `ref_classification` is dated, so a historical source can replace them.
- Fails-to-deliver files must be downloaded from the SEC by hand; the loader takes a folder of them.
- Filing text is modelled (`fact_document`, metric kind `text`) but no text source is written yet.
