"""150 decision-tree strategies of rising complexity. Rules: research/prereg/PREREG31.md.
    python research/studies/trees.py          (run on GitHub Actions)
"""
import os
from statistics import NormalDist

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
INST = ["SPY", "QQQ", "IWM", "EFA", "EEM", "TLT"]
SPLIT, COST, BORROW = "2016-12-31", 0.0004, 0.005 / 252
IDEAS = {"A": ("Rebound after a sharp fall", +1, "rev"), "B": ("Fade a sharp rise", -1, "rev"), "C": ("Breakout to a 50-day high", +1, "trend"),
         "D": ("Breakdown to a 50-day low", -1, "trend"), "E": ("Four falls in a row", +1, "rev")}


def bh(p, q=0.10):
    p = np.asarray(p); o = np.argsort(p); ok = p[o] <= q * (np.arange(len(p)) + 1) / len(p)
    keep = np.zeros(len(p), bool)
    if ok.any():
        keep[o[: np.max(np.where(ok)[0]) + 1]] = True
    return keep


def simulate(o, c, sig, side, sd5, level):
    """Returns a list of trades: (entry day index, exit day index, return, branch, days held)."""
    n, t, out = len(c), 0, []
    while t < n - 12:
        if not sig[t]:
            t += 1
            continue
        e = t + 1
        if level < 5:
            x = e + 4
            r = side * (c[x] / o[e] - 1) - COST - (BORROW * 5 if side < 0 else 0)
            out.append((e, x, r, "held 5 days", 5, side))
            t = x + 1
            continue
        lim, x, branch = sd5[t], None, "timed out"
        for k in range(e, min(e + 10, n)):
            pnl = side * (c[k] / o[e] - 1)
            if pnl >= lim:
                x, branch = k, "target"
                break
            if pnl <= -lim:
                x, branch = k, "stopped"
                break
        if x is None:
            x = min(e + 9, n - 1)
        d = x - e + 1
        out.append((e, x, side * (c[x] / o[e] - 1) - COST - (BORROW * d if side < 0 else 0), branch, d, side))
        t = x + 1
        if branch == "stopped" and x + 6 < n:                       # switch: join the move for five days
            e2, x2 = x + 1, x + 5
            out.append((e2, x2, -side * (c[x2] / o[e2] - 1) - COST - (BORROW * 5 if -side < 0 else 0), "switch leg", 5, -side))
            t = x2 + 1
    return out


def main():
    import yfinance as yf
    raw = yf.download(INST + ["HYG", "IEF", "^VIX"], start="2003-01-01", auto_adjust=False, progress=False)
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    adj = raw["Adj Close"] / raw["Close"]
    C, O = raw["Adj Close"], raw["Open"] * adj
    vix = raw["Close"]["^VIX"].ffill()
    vix_hi = (vix > vix.rolling(252, min_periods=200).median()).shift(0)
    credit = (C["HYG"] / C["IEF"]).pct_change(5)
    spy5 = C["SPY"].pct_change(5)
    rows, trees = [], {}
    for inst in INST:
        c, o = C[inst].dropna(), O[inst].reindex(C[inst].dropna().index)
        r = c.pct_change()
        sd = r.rolling(60, min_periods=40).std().shift(1)
        up = c > c.rolling(200, min_periods=150).mean()
        ev = {"A": r < -1.5 * sd, "B": r > 1.5 * sd, "C": c >= c.rolling(50).max(), "D": c <= c.rolling(50).min(),
              "E": (r < 0) & (r.shift(1) < 0) & (r.shift(2) < 0) & (r.shift(3) < 0)}
        ev["C"] &= ~(c.shift(1) >= c.rolling(50).max().shift(1))        # first day of a new high / low only
        ev["D"] &= ~(c.shift(1) <= c.rolling(50).min().shift(1))
        vh = vix_hi.reindex(c.index).fillna(False)
        if inst == "TLT":
            conf_long, conf_short = (spy5.reindex(c.index) < 0), (spy5.reindex(c.index) > 0)
        else:
            conf_long, conf_short = (credit.reindex(c.index) >= 0), (credit.reindex(c.index) < 0)
        sd5 = (sd * np.sqrt(5)).to_numpy()
        for idea, (label, side, kind) in IDEAS.items():
            for level in range(1, 6):
                s = ev[idea].copy()
                if level >= 2:
                    s &= up if side > 0 else ~up
                if level >= 3:
                    s &= vh if kind == "rev" else ~vh
                if level >= 4:
                    s &= conf_long if side > 0 else conf_short
                s &= sd.notna() & c.rolling(200, min_periods=150).mean().notna()
                tr = pd.DataFrame(simulate(o.to_numpy(), c.to_numpy(), s.fillna(False).to_numpy(), side, sd5, level), columns=["e", "x", "ret", "branch", "days", "dir"])
                if tr.empty:
                    tr = pd.DataFrame({"e": [], "x": [], "ret": [], "branch": [], "days": [], "dir": []})
                tr["exit"] = c.index[tr.x.astype(int)] if len(tr) else pd.to_datetime([])
                name = f"{idea}{level} {inst}"
                rec = dict(id=name, idea=label, inst=inst, level=level)
                for per, lo, hi in (("s", c.index[0], pd.Timestamp(SPLIT)), ("h", pd.Timestamp(SPLIT) + pd.Timedelta(days=1), c.index[-1]), ("a", c.index[0], c.index[-1])):
                    q = tr[(tr.exit >= lo) & (tr.exit <= hi)].copy()
                    mu = r.loc[lo:hi].mean()
                    q["ex"] = q.ret - q.dir * mu * q.days                     # beyond the instrument's ordinary return
                    yrs = (hi - lo).days / 365.25
                    m = q.set_index("exit")["ex"].groupby(pd.Grouper(freq="ME")).sum().reindex(pd.date_range(lo, hi, freq="ME"), fill_value=0.0)
                    t = m.mean() / (m.std(ddof=1) / np.sqrt(len(m))) if m.std() > 0 else 0.0
                    rec.update({f"n_{per}": len(q), f"win_{per}": (q.ret > 0).mean() if len(q) else np.nan, f"ex_{per}": q.ex.mean() * 1e4 if len(q) else np.nan,
                                f"ann_{per}": q.ex.sum() / yrs * 100, f"t_{per}": t, f"yrs_{per}": yrs})
                    if level == 5 and len(q):
                        first = q[q.branch != "switch leg"]
                        sw = q[q.branch == "switch leg"]
                        rec.update({f"p_target_{per}": (first.branch == "target").mean(), f"p_stop_{per}": (first.branch == "stopped").mean(),
                                    f"p_time_{per}": (first.branch == "timed out").mean(), f"sw_win_{per}": (sw.ret > 0).mean() if len(sw) else np.nan, f"sw_n_{per}": len(sw)})
                rows.append(rec)
    A = pd.DataFrame(rows)
    A["sharpe"] = A.t_a / np.sqrt(A.yrs_a)
    A["lo"], A["hi"] = (A.t_a - 1.645) / np.sqrt(A.yrs_a), (A.t_a + 1.645) / np.sqrt(A.yrs_a)
    A["verdict"] = np.where(A.hi < 0.5, "REJECT", np.where((A.sharpe >= 0.5) & (A.lo > 0), "CONTINUE", "UNDETERMINED"))
    A["fdr"] = bh([1 - NormalDist().cdf(t) for t in A.t_a])
    os.makedirs(OUT, exist_ok=True)
    A.round(4).to_csv(os.path.join(OUT, "trees_all.csv"), index=False)
    v = A.verdict.value_counts()
    need = np.maximum(1.645, 0.5 * np.sqrt(A.yrs_a))
    luck = sum(1 - NormalDist().cdf(x) for x in need)
    rho = A.t_s.rank().corr(A.t_h.rank())
    top = A.sort_values("t_s", ascending=False).head(15)
    L = [f"## 150 decision-tree strategies: data {C.index[0].date()} to {C.index[-1].date()}", "",
         "All returns are beyond the instrument's ordinary return over the same days, after costs.", "",
         "| Measure | Value |", "|---|---|",
         f"| Verdicts on all data | {v.get('CONTINUE', 0)} continue, {v.get('UNDETERMINED', 0)} undetermined, {v.get('REJECT', 0)} reject |",
         f"| Continue expected by luck | {luck:.1f} |", f"| Surviving the luck check across 150 | {int(A.fdr.sum())} |",
         f"| Does search-period t predict hold-out t? (rank correlation) | {rho:+.2f} |",
         f"| Best 15 in the search: average t then / in the hold-out | {top.t_s.mean():+.2f} / {top.t_h.mean():+.2f} |",
         f"| Best 15 in the search: positive in the hold-out | {(top.ann_h > 0).sum()} of 15 |", "",
         "### Does complexity help?", "", "| Level | What it adds | Trades per strategy (all data) | Average yearly gain, search | Hold-out | Average t, search | Hold-out | Positive in hold-out |", "|---|---|---|---|---|---|---|---|"]
    what = {1: "event only", 2: "+ trend", 3: "+ volatility state", 4: "+ second market", 5: "+ target, stop and switch"}
    for lv, g in A.groupby("level"):
        L.append(f"| {lv} | {what[lv]} | {g.n_a.mean():.0f} | {g.ann_s.mean():+.2f}% | {g.ann_h.mean():+.2f}% | {g.t_s.mean():+.2f} | {g.t_h.mean():+.2f} | {(g.ann_h > 0).sum()} of {len(g)} |")
    L += ["", "### By idea", "", "| Idea | Average yearly gain, search | Hold-out | Average t, search | Hold-out |", "|---|---|---|---|---|"]
    for idea, g in A.groupby("idea"):
        L.append(f"| {idea} | {g.ann_s.mean():+.2f}% | {g.ann_h.mean():+.2f}% | {g.t_s.mean():+.2f} | {g.t_h.mean():+.2f} |")
    L += ["", "### Strongest on all data", "", "| Strategy | Trades | Won | Gain per trade | Yearly gain | t search | t hold-out | t all | Sharpe (90% range) | Verdict |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in A.sort_values("t_a", ascending=False).head(12).itertuples():
        L.append(f"| {r.id}: {r.idea}, level {r.level} | {r.n_a} | {r.win_a*100:.0f}% | {r.ex_a:+.0f} bps | {r.ann_a:+.2f}% | {r.t_s:.2f} | {r.t_h:.2f} | {r.t_a:.2f} | {r.sharpe:+.2f} ({r.lo:+.2f} to {r.hi:+.2f}) | {r.verdict}{' *' if r.fdr else ''} |")
    L += ["", "### Level-5 trees: branch probabilities, search then hold-out", "", "| Strategy | Trades | P(target) | P(stopped) | P(timed out) | Switch leg won | Yearly gain search / hold-out |", "|---|---|---|---|---|---|---|"]
    for r in A[A.level == 5].sort_values("t_a", ascending=False).head(10).itertuples():
        L.append(f"| {r.id}: {r.idea} | {r.n_s}/{r.n_h} | {r.p_target_s*100:.0f}% / {r.p_target_h*100:.0f}% | {r.p_stop_s*100:.0f}% / {r.p_stop_h*100:.0f}% | {r.p_time_s*100:.0f}% / {r.p_time_h*100:.0f}% | "
                 f"{r.sw_win_s*100:.0f}% / {r.sw_win_h*100:.0f}% | {r.ann_s:+.2f}% / {r.ann_h:+.2f}% |")
    text = "\n".join(L)
    open(os.path.join(OUT, "trees.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
