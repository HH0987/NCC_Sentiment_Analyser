"""Builds the analysis frame for a universe from the database: aligned tables of prices, fundamentals as known at each
month end, calendars and conditions. This is the one place where database rows become the tables strategies use."""
import os
import pickle

import numpy as np
import pandas as pd

from .. import db

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "research")


def _cache_path(con, universe):
    row = con.execute("PRAGMA database_list").fetchall()
    folder = os.path.dirname(row[0][2]) if row and row[0][2] else CACHE_DIR      # keep the frame next to its database
    return os.path.join(folder, f"frame_{universe}.pkl")


def load(con, universe="sp500", rebuild=False):
    mx = con.execute("SELECT coalesce(max(load_id), 0) FROM meta_load WHERE status = 'done'").fetchone()[0]
    p = _cache_path(con, universe)
    if not rebuild and os.path.isfile(p):
        f = pickle.load(open(p, "rb"))
        if f.get("load_max") == mx:
            return f
    f = build(con, universe)
    f["load_max"] = mx
    pickle.dump(f, open(p, "wb"), protocol=4)
    return f


def build(con, universe="sp500", min_price=5.0, min_adv=2e7):
    sec = con.execute("SELECT security_id, entity_id, ticker FROM v_security").df().drop_duplicates("security_id")
    tick = sec.set_index("security_id")["ticker"]
    ent2tick = sec.drop_duplicates("entity_id").set_index("entity_id")["ticker"]
    name = lambda x: x.rename(columns=tick).loc[:, lambda d: ~d.columns.duplicated()]
    C, O = name(db.price_panel(con, "close_adj")), name(db.price_panel(con, "open_adj"))
    V, PX = name(db.price_panel(con, "volume")), name(db.price_panel(con, "close_raw"))
    C, O = C.mask(C <= 0), O.mask(O <= 0)
    idx = C.index
    adv = (C * V).rolling(60, min_periods=40).median().shift(1)
    uni = (C.shift(1) >= min_price) & (adv >= min_adv) & (C.notna().cumsum().shift(1) >= 250)
    if universe and universe != "all":
        uni = uni & name(db.universe_panel(con, universe, idx)).reindex(columns=C.columns).fillna(False).astype(bool)
    keep = uni.any(axis=0)
    C, O, V, PX, uni = C.loc[:, keep], O.loc[:, keep], V.loc[:, keep], PX.loc[:, keep], uni.loc[:, keep]
    ret = (C / C.shift(1) - 1).mask(lambda x: x > 3)
    mkt = ret.where(uni).mean(axis=1)
    m = pd.Series(idx.month, index=idx)
    me = (m != m.shift(-1)).to_numpy().copy()
    me[-1] = False
    mends = idx[me]
    cols = C.columns

    codes = con.execute("SELECT code FROM ref_metric WHERE subject_type = 'entity' AND kind <> 'daily' ORDER BY code").df()["code"].tolist()
    G = {}
    for code in codes:
        for sfx, ya in (("", False), ("_l", True)):
            x = db.obs_panel(con, code, mends, lag_days=1, year_ago=ya)
            G[code + sfx] = x.rename(columns=ent2tick).loc[:, lambda d_: ~d_.columns.duplicated()].reindex(index=mends, columns=cols)
    g = lambda k: G[k]
    pos = lambda x: x.where(x > 0)
    F = {k: v for k, v in G.items() if not k.endswith("_raw") and not k.endswith("_raw_l")}
    for s in ("", "_l"):
        F["cash" + s] = g("cashsti" + s).combine_first(g("cash_only" + s) + g("sti" + s).fillna(0))
        F["gp" + s] = g("gp_rep" + s).combine_first(g("rev" + s) - g("cogs" + s))
        F["capex" + s] = g("capex_raw" + s).abs()
        F["debt" + s] = (g("ltd" + s).fillna(0) + g("std" + s).fillna(0)).where(g("ltd" + s).notna() | g("std" + s).notna())
        F["da" + s] = g("da_raw" + s).fillna(0)
        F["intexp" + s] = g("intexp_raw" + s).abs()
        F["div" + s], F["buyb" + s], F["isseq" + s] = (g(k + s).abs().fillna(0) for k in ("div_raw", "buyb_raw", "isseq_raw"))
        F["fcf" + s] = g("ocf" + s) - F["capex" + s].fillna(0)
        F["ebitda" + s] = g("opi" + s) + F["da" + s]
        F["netdebt" + s] = F["debt" + s].fillna(0) - F["cash" + s].fillna(0)
        F["dso" + s] = g("rec" + s) / pos(g("rev" + s)) * 365
        F["dio" + s] = g("inv" + s) / pos(g("cogs" + s)) * 365
        F["dpo" + s] = g("ap" + s) / pos(g("cogs" + s)) * 365
        F["ccc" + s] = F["dso" + s] + F["dio" + s].fillna(0) - F["dpo" + s].fillna(0)
        F["nwc" + s] = (g("ca" + s) - F["cash" + s].fillna(0)) - (g("cl" + s) - g("std" + s).fillna(0))
        F["shares" + s] = g("shd_q" + s).combine_first(g("shd" + s)).combine_first(g("shc" + s))
    F["price"] = PX.reindex(index=mends)
    F["mcap"] = pos(F["price"] * F["shares"])
    F["ev"] = pos(F["mcap"] + F["netdebt"])
    F["mom"] = (C.shift(21) / C.shift(252) - 1)[me]
    F["mom6"] = (C.shift(21) / C.shift(126) - 1)[me]
    F["r1m"] = (C / C.shift(21) - 1)[me]
    F["r1w"] = (C / C.shift(5) - 1)[me]
    F["vol"] = ret.rolling(252, min_periods=120).std()[me] * np.sqrt(252)
    F["beta"] = (ret.rolling(252, min_periods=120).cov(mkt).div(mkt.rolling(252, min_periods=120).var(), axis=0))[me]
    F["hi52"] = (C / C.rolling(252, min_periods=120).max())[me]
    F["dollar_volume"] = ((C * V).rolling(60, min_periods=40).median())[me]
    F = {k: v.reindex(index=mends, columns=cols).astype("float32") for k, v in F.items()}

    # daily tables for event strategies: prices plus any daily metric about securities (e.g. fails-to-deliver), dated by known_at
    D = {"ret": ret, "close": C, "open": O, "volume": V, "dollar_volume_60d": adv}
    for code, mid in con.execute("SELECT code, metric_id FROM ref_metric WHERE subject_type = 'security' AND kind = 'daily'").fetchall():
        df = con.execute(f"SELECT known_at AS dt, subject_id, value FROM fact_observation WHERE metric_id = {mid}").df()
        if len(df):
            x = df.pivot_table(index="dt", columns="subject_id", values="value", aggfunc="last")
            x.index = pd.DatetimeIndex(x.index)
            D[code] = name(x).reindex(columns=cols).reindex(idx.union(x.index)).ffill(limit=3).reindex(idx)

    ser = {}
    for code, mid in con.execute("SELECT code, metric_id FROM ref_metric WHERE subject_type = 'series'").fetchall():
        df = con.execute(f"SELECT period_end AS dt, value FROM fact_observation WHERE metric_id = {mid} ORDER BY 1").df()
        if len(df):
            ser[code] = pd.Series(df["value"].to_numpy(), index=pd.DatetimeIndex(df["dt"])).reindex(idx).ffill(limit=5)
    sw = pd.DataFrame(index=idx)
    if {"effr", "tnx", "dxy", "vix"} <= set(ser):
        sw["rates_up"] = (ser["effr"] > ser["effr"].shift(252)).astype(float)
        sw["yields_up"] = (ser["tnx"] > ser["tnx"].shift(126)).astype(float)
        sw["dollar_up"] = (ser["dxy"] > ser["dxy"].shift(63)).astype(float)
        sw["stress"] = (ser["vix"] > ser["vix"].rolling(252).median()).astype(float)
        for a, b in (("rates_down", "rates_up"), ("yields_down", "yields_up"), ("dollar_down", "dollar_up"), ("calm", "stress")):
            sw[a] = 1 - sw[b]
    ev = con.execute("SELECT event_type, dt FROM ref_calendar_event").df()
    cal = pd.DataFrame(False, index=idx, columns=sorted(ev["event_type"].unique()))
    for et, grp in ev.groupby("event_type"):
        cal.loc[cal.index.intersection(pd.DatetimeIndex(grp["dt"])), et] = True
    sectors = db.classification(con, "gics_sector").rename(index=tick)
    sectors = sectors[~sectors.index.duplicated()].reindex(cols).fillna("Other")
    frame = dict(fields=F, daily=D, ret=ret.astype("float32"), uni=uni, uni_m=uni[me], mends=mends, idx=idx, mkt=mkt, sectors=sectors,
                 switches=sw, series=ser, calendar=cal, universe=universe)
    from .engine import Engine
    e = Engine(frame)
    fac = {"momentum": "mom", "value": "rank(ni/mcap) + rank(eq/mcap)", "quality": "gp/at", "size (small)": "neg(mcap)", "low volatility": "neg(vol)"}
    frame["factors"] = pd.DataFrame({k: e.cross_section(dict(signal=v))["gross"] for k, v in fac.items()})
    return frame
