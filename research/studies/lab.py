"""Strategy lab: test one idea, see why it did what it did, change it, test again.

    python research/studies/lab.py --build                      (once: prepares the data store from the saved cache)
    python research/studies/lab.py "rank(fcf/mcap) + rank(mom)" --note "cheap and rising"
    python research/studies/lab.py "fcf/mcap" --neutral --when yields_up
    python research/studies/lab.py --fields                     (list everything a signal can use)
    python research/studies/lab.py --log                        (every attempt so far)
    python research/studies/lab.py "<signal>" --check           (show 2020-22 for this exact strategy)
    python research/studies/lab.py "<signal>" --final           (open 2023-26 once for this exact strategy)

A signal is a formula over monthly company data: higher value = buy, lower = sell short.
A formula starting with a minus sign must be written neg(...), e.g. neg(ccc).
Helpers: rank(x) across all companies, srank(x) within sector, z(x), neg/abs/log, where(cond, x), top(x, share).
Iterate on EXPLORE (2012-2019). CHECK (2020-22) and FINAL (2023-26) are deliberately harder to open.
"""
import argparse
import csv
import datetime
import hashlib
import os
import pickle
import sys
from statistics import NormalDist

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
STORE = os.path.join(HERE, "lab_store_large.pkl")
LOG = os.path.join(HERE, "lab_log.csv")
RUNS = os.path.join(HERE, "lab_runs")
PERIODS = {"explore": ("2012-01-01", "2019-12-31"), "check": ("2020-01-01", "2022-12-31"), "final": ("2023-01-01", "2026-12-31")}
PRIOR_TRIES = 240      # fundamentals strategies already tested on this same data before the lab existed (PREREG6-8)
SWITCHES = ("rates_up", "rates_down", "yields_up", "yields_down", "dollar_up", "dollar_down", "stress", "calm")


def nw_t(x, lags=5):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 30 or x.std() == 0:
        return 0.0
    d = x - x.mean()
    var = d @ d / n
    for l in range(1, lags + 1):
        var += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return float(x.mean() / np.sqrt(max(var, 1e-18) / n))


# ------------------------------------------------------------------ store
def build_store():
    import battery_fund as bf
    from battery import Data
    O, C, V, px, missing, macro, panels = pickle.load(open(os.path.join(HERE, "cache_fund.pkl"), "rb"))
    d = Data(O, C, V)
    d.uni = d.uni & bf.membership(d.C.index, d.C.columns)
    C, ret = d.C, d.ret
    idx, me = C.index, d.month_end
    mends = idx[me]
    P = bf.stack(panels, mends, C.columns)
    g = lambda k: P[k]
    pos = lambda x: x.where(x > 0)
    F = {}
    raw = ["at", "lt", "eq", "ca", "cl", "rec", "inv", "ap", "rev", "cogs", "opi", "ni", "ocf", "ltd", "std", "gw", "intan", "ppe",
           "defrev", "tax", "taxpaid", "pretax", "pretax_f", "fxgl", "rd", "sga", "revolver", "allow", "rev_q", "ni_q", "opi_q", "gp_q"]
    for k in raw:
        F[k], F[k + "_l"] = g(k), g(k + "_l")
    for sfx in ("", "_l"):
        F["cash" + sfx] = g("cashsti" + sfx).combine_first(g("cash" + sfx) + g("sti" + sfx).fillna(0))
        F["gp" + sfx] = g("gp" + sfx).combine_first(g("rev" + sfx) - g("cogs" + sfx))
        F["capex" + sfx] = g("capex" + sfx).abs()
        F["debt" + sfx] = (g("ltd" + sfx).fillna(0) + g("std" + sfx).fillna(0)).where(g("ltd" + sfx).notna() | g("std" + sfx).notna())
        F["da" + sfx] = g("da" + sfx).fillna(0)
        F["intexp" + sfx] = g("intexp" + sfx).abs()
        F["div" + sfx] = g("div" + sfx).abs().fillna(0)
        F["buyb" + sfx] = g("buyb" + sfx).abs().fillna(0)
        F["isseq" + sfx] = g("isseq" + sfx).abs().fillna(0)
        F["fcf" + sfx] = g("ocf" + sfx) - F["capex" + sfx].fillna(0)
        F["ebitda" + sfx] = g("opi" + sfx) + F["da" + sfx]
        F["netdebt" + sfx] = F["debt" + sfx].fillna(0) - F["cash" + sfx].fillna(0)
        F["dso" + sfx] = g("rec" + sfx) / pos(g("rev" + sfx)) * 365
        F["dio" + sfx] = g("inv" + sfx) / pos(g("cogs" + sfx)) * 365
        F["dpo" + sfx] = g("ap" + sfx) / pos(g("cogs" + sfx)) * 365
        F["ccc" + sfx] = F["dso" + sfx] + F["dio" + sfx].fillna(0) - F["dpo" + sfx].fillna(0)
        F["nwc" + sfx] = (g("ca" + sfx) - F["cash" + sfx].fillna(0)) - (g("cl" + sfx) - g("std" + sfx).fillna(0))
        F["shares" + sfx] = g("shd_q" + sfx).combine_first(g("shd" + sfx)).combine_first(g("shc" + sfx))
    F["price"] = px.reindex(index=mends, columns=C.columns)
    F["mcap"] = pos(F["price"] * F["shares"])
    F["ev"] = pos(F["mcap"] + F["netdebt"])
    F["filing_delay"] = ((P["ni_filed"] - P["ni_end"]) / pd.Timedelta(days=1)).where(lambda x: (x > 10) & (x < 200))
    mkt = ret.where(d.uni).mean(axis=1)
    F["mom"] = (C.shift(21) / C.shift(252) - 1)[me]
    F["mom6"] = (C.shift(21) / C.shift(126) - 1)[me]
    F["r1m"] = (C / C.shift(21) - 1)[me]
    F["r1w"] = (C / C.shift(5) - 1)[me]
    F["vol"] = ret.rolling(252, min_periods=120).std()[me] * np.sqrt(252)
    F["beta"] = (ret.rolling(252, min_periods=120).cov(mkt).div(mkt.rolling(252, min_periods=120).var(), axis=0))[me]
    F["hi52"] = (C / C.rolling(252, min_periods=120).max())[me]
    F["dollar_volume"] = ((C * d.V).rolling(60, min_periods=40).median())[me]
    F = {k: v.reindex(index=mends, columns=C.columns).astype("float32") for k, v in F.items()}
    sectors = pd.read_csv(os.path.join(HERE, "data", "spx_sectors.csv")).set_index("ticker")["sector"].reindex(C.columns).fillna("Other")
    effr, dxy, vix, tnx = (macro[k].reindex(idx) for k in ("effr", "dxy", "vix", "tnx"))
    sw = pd.DataFrame({"rates_up": effr > effr.shift(252), "yields_up": tnx > tnx.shift(126), "dollar_up": dxy > dxy.shift(63),
                       "stress": vix > vix.rolling(252).median()}).astype(float)
    sw["rates_down"], sw["yields_down"], sw["dollar_down"], sw["calm"] = 1 - sw.rates_up, 1 - sw.yields_up, 1 - sw.dollar_up, 1 - sw.stress
    store = dict(fields=F, ret=ret.astype("float32"), uni=d.uni, uni_m=d.uni[me], mends=mends, idx=idx, mkt=mkt, sectors=sectors,
                 switches=sw, built=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"))
    eng = Engine(store)
    fac = {"momentum": "mom", "value": "rank(ni/mcap) + rank(eq/mcap)", "quality": "gp/at", "size (small)": "-mcap", "low volatility": "-vol"}
    store["factors"] = pd.DataFrame({k: eng.portfolio(eng.signal(v), 0.2)[0] for k, v in fac.items()})
    pickle.dump(store, open(STORE, "wb"), protocol=4)
    print(f"store built: {len(F)} fields, {C.shape[1]} companies, {mends[0].date()} to {mends[-1].date()}, {os.path.getsize(STORE) // 2**20} MB")


# ------------------------------------------------------------------ engine
class Engine:
    def __init__(self, s):
        self.s = s
        self.F, self.ret, self.uni_m, self.mends, self.idx = s["fields"], s["ret"].astype("float64"), s["uni_m"], s["mends"], s["idx"]
        self.mkt, self.sectors = s["mkt"], s["sectors"]

    def _within(self, x):
        r = x.T.groupby(self.sectors).rank(pct=True).T
        n = x.notna().T.groupby(self.sectors).transform("sum").T
        return r.where(n >= 5)

    def signal(self, expr):
        U = self.uni_m
        ns = {k: v.astype("float64") for k, v in self.F.items()}
        ns.update(rank=lambda x: x.where(U).rank(axis=1, pct=True), srank=lambda x: self._within(x.where(U)),
                  z=lambda x: x.where(U).sub(x.where(U).mean(axis=1), axis=0).div(x.where(U).std(axis=1), axis=0).clip(-3, 3),
                  neg=lambda x: -x, abs=lambda x: x.abs(), log=lambda x: np.log(x.where(x > 0)),
                  where=lambda c, x: x.where(c), pos=lambda x: x.where(x > 0),
                  top=lambda x, share=0.5: x.where(U).rank(axis=1, pct=True) >= 1 - share, np=np)
        out = eval(expr, {"__builtins__": {}}, ns)
        if not isinstance(out, pd.DataFrame):
            raise SystemExit("The formula must produce a table of company values (use the field names; see --fields).")
        return out.replace([np.inf, -np.inf], np.nan).where(U)

    def weights(self, sig, q, long_only=False):
        r = sig.rank(axis=1, pct=True)
        L, S = (r >= 1 - q).astype(float), (r <= q).astype(float)
        ok = (L.sum(axis=1) >= 10) & (S.sum(axis=1) >= 10)
        wl = L.div(L.sum(axis=1), axis=0)
        if long_only:
            base = self.uni_m.astype(float)
            ws = base.div(base.sum(axis=1), axis=0)
        else:
            ws = S.div(S.sum(axis=1), axis=0)
        return wl.where(ok, 0.0).fillna(0.0), ws.where(ok, 0.0).fillna(0.0), r

    def _daily(self, w_m):
        return w_m.reindex(self.idx, method="ffill", limit=25).fillna(0.0).shift(2).fillna(0.0)

    def portfolio(self, sig, q, long_only=False, cost=0.0010, when=None):
        wl, ws, r = self.weights(sig, q, long_only)
        hl, hs = self._daily(wl), self._daily(ws)
        R = self.ret.fillna(0.0)
        gl, gs = (hl * R).sum(axis=1), (hs * R).sum(axis=1)
        h = hl - hs
        turn = (h - h.shift(1)).abs().sum(axis=1)
        k = pd.Series(1.0, index=self.idx)
        if when:
            for name in when:
                k = k * self.s["switches"][name].shift(2).fillna(0)
        gross = (gl - gs) * k
        costs = turn * cost * k + (0 if long_only else hs.sum(axis=1) * 0.005 / 252) * k
        return gross, gross - costs, turn * k, gl * k, gs * k, h, r, k


def stats(net, mkt, period):
    n, m = net.loc[period[0]:period[1]].fillna(0), mkt.loc[period[0]:period[1]].fillna(0)
    if len(n) < 60:
        return None
    X = np.column_stack([np.ones(len(m)), m.to_numpy()])
    b = np.linalg.lstsq(X, n.to_numpy(), rcond=None)[0]
    a = n.to_numpy() - b[1] * m.to_numpy()
    yr = pd.Series(a, index=n.index).groupby(n.index.year).sum()
    cum = (1 + n).cumprod()
    return dict(alpha=a.mean() * 252, t=nw_t(a), beta=b[1], ret=n.mean() * 252, sharpe=(n.mean() / n.std() * np.sqrt(252)) if n.std() > 0 else 0.0,
                dd=float((cum / cum.cummax() - 1).min()), years=yr, a=pd.Series(a, index=n.index))


def attempts():
    if not os.path.isfile(LOG):
        return []
    return list(csv.DictReader(open(LOG, encoding="utf-8")))


def bar(n):
    return NormalDist().inv_cdf(1 - 0.025 / max(n, 1))


def run(args):
    if not os.path.isfile(STORE):
        raise SystemExit("No data store yet. Run:  python research/studies/lab.py --build")
    s = pickle.load(open(STORE, "rb"))
    e = Engine(s)
    expr = args.signal.strip()
    full = f"srank({expr})" if args.neutral else expr
    when = [w for w in (args.when or "").split(",") if w]
    for w in when:
        if w not in SWITCHES:
            raise SystemExit(f"Unknown switch '{w}'. Choose from: {', '.join(SWITCHES)}")
    spec = f"{full} | q={args.q} | long_only={args.long_only} | when={','.join(when)} | cost={args.cost}"
    hid = hashlib.sha1(spec.encode()).hexdigest()[:8]
    prev = attempts()
    stage = "final" if args.final else "check" if args.check else "explore"
    if stage == "final":
        if any(r["id"] == hid and r["stage"] == "final" for r in prev):
            raise SystemExit("FINAL (2023-26) has already been opened for this exact strategy. It opens once.")
        if not any(r["id"] == hid and r["stage"] == "check" for r in prev):
            raise SystemExit("Run this exact strategy with --check (2020-22) before --final.")
    sig = e.signal(full)
    gross, net, turn, gl, gs, h, r, k = e.portfolio(sig, args.q, args.long_only, args.cost / 1e4, when)
    P = PERIODS[stage]
    st = stats(net, e.mkt, P)
    sg = stats(gross, e.mkt, P)
    ids = {r_["id"] for r_ in prev} | {hid}
    n_try = len(ids)
    tb = bar(n_try + PRIOR_TRIES)
    sl = slice(P[0], P[1])
    out = []
    A = out.append
    A(f"STRATEGY {hid}  [{stage.upper()} {P[0][:4]}-{P[1][:4]}]  attempt {n_try} in this lab")
    A(f"  signal: {full}" + (f"   only when: {', '.join(when)}" if when else "") + ("   long-only vs market" if args.long_only else ""))
    A("")
    A("1. RESULT (after costs, market exposure removed)")
    A(f"  edge {st['alpha']*100:+.1f}% a year, t = {st['t']:.2f}   |  before costs {sg['alpha']*100:+.1f}%  |  Sharpe {st['sharpe']:.2f}  |  worst drawdown {st['dd']*100:.0f}%")
    A(f"  by year: " + "  ".join(f"{y}:{v*100:+.0f}" for y, v in st["years"].items()) + f"   ({int((st['years'] > 0).sum())} of {len(st['years'])} positive)")
    tpy = turn.loc[sl].mean() * 252 / 2
    A(f"  turnover {tpy:.1f}x a year, cost drag {(sg['alpha']-st['alpha'])*100:.1f}% a year, market beta {st['beta']:+.2f}, invested {k.loc[sl].mean()*100:.0f}% of days")
    A("")
    A("2. WHERE IT COMES FROM")
    m = e.mkt.loc[sl].fillna(0)
    la, sa = (gl.loc[sl] - m * k.loc[sl]).mean() * 252, (m * k.loc[sl] - gs.loc[sl]).mean() * 252
    if args.long_only:
        A(f"  long-only: the bought fifth beat the average company by {la*100:+.1f}% a year (before costs)")
    else:
        A(f"  buy side beat the average company by {la*100:+.1f}% a year; sell side lagged it by {sa*100:+.1f}% (before costs)")
    R = e.ret.fillna(0.0)
    lad = []
    for lo, hi in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.0001)):
        mem = ((r > lo) & (r <= hi)) if lo > 0 else (r <= hi)
        mem = mem.astype(float)
        w = e._daily(mem.div(mem.sum(axis=1).clip(lower=1), axis=0))
        lad.append((((w * R).sum(axis=1) - e.mkt.fillna(0)) * k).loc[sl].mean() * 252 * 100)
    mono = all(lad[i] <= lad[i + 1] for i in range(4))
    A("  ladder, lowest fifth to highest (vs average, % a year): " + "  ".join(f"{x:+.1f}" for x in lad) + ("   steady climb" if mono else "   not a steady climb"))
    sec = {}
    for name in e.sectors.unique():
        cols = e.sectors.index[e.sectors == name]
        sec[name] = float(((h[cols] * R[cols]).sum(axis=1) * k).loc[sl].mean() * 252 * 100)
    so = sorted(sec.items(), key=lambda x: x[1])
    expo = {name: float(h[e.sectors.index[e.sectors == name]].sum(axis=1).loc[sl].mean()) for name in sec}
    eo = sorted(expo.items(), key=lambda x: x[1])
    A(f"  sectors adding most: {so[-1][0]} {so[-1][1]:+.1f}, {so[-2][0]} {so[-2][1]:+.1f};  costing most: {so[0][0]} {so[0][1]:+.1f}, {so[1][0]} {so[1][1]:+.1f}")
    A(f"  sector tilt: most bought {eo[-1][0]} ({eo[-1][1]*100:+.0f}%), most sold {eo[0][0]} ({eo[0][1]*100:+.0f}%)")
    a = st["a"]
    sw = s["switches"].shift(2).reindex(a.index)
    reg = []
    for name, lab in (("stress", "stressed/calm markets"), ("rates_up", "rates rising/falling"), ("yields_up", "bond yields rising/falling"), ("dollar_up", "dollar rising/falling")):
        on, off = a[sw[name] == 1].mean() * 252 * 100, a[sw[name] == 0].mean() * 252 * 100
        reg.append(f"{lab} {on:+.1f}/{off:+.1f}")
    A("  conditions (% a year): " + ";  ".join(reg))
    mu, md = a[m > 0].mean() * 252 * 100, a[m <= 0].mean() * 252 * 100
    A(f"  on days the market rose {mu:+.1f}, on days it fell {md:+.1f}")
    A("")
    A("3. WHAT IT REALLY IS (overlap with well-known strategies)")
    fac = s["factors"].loc[sl].fillna(0)
    y = net.loc[sl].fillna(0).to_numpy()
    X = np.column_stack([np.ones(len(y)), m.to_numpy(), fac.to_numpy()])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X[:, 1:] @ b[1:]
    corr = {c: float(np.corrcoef(y, fac[c].to_numpy())[0, 1]) if y.std() > 0 else 0.0 for c in fac}
    co = sorted(corr.items(), key=lambda x: -abs(x[1]))
    A("  moves with: " + ", ".join(f"{c} {v:+.2f}" for c, v in co[:3]) + "   (1.00 = identical, 0 = unrelated)")
    A(f"  edge left after removing market, momentum, value, quality, size and low-volatility: {resid.mean()*252*100:+.1f}% a year, t = {nw_t(resid):.2f}")
    os.makedirs(RUNS, exist_ok=True)
    best = None
    for fn in os.listdir(RUNS):
        if fn.endswith(".npy") and not fn.startswith(hid):
            o = np.load(os.path.join(RUNS, fn))
            full_net = net.fillna(0).to_numpy()
            if len(o) == len(full_net) and o.std() > 0 and full_net.std() > 0:
                c = float(np.corrcoef(o, full_net)[0, 1])
                if best is None or abs(c) > abs(best[1]):
                    best = (fn[:8], c)
    if best and abs(best[1]) >= 0.5:
        A(f"  closest earlier attempt: {best[0]} (correlation {best[1]:+.2f})" + ("  - essentially the same bet" if abs(best[1]) > 0.85 else ""))
    np.save(os.path.join(RUNS, hid + ".npy"), net.fillna(0).to_numpy().astype("float32"))
    A("")
    A("4. HEALTH")
    cov = sig.loc[sl].notna().sum(axis=1).mean()
    un = e.uni_m.loc[sl].sum(axis=1).mean()
    ac = float(np.nanmean([r.iloc[i].corr(r.iloc[i - 12]) for i in range(12, len(r)) if P[0] <= str(r.index[i].date()) <= P[1]]))
    A(f"  companies with a value: {cov:.0f} of {un:.0f} a month;  signal stability over a year: {ac:.2f} (1 = same ranking, 0 = reshuffled)")
    last = sig.dropna(how="all").iloc[-1].dropna().sort_values()
    if len(last) >= 10:
        A(f"  today it would buy: {', '.join(last.index[-5:][::-1])};  sell: {', '.join(last.index[:5])}")
    A("")
    A("5. HONESTY METER")
    A(f"  {n_try} strategies tried in this lab, plus {PRIOR_TRIES} tested on the same data before it. With that many, luck alone reaches t = {tb:.2f}. This one: t = {st['t']:.2f} -> "
      + ("ABOVE the luck bar" if st["t"] >= tb else "below the luck bar"))
    if stage == "explore":
        A("  Practice period. Worth a --check if: t >= 2 here, a steady ladder, most years positive, and edge left in section 3.")
    elif stage == "check":
        ex = stats(net, e.mkt, PERIODS["explore"])
        A(f"  explore was {ex['alpha']*100:+.1f}% (t = {ex['t']:.2f}); check is {st['alpha']*100:+.1f}% (t = {st['t']:.2f}). Same sign and t >= 1.5 here earns a --final.")
    else:
        A(f"  FINAL result, opened once: {'PASS' if st['t'] >= 2.0 and (st['years'] > 0).sum() >= 3 else 'FAIL'} (needs t >= 2.0 and 3 of 4 years positive).")
    print("\n".join(out))
    new = not os.path.isfile(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "id", "stage", "signal", "options", "alpha_pct", "t", "gross_alpha_pct", "factor_adj_t", "years_pos", "note"])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"), hid, stage, full, spec.split(" | ", 1)[1], f"{st['alpha']*100:.2f}",
                    f"{st['t']:.2f}", f"{sg['alpha']*100:.2f}", f"{nw_t(resid):.2f}", f"{int((st['years'] > 0).sum())}/{len(st['years'])}", args.note])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("signal", nargs="?")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--fields", action="store_true")
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--neutral", action="store_true", help="rank within sector")
    ap.add_argument("--long-only", action="store_true", help="buy the top group against the average company; no short selling")
    ap.add_argument("--q", type=float, default=0.2, help="share of companies on each side (default a fifth)")
    ap.add_argument("--when", default="", help="hold only when: " + ", ".join(SWITCHES) + " (comma-separated)")
    ap.add_argument("--cost", type=float, default=10.0, help="trading cost each way, basis points")
    ap.add_argument("--note", default="", help="why you are trying this")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args()
    if a.build:
        return build_store()
    if a.fields:
        s = pickle.load(open(STORE, "rb"))
        f = sorted(k for k in s["fields"] if not k.endswith("_l"))
        print("Fields (add _l for the value a year earlier where it exists):\n  " + ", ".join(f))
        print("Switches for --when: " + ", ".join(SWITCHES))
        return
    if a.log:
        rows = attempts()
        print(f"{len({r['id'] for r in rows})} strategies, {len(rows)} runs (plus {PRIOR_TRIES} earlier tests). Luck bar now: t = {bar(len({r['id'] for r in rows}) + PRIOR_TRIES):.2f}\n")
        for r in rows:
            print(f"{r['id']} {r['stage']:8s} edge {float(r['alpha_pct']):+5.1f}%  t {float(r['t']):+5.2f}  after known factors t {float(r['factor_adj_t']):+5.2f}  {r['signal'][:60]}  {('- ' + r['note']) if r['note'] else ''}")
        return
    if not a.signal:
        ap.error("give a signal formula, or --build / --fields / --log")
    run(a)


if __name__ == "__main__":
    main()
