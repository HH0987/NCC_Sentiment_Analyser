-- NCC research database (DuckDB). One file, five layers. Conventions:
--   * Nothing is identified by ticker. Companies are entities, listings are securities, tickers are dated labels.
--   * Every fact carries known_at: the first moment it could have been known. Queries ask "as of" a date.
--   * Facts are never updated in place. A restatement is a new row with a later known_at.
--   * Every row traces to a load, every load to a dataset and a source file hash.
--   * A new dataset adds rows to ref_metric (and a loader), not columns or tables.

-- ---------- meta: where data came from
CREATE TABLE IF NOT EXISTS meta_schema_version (version INTEGER PRIMARY KEY, applied_at TIMESTAMP DEFAULT now());
CREATE TABLE IF NOT EXISTS meta_dataset (
    dataset_id   VARCHAR PRIMARY KEY,
    description  VARCHAR NOT NULL,
    source       VARCHAR,
    frequency    VARCHAR,
    known_at_rule VARCHAR NOT NULL          -- how known_at is set for this dataset
);
CREATE SEQUENCE IF NOT EXISTS seq_load START 1;
CREATE TABLE IF NOT EXISTS meta_load (
    load_id      BIGINT PRIMARY KEY DEFAULT nextval('seq_load'),
    dataset_id   VARCHAR NOT NULL REFERENCES meta_dataset(dataset_id),
    started_at   TIMESTAMP DEFAULT now(),
    finished_at  TIMESTAMP,
    source_file  VARCHAR,
    source_sha256 VARCHAR,
    code_version VARCHAR,
    row_count    BIGINT,
    status       VARCHAR DEFAULT 'running'
);

-- ---------- ref: who and what
CREATE SEQUENCE IF NOT EXISTS seq_entity START 1;
CREATE TABLE IF NOT EXISTS ref_entity (
    entity_id    BIGINT PRIMARY KEY DEFAULT nextval('seq_entity'),
    cik          BIGINT UNIQUE,
    name         VARCHAR
);
CREATE SEQUENCE IF NOT EXISTS seq_security START 1;
CREATE TABLE IF NOT EXISTS ref_security (
    security_id  BIGINT PRIMARY KEY DEFAULT nextval('seq_security'),
    entity_id    BIGINT REFERENCES ref_entity(entity_id),
    security_type VARCHAR DEFAULT 'common',
    is_primary   BOOLEAN DEFAULT TRUE,
    delisted_on  DATE                         -- NULL = still listed; filled when a source with dead companies is added
);
CREATE TABLE IF NOT EXISTS ref_ticker (
    security_id  BIGINT NOT NULL REFERENCES ref_security(security_id),
    ticker       VARCHAR NOT NULL,
    valid_from   DATE NOT NULL DEFAULT DATE '1900-01-01',
    valid_to     DATE NOT NULL DEFAULT DATE '9999-12-31',
    source       VARCHAR,
    PRIMARY KEY (ticker, valid_from)
);
CREATE TABLE IF NOT EXISTS ref_classification (
    entity_id    BIGINT NOT NULL REFERENCES ref_entity(entity_id),
    scheme       VARCHAR NOT NULL,            -- gics_sector, is_bank, ...
    value        VARCHAR NOT NULL,
    valid_from   DATE NOT NULL DEFAULT DATE '1900-01-01',
    valid_to     DATE NOT NULL DEFAULT DATE '9999-12-31',
    PRIMARY KEY (entity_id, scheme, valid_from)
);
CREATE TABLE IF NOT EXISTS ref_universe (universe_id VARCHAR PRIMARY KEY, description VARCHAR);
CREATE TABLE IF NOT EXISTS ref_universe_member (
    universe_id  VARCHAR NOT NULL REFERENCES ref_universe(universe_id),
    security_id  BIGINT NOT NULL REFERENCES ref_security(security_id),
    valid_from   DATE NOT NULL,
    valid_to     DATE NOT NULL DEFAULT DATE '9999-12-31',
    PRIMARY KEY (universe_id, security_id, valid_from)
);
CREATE TABLE IF NOT EXISTS ref_series (            -- anything that is not a company: rates, indices, the dollar
    series_id    INTEGER PRIMARY KEY,
    code         VARCHAR UNIQUE NOT NULL,
    name         VARCHAR,
    unit         VARCHAR
);
CREATE TABLE IF NOT EXISTS ref_metric (            -- the dictionary of everything that can be measured
    metric_id    INTEGER PRIMARY KEY,
    code         VARCHAR UNIQUE NOT NULL,
    name         VARCHAR,
    subject_type VARCHAR NOT NULL CHECK (subject_type IN ('entity', 'security', 'series')),
    kind         VARCHAR NOT NULL CHECK (kind IN ('instant', 'flow_annual', 'flow_quarter', 'daily', 'text')),
    unit         VARCHAR,
    dataset_id   VARCHAR REFERENCES meta_dataset(dataset_id),
    stale_days   INTEGER NOT NULL DEFAULT 400  -- a value older than this is treated as missing
);
CREATE TABLE IF NOT EXISTS ref_metric_source (     -- which raw tags feed a metric, in order of preference
    metric_id    INTEGER NOT NULL REFERENCES ref_metric(metric_id),
    source_tag   VARCHAR NOT NULL,
    priority     INTEGER NOT NULL,
    unit         VARCHAR NOT NULL DEFAULT 'USD',
    PRIMARY KEY (metric_id, source_tag)
);
CREATE TABLE IF NOT EXISTS ref_calendar (
    dt           DATE PRIMARY KEY,
    is_trading_day BOOLEAN NOT NULL,
    trading_seq  INTEGER                          -- running count of trading days, for "N days later" arithmetic
);
CREATE TABLE IF NOT EXISTS ref_calendar_event (    -- forced-flow dates: month end, quarter end, option expiry, holidays, tax days
    event_type   VARCHAR NOT NULL,
    dt           DATE NOT NULL,
    known_from   DATE NOT NULL DEFAULT DATE '1900-01-01',   -- most calendars are known years ahead
    attrs        JSON,
    PRIMARY KEY (event_type, dt)
);

-- ---------- raw: landed as received, never edited
CREATE TABLE IF NOT EXISTS raw_xbrl_fact (
    cik BIGINT NOT NULL, tag VARCHAR NOT NULL, unit VARCHAR NOT NULL,
    period_start DATE, period_end DATE NOT NULL, value DOUBLE NOT NULL,
    filed DATE NOT NULL, form VARCHAR, load_id BIGINT NOT NULL
);

-- ---------- fact: cleaned, keyed, point-in-time
CREATE TABLE IF NOT EXISTS fact_price_daily (
    security_id  BIGINT NOT NULL,
    dt           DATE NOT NULL,
    open_adj     DOUBLE,                       -- adjusted for splits and dividends: use for returns
    close_adj    DOUBLE,
    close_raw    DOUBLE,                       -- price as traded that day: use with share counts
    volume       DOUBLE,
    load_id      BIGINT NOT NULL,
    PRIMARY KEY (security_id, dt)
);
CREATE TABLE IF NOT EXISTS fact_observation (      -- one narrow table for fundamentals, macro series, fails-to-deliver, text scores
    subject_type VARCHAR NOT NULL,                 -- entity | security | series
    subject_id   BIGINT NOT NULL,
    metric_id    INTEGER NOT NULL,
    period_start DATE,
    period_end   DATE NOT NULL,                    -- what the number describes
    known_at     DATE NOT NULL,                    -- when it became public
    value        DOUBLE NOT NULL,
    src_priority INTEGER NOT NULL DEFAULT 0,
    load_id      BIGINT NOT NULL,
    PRIMARY KEY (subject_type, subject_id, metric_id, period_end, known_at)
);
CREATE SEQUENCE IF NOT EXISTS seq_event START 1;
CREATE TABLE IF NOT EXISTS fact_event (            -- dated happenings: filings, index changes, threshold breaches
    event_id     BIGINT PRIMARY KEY DEFAULT nextval('seq_event'),
    subject_type VARCHAR NOT NULL,
    subject_id   BIGINT NOT NULL,
    event_type   VARCHAR NOT NULL,
    event_date   DATE NOT NULL,
    known_at     DATE NOT NULL,
    value        DOUBLE,
    attrs        JSON,
    load_id      BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_document (         -- filings and other texts; scores derived from them go in fact_observation
    doc_id       VARCHAR PRIMARY KEY,
    entity_id    BIGINT NOT NULL,
    form         VARCHAR,
    filed        DATE NOT NULL,
    period_end   DATE,
    url          VARCHAR,
    sha256       VARCHAR,
    load_id      BIGINT NOT NULL
);

-- ---------- res: the research record
CREATE TABLE IF NOT EXISTS res_domain (            -- a pool of data on which tries are counted together
    domain       VARCHAR PRIMARY KEY,
    description  VARCHAR,
    prior_tries  INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS res_strategy (
    strategy_id  VARCHAR PRIMARY KEY,              -- hash of kind + spec
    kind         VARCHAR NOT NULL,                 -- cross_section | event | calendar | ...
    spec         JSON NOT NULL,
    domain       VARCHAR NOT NULL REFERENCES res_domain(domain),
    hypothesis   VARCHAR,
    parent_id    VARCHAR,                          -- the strategy this one was changed from
    created_at   TIMESTAMP DEFAULT now()
);
CREATE SEQUENCE IF NOT EXISTS seq_run START 1;
CREATE TABLE IF NOT EXISTS res_run (
    run_id       BIGINT PRIMARY KEY DEFAULT nextval('seq_run'),
    strategy_id  VARCHAR NOT NULL REFERENCES res_strategy(strategy_id),
    stage        VARCHAR NOT NULL CHECK (stage IN ('explore', 'check', 'final')),
    period_start DATE NOT NULL,
    period_end   DATE NOT NULL,
    data_load_max BIGINT,                          -- highest load_id present when the run was made
    code_version VARCHAR,
    created_at   TIMESTAMP DEFAULT now()
);
CREATE TABLE IF NOT EXISTS res_run_metric (run_id BIGINT NOT NULL, metric VARCHAR NOT NULL, value DOUBLE, PRIMARY KEY (run_id, metric));
CREATE TABLE IF NOT EXISTS res_run_daily (run_id BIGINT NOT NULL, dt DATE NOT NULL, gross DOUBLE, net DOUBLE, turnover DOUBLE, PRIMARY KEY (run_id, dt));
CREATE TABLE IF NOT EXISTS res_stage_ledger (      -- the lock: check and final open once per strategy, enforced by the key
    strategy_id  VARCHAR NOT NULL REFERENCES res_strategy(strategy_id),
    stage        VARCHAR NOT NULL CHECK (stage IN ('check', 'final')),
    run_id       BIGINT NOT NULL,
    opened_at    TIMESTAMP DEFAULT now(),
    PRIMARY KEY (strategy_id, stage)
);

-- ---------- views used by every function
CREATE OR REPLACE VIEW v_security AS
SELECT s.security_id, s.entity_id, e.cik, e.name, t.ticker
FROM ref_security s JOIN ref_entity e USING (entity_id)
JOIN ref_ticker t ON t.security_id = s.security_id AND t.valid_to = DATE '9999-12-31';
CREATE OR REPLACE VIEW v_tries AS
SELECT d.domain, n.lab_tries, d.prior_tries, d.prior_tries + n.lab_tries AS total_tries
FROM res_domain d JOIN (SELECT d2.domain, count(DISTINCT s.strategy_id) AS lab_tries
                        FROM res_domain d2 LEFT JOIN res_strategy s ON s.domain = d2.domain GROUP BY d2.domain) n USING (domain);
