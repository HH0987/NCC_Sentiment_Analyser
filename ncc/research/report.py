"""Turns a run into the five-part explanation: result, where it comes from, what it really is, health, honesty."""
import numpy as np
import pandas as pd

from .engine import Engine, evaluate, nw_t
from .ledger import PERIODS, luck_bar


def explain(frame, kind, spec, out, stage, sid, tries, domain):
    e = Engine(frame)
    P = PERIODS[stage]
    sl = slice(P[0], P[1])
    st, sg = evaluate(out["net"], e.mkt, P), evaluate(out["gross"], e.mkt, P)
    lab, prior, total = tries
    tb = luck_bar(total)
    L = []
    A = L.append
    A(f"STRATEGY {sid}  [{kind}]  [{stage.upper()} {P[0][:4]}-{P[1][:4]}]  try {lab} in '{domain}'")
    A("  " + ", ".join(f"{k}: {v}" for k, v in spec.items() if v not in (None, "", [], False)))
    A("")
    A("1. RESULT (after costs, market exposure removed)")
    A(f"  edge {st['alpha']*100:+.1f}% a year, t = {st['t']:.2f}   |  before costs {sg['alpha']*100:+.1f}%  |  Sharpe {st['sharpe']:.2f}  |  worst drawdown {st['dd']*100:.0f}%")
    A("  by year: " + "  ".join(f"{y}:{v*100:+.0f}" for y, v in st["years"].items()) + f"   ({int((st['years'] > 0).sum())} of {len(st['years'])} positive)")
    A(f"  turnover {out['turnover'].loc[sl].mean()*252/2:.1f}x a year, cost drag {(sg['alpha']-st['alpha'])*100:.1f}% a year, market beta {st['beta']:+.2f}, "
      f"active {(out['active'].loc[sl] > 0).mean()*100:.0f}% of days")
    a = st["a"]
    m = e.mkt.loc[sl].fillna(0)
    A("")
    A("2. WHERE IT COMES FROM")
    if kind == "cross_section":
        k, R = out["active"], e.ret.fillna(0.0)
        la, sa = (out["long"].loc[sl] - m * k.loc[sl]).mean() * 252, (m * k.loc[sl] - out["short"].loc[sl]).mean() * 252
        A(f"  buy side beat the average company by {la*100:+.1f}% a year; sell side lagged it by {sa*100:+.1f}% (before costs)")
        r, lad = out["ranks"], []
        for lo, hi in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.0001)):
            mem = (((r > lo) & (r <= hi)) if lo > 0 else (r <= hi)).astype(float)
            w = e._daily(mem.div(mem.sum(axis=1).clip(lower=1), axis=0))
            lad.append((((w * R).sum(axis=1) - e.mkt.fillna(0)) * k).loc[sl].mean() * 252 * 100)
        A("  ladder, lowest fifth to highest (vs average, % a year): " + "  ".join(f"{x:+.1f}" for x in lad)
          + ("   steady climb" if all(lad[i] <= lad[i + 1] for i in range(4)) else "   not a steady climb"))
    elif kind == "event":
        A(f"  {out['events']:,} events in the whole sample; on average {out['names'].loc[sl].mean():.1f} companies held; "
          f"days with a position {((out['names'].loc[sl] >= 3).mean())*100:.0f}%")
    elif kind == "calendar":
        w = out["window"].loc[sl] > 0
        mi, mo = m[w].mean() * 1e4, m[~w].mean() * 1e4
        se = np.sqrt(m[w].var() / max(w.sum(), 1) + m[~w].var() / max((~w).sum(), 1))
        A(f"  market return on window days {mi:+.1f} bps a day ({int(w.sum())} days) vs {mo:+.1f} bps on other days; difference t = {(m[w].mean()-m[~w].mean())/se:.2f}")
    if "holdings" in out:
        h, R = out["holdings"], e.ret.fillna(0.0)
        sec = {s: float(((h[e.sectors.index[e.sectors == s]] * R[e.sectors.index[e.sectors == s]]).sum(axis=1) * out["active"]).loc[sl].mean() * 25200)
               for s in e.sectors.unique()}
        so = sorted(sec.items(), key=lambda x: x[1])
        if len(so) >= 4:
            A(f"  sectors adding most: {so[-1][0]} {so[-1][1]:+.1f}, {so[-2][0]} {so[-2][1]:+.1f};  costing most: {so[0][0]} {so[0][1]:+.1f}, {so[1][0]} {so[1][1]:+.1f}")
    sw = frame["switches"].shift(2).reindex(a.index)
    reg = [f"{lab_} {a[sw[n] == 1].mean()*25200:+.1f}/{a[sw[n] == 0].mean()*25200:+.1f}" for n, lab_ in
           (("stress", "stressed/calm"), ("rates_up", "rates rising/falling"), ("yields_up", "yields rising/falling"), ("dollar_up", "dollar rising/falling")) if n in sw]
    if reg:
        A("  conditions (% a year): " + ";  ".join(reg))
    A(f"  on days the market rose {a[m > 0].mean()*25200:+.1f}, on days it fell {a[m <= 0].mean()*25200:+.1f}")
    A("")
    A("3. WHAT IT REALLY IS (overlap with well-known strategies)")
    fac = frame["factors"].loc[sl].fillna(0)
    y = out["net"].loc[sl].fillna(0).to_numpy()
    X = np.column_stack([np.ones(len(y)), m.to_numpy(), fac.to_numpy()])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X[:, 1:] @ b[1:]
    corr = sorted(((c, float(np.corrcoef(y, fac[c].to_numpy())[0, 1]) if y.std() > 0 else 0.0) for c in fac), key=lambda x: -abs(x[1]))
    A("  moves with: " + ", ".join(f"{c} {v:+.2f}" for c, v in corr[:3]) + "   (1.00 = identical, 0 = unrelated)")
    A(f"  edge left after removing market, momentum, value, quality, size and low-volatility: {resid.mean()*25200:+.1f}% a year, t = {nw_t(resid):.2f}")
    if kind == "cross_section":
        sig, r = out["signal"], out["ranks"]
        A("")
        A("4. HEALTH")
        ac = float(np.nanmean([r.iloc[i].corr(r.iloc[i - 12]) for i in range(12, len(r)) if P[0] <= str(r.index[i].date()) <= P[1]]))
        A(f"  companies with a value: {sig.loc[sl].notna().sum(axis=1).mean():.0f} of {e.uni_m.loc[sl].sum(axis=1).mean():.0f} a month;  "
          f"signal stability over a year: {ac:.2f} (1 = same ranking, 0 = reshuffled)")
        last = sig.dropna(how="all").iloc[-1].dropna().sort_values()
        if len(last) >= 10:
            A(f"  today it would buy: {', '.join(map(str, last.index[-5:][::-1]))};  sell: {', '.join(map(str, last.index[:5]))}")
    A("")
    A("5. HONESTY METER")
    A(f"  {lab} strategies tried here on this kind of data, plus {prior} before the lab. With that many, luck alone reaches t = {tb:.2f}. "
      f"This one: t = {st['t']:.2f} -> " + ("ABOVE the luck bar" if st["t"] >= tb else "below the luck bar"))
    if stage == "explore":
        A("  Practice period. Worth a --check if: t >= 2 here, most years positive, and edge left in section 3.")
    elif stage == "check":
        ex = evaluate(out["net"], e.mkt, PERIODS["explore"])
        A(f"  explore was {ex['alpha']*100:+.1f}% (t = {ex['t']:.2f}); check is {st['alpha']*100:+.1f}% (t = {st['t']:.2f}). Same sign and t >= 1.5 here earns a --final.")
    else:
        A(f"  FINAL, opened once: {'PASS' if st['t'] >= 2.0 and (st['years'] > 0).sum() >= 3 else 'FAIL'} (needs t >= 2.0 and 3 of 4 years positive).")
    metrics = dict(alpha=st["alpha"], t=st["t"], gross_alpha=sg["alpha"], sharpe=st["sharpe"], drawdown=st["dd"], beta=st["beta"],
                   factor_adj_alpha=resid.mean() * 252, factor_adj_t=nw_t(resid), years_positive=int((st["years"] > 0).sum()), years=len(st["years"]))
    return "\n".join(L), metrics
