"""Data sources. Each source is one function registered with @source; `python -m ncc.lab ingest <name>` runs it.
To add a dataset: write a function that turns the raw file into rows for fact_observation, fact_event or fact_price_daily,
register its metrics with db.register_metric, and decorate it. Nothing else in the system needs to change."""
REGISTRY = {}


def source(name, dataset_id, description, known_at_rule, frequency="irregular", origin=""):
    def wrap(fn):
        REGISTRY[name] = dict(fn=fn, dataset_id=dataset_id, description=description, known_at_rule=known_at_rule, frequency=frequency, origin=origin)
        return fn
    return wrap


def register_datasets(con):
    """Every source declares its dataset up front, so facts can always be traced to one."""
    for s in REGISTRY.values():
        con.execute("INSERT INTO meta_dataset VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                    [s["dataset_id"], s["description"], s["origin"], s["frequency"], s["known_at_rule"]])
    con.execute("INSERT INTO meta_dataset VALUES ('macro', 'Rates, yields, dollar, volatility', 'NY Fed, Yahoo', 'daily', 'known_at = the day') ON CONFLICT DO NOTHING")


def run(con, name, **kw):
    if name not in REGISTRY:
        raise SystemExit(f"Unknown source '{name}'. Available: {', '.join(REGISTRY)}")
    register_datasets(con)
    return REGISTRY[name]["fn"](con, **kw)


from . import loaders  # noqa: E402,F401  (registers the built-in sources)
