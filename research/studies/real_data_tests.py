"""Ruthless tests on REAL data (public GitHub mirrors: S&P 500 2013-18, DJIA 2006-17, VIX).

    python research/studies/real_data_tests.py <sp500_csv> <djia_csv> <vix_csv>

Each test states a hypothesis, a pass mark fixed in advance, and a verdict.
Known limits of this data (printed again in the summary): large caps only,
survivors only, no filings, no repo rates, no borrow costs.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # repo root, for ncc

from ncc.costs import abdi_ranaldo_spread  # noqa: E402
from ncc.dislocation import analyse_dislocations  # noqa: E402
from ncc.features import FEATURE_COLUMNS, build_feature_table  # noqa: E402
from ncc.indicators import add_direction_target, add_price_features  # noqa: E402
from ncc.model import _make_estimator  # noqa: E402

RNG = np.random.default_rng(42)
RESULTS = []


def verdict(name, passed, detail):
    RESULTS.append((name, passed, detail))
    print(f"   -> {'PASS' if passed else 'FAIL'}: {detail}\n")


def load_panel(path):
    df = pd.read_csv(path)
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    wide = {c: df.pivot(index="date", columns="name", values=c).sort_index()
            for c in ("open", "high", "low", "close", "volume")}
    # drop tickers with thin history, and mask split-like artefacts
    keep = wide["close"].notna().mean() > 0.95
    wide = {k: v.loc[:, keep] for k, v in wide.items()}
    # Data bugs found on review: these mirrors are NOT adjusted for splits and
    # spin-offs (e.g. DISCA 2-for-1, EBAY/PayPal), and the DJIA file has ~150 open
    # prints outside the day's high-low range. Mask both.
    o, h, l = wide["open"], wide["high"], wide["low"]
    wide["open"] = o.mask((o > h * 1.0001) | (o < l * 0.9999) | (h < l))
    ret = wide["close"].pct_change()
    bad = (ret.abs() > 0.20)
    return wide, ret.mask(bad), int(bad.sum().sum())


def tstat(x):
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else np.nan


def hac_slope(y, x, lags=5):
    """OLS slope of y on x with a Newey-West t-stat."""
    m = ~(np.isnan(y) | np.isnan(x))
    y, x = y[m], x[m]
    X = np.column_stack([np.ones(len(x)), x])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ beta
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for l in range(1, lags + 1):
        w = 1 - l / (lags + 1)
        G = Xu[l:].T @ Xu[:-l]
        S += w * (G + G.T)
    XtX_inv = np.linalg.inv(X.T @ X)
    V = XtX_inv @ S @ XtX_inv
    return beta[1], beta[1] / np.sqrt(V[1, 1])


# ------------------------------------------------------------------ T1
def test_reversal_vs_vix(label, wide, ret, vix):
    print(f"T1 [{label}] Do price snap-backs pay more when the VIX is high?")
    sig = ret.shift(1)                                   # yesterday's return, known at yesterday's close
    dm = sig.sub(sig.mean(axis=1), axis=0)
    w = -dm.div(dm.abs().sum(axis=1) / 2, axis=0)        # $1 long losers, $1 short winners
    naive = (w * ret).sum(axis=1, min_count=20)          # enter at the same close as the signal
    oo = wide["open"].shift(-1) / wide["open"] - 1       # open today -> open tomorrow
    tradable = (w * oo.mask(oo.abs() > 0.4)).sum(axis=1, min_count=20)
    v = vix.reindex(ret.index).shift(1)                  # yesterday's VIX

    for nm, s in (("naive (trade at signal close)", naive), ("tradable (next open)", tradable)):
        s = s.dropna()
        print(f"   {nm:32s} mean {s.mean()*1e4:6.1f} bps/day  t={tstat(s):5.2f}  "
              f"ann.Sharpe {s.mean()/s.std()*np.sqrt(252):5.2f}")
    t = tradable.dropna()
    vv = v.reindex(t.index)
    hi, lo = t[vv >= 20], t[vv < 20]
    print(f"   tradable, VIX>=20: {hi.mean()*1e4:6.1f} bps/day (n={len(hi)}, t={tstat(hi):.2f})   "
          f"VIX<20: {lo.mean()*1e4:6.1f} bps/day (n={len(lo)}, t={tstat(lo):.2f})")
    slope, t_s = hac_slope(t.to_numpy(), vv.to_numpy())
    # placebo: circularly shift the VIX series so its link to dates is broken
    vfull = vv.to_numpy()
    sh = [hac_slope(t.to_numpy(), np.roll(vfull, int(k)))[0]
          for k in RNG.integers(60, len(vfull) - 60, 500)]
    p = float(np.mean(np.array(sh) >= slope))
    print(f"   slope on VIX: {slope*1e4:.2f} bps per VIX point, HAC t={t_s:.2f}, placebo p={p:.3f}")
    turnover = w.diff().abs().sum(axis=1).mean() + 0.0   # $ traded per day per $1 long/$1 short
    be = t.mean() / max(turnover, 1e-9) * 1e4
    print(f"   daily turnover {turnover:.2f}x; break-even cost {be:.1f} bps per $ traded "
          f"(high-VIX days: {hi.mean()/max(turnover,1e-9)*1e4:.1f})")
    ok = (t_s > 2) and (p < 0.05)
    verdict(f"T1 {label}: snap-back return rises with VIX", ok,
            f"slope t={t_s:.2f}, placebo p={p:.3f}; pass mark t>2 and p<0.05")
    return t


# ------------------------------------------------------------------ T2
def test_event_reversion(label, wide, ret, vix):
    print(f"T2 [{label}] After a 3-sigma one-day move, does the price come back (entry next open)?")
    adj = ret.sub(ret.mean(axis=1), axis=0)
    vol = adj.rolling(60, min_periods=40).std().shift(1)
    z = adj / vol
    o1 = wide["open"].shift(-1)
    out = {}
    for k in (1, 3, 5):
        f = wide["close"].shift(-k) / o1 - 1
        f = f.mask(f.abs() > 0.5)
        out[k] = f.sub(f.mean(axis=1), axis=0)           # market-adjusted
    v = vix.reindex(ret.index)
    rows = []
    for side, mask, sign in (("drop", z < -3, 1), ("jump", z > 3, -1)):
        for regime, days in (("all days", v.notna()), ("VIX>=20", v >= 20), ("VIX<20", v < 20)):
            m = mask & days.to_numpy()[:, None]
            for k in (1, 3, 5):
                daily = (out[k].where(m) * sign).mean(axis=1).dropna()   # one obs per event day
                rows.append((side, regime, k, int(m.sum().sum()), daily.mean() * 1e4, tstat(daily)))
    res = pd.DataFrame(rows, columns=["event", "regime", "hold_days", "n_events", "fade_bps", "t"])
    print(res.to_string(index=False, float_format=lambda x: f"{x:7.1f}"))
    base = res[(res.regime == "all days") & (res.hold_days == 3)]
    best = base.fade_bps.max()
    ok = bool(((base.fade_bps > 15) & (base.t > 2)).any())
    verdict(f"T2 {label}: fading 3-sigma moves earns >15 bps over 3 days", ok,
            f"best 3-day fade {best:.1f} bps; pass mark >15 bps (a large-cap round trip) with t>2")
    hi = res[(res.regime == "VIX>=20") & (res.hold_days == 3)].fade_bps.mean()
    lo = res[(res.regime == "VIX<20") & (res.hold_days == 3)].fade_bps.mean()
    hit = res[(res.regime == "VIX>=20") & (res.hold_days == 3)]
    ok2 = bool((hi > lo) and (hit.t > 2).any())
    verdict(f"T2 {label}: fade is stronger on stressed days", ok2,
            f"3-day fade VIX>=20: {hi:.1f} bps vs VIX<20: {lo:.1f} bps; pass mark higher and t>2")


# ------------------------------------------------------------------ T3 / T4
def frame_for(wide, tkr, shuffle=False):
    df = pd.DataFrame({"Open": wide["open"][tkr], "High": wide["high"][tkr], "Low": wide["low"][tkr],
                       "Close": wide["close"][tkr], "Volume": wide["volume"][tkr]}).dropna()
    if shuffle:  # destroy all time structure but keep each day's own shape
        lr = np.log(df["Close"]).diff().fillna(0).to_numpy()
        perm = RNG.permutation(len(df))
        rel = df[["Open", "High", "Low"]].div(df["Close"], axis=0).to_numpy()[perm]
        close = df["Close"].iloc[0] * np.exp(np.cumsum(lr[perm]))
        df = pd.DataFrame({"Open": rel[:, 0] * close, "High": rel[:, 1] * close, "Low": rel[:, 2] * close,
                           "Close": close, "Volume": df["Volume"].to_numpy()[perm]}, index=df.index)
    df.index.name = "date"
    df = add_direction_target(add_price_features(df))
    df["ticker"] = tkr
    return df


def test_direction(label, wide, tickers, shuffle=False):
    tag = "T4 placebo (time-shuffled prices)" if shuffle else "T3"
    print(f"{tag} [{label}] Does the direction model beat always-guess-the-majority, on unseen days?")
    table = build_feature_table(pd.concat([frame_for(wide, t, shuffle) for t in tickers]), pd.DataFrame())
    table = table.replace([np.inf, -np.inf], np.nan).dropna(subset=FEATURE_COLUMNS)
    cut = table["date"].quantile(0.8)
    tr, te = table[table.date <= cut], table[table.date > cut]
    lifts = {}
    for kind in ("logistic", "forest"):
        est = _make_estimator(kind).fit(tr[FEATURE_COLUMNS].to_numpy(), tr["target_up"].astype(int))
        pred = est.predict(te[FEATURE_COLUMNS].to_numpy())
        maj = int(round(tr["target_up"].mean()))
        d = pd.DataFrame({"date": te["date"].to_numpy(),
                          "model": (pred == te["target_up"].to_numpy()).astype(float),
                          "base": (maj == te["target_up"].to_numpy()).astype(float)})
        daily = d.groupby("date").mean()
        lift = daily["model"] - daily["base"]
        lifts[kind] = (d.model.mean(), d.base.mean(), lift.mean(), tstat(lift))
        print(f"   {kind:8s} accuracy {d.model.mean():.4f}  baseline {d.base.mean():.4f}  "
              f"lift {lift.mean()*100:+.2f} pts  t={tstat(lift):.2f}  (test rows {len(te)})")
    best = max(lifts.values(), key=lambda x: x[2])
    if shuffle:
        verdict(f"T4 {label}: harness finds nothing in shuffled prices", abs(best[3]) < 2,
                f"best lift {best[2]*100:+.2f} pts, t={best[3]:.2f}; pass mark |t|<2")
    else:
        verdict(f"T3 {label}: direction model beats baseline", best[3] > 2 and best[2] > 0.005,
                f"best lift {best[2]*100:+.2f} pts, t={best[3]:.2f}; pass mark >0.5 pts with t>2")


# ------------------------------------------------------------------ T5
def test_dislocation_code(label, wide, tickers):
    print(f"T5 [{label}] Does our dislocation module's reversion model beat the base rate, per stock?")
    for kind in ("tree", "gbt"):
        lifts = []
        for t in tickers:
            tab = build_feature_table(frame_for(wide, t), pd.DataFrame())
            tab = tab.replace([np.inf, -np.inf], np.nan).dropna(subset=["return_1d"])
            try:
                _, rep = analyse_dislocations(tab, kind=kind)
            except Exception:
                rep = None
            if rep is not None:
                lifts.append(rep.lift_vs_base)
        lifts = np.array(lifts)
        print(f"   {kind:5s} stocks evaluated {len(lifts)}  mean lift {lifts.mean()*100:+.2f} pts  "
              f"t={tstat(lifts):.2f}  share of stocks with lift>0: {np.mean(lifts > 0):.0%}")
    verdict(f"T5 {label}: reversion classifier beats base rate", tstat(lifts) > 2 and lifts.mean() > 0.01,
            f"gbt mean lift {lifts.mean()*100:+.2f} pts, t={tstat(lifts):.2f}; pass mark >1 pt with t>2")


# ------------------------------------------------------------------ T6
def test_spread_estimator(label, wide):
    print(f"T6 [{label}] Is our daily-data spread estimate believable for large caps?")
    meds = []
    for t in wide["close"].columns[:200]:
        s = abdi_ranaldo_spread(wide["high"][t], wide["low"][t], wide["close"][t]).dropna()
        if len(s):
            meds.append(s.median() * 1e4)
    med = float(np.median(meds))
    print(f"   median estimated spread across {len(meds)} large caps: {med:.0f} bps "
          f"(true quoted spreads for such names are typically a few bps)")
    verdict(f"T6 {label}: spread estimator within 10 bps for large caps", med < 10,
            f"estimate {med:.0f} bps; pass mark <10 bps")


def main(sp_path, dj_path, vix_path):
    vix = pd.read_csv(vix_path, parse_dates=["DATE"]).set_index("DATE")["CLOSE"]
    sp, sp_ret, sp_bad = load_panel(sp_path)
    dj, dj_ret, dj_bad = load_panel(dj_path)
    print(f"S&P 500 panel: {sp_ret.shape[1]} stocks, {sp_ret.index[0].date()} to {sp_ret.index[-1].date()} "
          f"({sp_bad} split-like returns masked)")
    print(f"DJIA panel:    {dj_ret.shape[1]} stocks, {dj_ret.index[0].date()} to {dj_ret.index[-1].date()} "
          f"({dj_bad} masked)\n")

    test_reversal_vs_vix("S&P 2013-18", sp, sp_ret, vix)
    test_reversal_vs_vix("DJIA 2006-17", dj, dj_ret, vix)
    test_event_reversion("S&P 2013-18", sp, sp_ret, vix)
    test_event_reversion("DJIA 2006-17", dj, dj_ret, vix)
    names = list(RNG.choice(sp_ret.columns, 120, replace=False))
    test_direction("S&P, 120 stocks", sp, names)
    test_direction("S&P, 120 stocks", sp, names, shuffle=True)
    test_dislocation_code("S&P, 80 stocks", sp, names[:80])
    test_spread_estimator("S&P", sp)

    print("=" * 78)
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'}  {name}\n      {detail}")
    print("=" * 78)
    print("Limits: large caps only, survivors only, no news filter, no filings, no repo data,\n"
          "no borrow costs. The cash-need fade and the repo signals are NOT tested here.")


if __name__ == "__main__":
    main(*sys.argv[1:4])
