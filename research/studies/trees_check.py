"""Is the surviving tree luck? Rules: research/prereg/PREREG32.md.
    python research/studies/trees_check.py          (run on GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
sys.path.insert(0, CODE)
from trees import simulate  # noqa: E402


def evaluate(tr, index, r, lo, hi):
    tr = pd.DataFrame(tr, columns=["e", "x", "ret", "branch", "days", "dir"])
    if tr.empty:
        return dict(n=0, win=np.nan, ex=np.nan, ann=0.0, t=0.0, total=0.0)
    tr["exit"] = index[tr.x.astype(int)]
    q = tr[(tr.exit >= lo) & (tr.exit <= hi)].copy()
    q["ex"] = q.ret - q.dir * r.loc[lo:hi].mean() * q.days
    m = q.set_index("exit")["ex"].groupby(pd.Grouper(freq="ME")).sum().reindex(pd.date_range(lo, hi, freq="ME"), fill_value=0.0)
    t = m.mean() / (m.std(ddof=1) / np.sqrt(len(m))) if m.std() > 0 else 0.0
    first = q[q.branch != "switch leg"]
    return dict(n=len(q), win=(q.ret > 0).mean() if len(q) else np.nan, ex=q.ex.mean() * 1e4 if len(q) else np.nan, ann=q.ex.sum() / ((hi - lo).days / 365.25) * 100, t=t,
                total=q.ex.sum(), target=(first.branch == "target").mean() if len(first) else np.nan, stop=(first.branch == "stopped").mean() if len(first) else np.nan)


def signals(c, volhi, shares5, thr=1.5):
    r = c.pct_change()
    sd = r.rolling(60, min_periods=40).std().shift(1)
    ma = c.rolling(200, min_periods=150).mean()
    filt = (c > ma) & volhi.reindex(c.index).fillna(False) & (shares5.reindex(c.index) < 0) & sd.notna() & ma.notna()
    return (r < -thr * sd) & filt, filt, sd, r


def bond_index(y):
    """Daily total return of a 30-year bond bought at par yesterday and repriced at today's yield (y in percent)."""
    y = (y / 100).dropna()
    y0, y1 = y.shift(1), y
    n = 60
    price = (y0 / y1) * (1 - (1 + y1 / 2) ** -n) + (1 + y1 / 2) ** -n
    ret = (price - 1 + y0 / 252).dropna()
    return (1 + ret.clip(-0.2, 0.2)).cumprod()


def row(name, s, verdict=""):
    return f"| {name} | {s['n']} | {s['win']*100:.0f}% | {s['ex']:+.0f} | {s['ann']:+.2f}% | {s['t']:.2f} | {verdict} |"


def main():
    import yfinance as yf
    raw = yf.download(["TLT", "SPY", "^VIX", "^TYX", "^GSPC"], start="1976-01-01", auto_adjust=False, progress=False)
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    L = ["## Is the surviving tree luck?", ""]
    # --- TLT as originally run
    c = raw["Adj Close"]["TLT"].dropna()
    o = (raw["Open"]["TLT"] * raw["Adj Close"]["TLT"] / raw["Close"]["TLT"]).reindex(c.index)
    vix = raw["Close"]["^VIX"].ffill()
    vixhi = vix > vix.rolling(252, min_periods=200).median()
    spy5 = raw["Adj Close"]["SPY"].pct_change(5)
    sig, filt, sd, r = signals(c, vixhi, spy5)
    sd5 = (sd * np.sqrt(5)).to_numpy()
    lo, hi = c.index[0], c.index[-1]
    base = evaluate(simulate(o.to_numpy(), c.to_numpy(), sig.to_numpy(), 1, sd5, 5), c.index, r, lo, hi)
    L += ["### The original on TLT (for reference)", "", "| Version | Trades | Won | Gain per trade bps | Yearly gain | t | |", "|---|---|---|---|---|---|---|", row("Original, entry at next open", base)]
    cc = c.to_numpy()
    late = evaluate(simulate(cc, cc, sig.to_numpy(), 1, sd5, 5), c.index, r, lo, hi)
    L += [row("Same, entry at next close", late), ""]
    # --- test 1: rebuilt bond history
    b = bond_index(raw["Close"]["^TYX"])
    gs = raw["Close"]["^GSPC"].dropna()
    gs5 = gs.pct_change(5)
    rv = gs.pct_change().rolling(20).std()
    rvhi = rv > rv.rolling(252, min_periods=200).median()
    chk = pd.concat([b.pct_change(), c.pct_change()], axis=1).dropna()
    L += ["### Test 1: rebuilt 30-year bond, before the ETF existed", "", f"Check of the rebuilt series against TLT, {chk.index[0].date()} on: daily correlation {chk.corr().iloc[0, 1]:.2f}.", "",
          "| Period | Trades | Won | Gain per trade bps | Yearly gain | t | |", "|---|---|---|---|---|---|---|"]
    bb = b.to_numpy()
    res1 = {}
    for label, volhi, a, z in (("1977-1989, share volatility in place of the VIX", rvhi, "1977-06-01", "1989-12-31"), ("1990 to mid-2002, exact rule", vixhi, "1990-01-01", "2002-07-25"),
                               ("1977 to mid-2002 together (the test)", None, "1977-06-01", "2002-07-25"), ("2003 on, rebuilt series (comparison with TLT)", vixhi, "2003-01-01", str(b.index[-1].date()))):
        if volhi is None:
            v = rvhi.where(rvhi.index < "1990-01-01", vixhi.reindex(rvhi.index))
        else:
            v = volhi
        s_, f_, sd_, r_ = signals(b, v.astype(bool) if v.dtype != bool else v, gs5)
        st = evaluate(simulate(bb, bb, s_.to_numpy(), 1, (sd_ * np.sqrt(5)).to_numpy(), 5), b.index, r_, pd.Timestamp(a), pd.Timestamp(z))
        res1[label] = st
        L.append(row(label, st, ("PASS" if (st["ann"] > 0 and st["t"] >= 1.5) else "FAIL") if "the test" in label else ""))
    t1 = res1["1977 to mid-2002 together (the test)"]
    ok1 = bool(t1["ann"] > 0 and t1["t"] >= 1.5)
    # --- test 2: random entry days
    rng = np.random.default_rng(0)
    elig = np.where(filt.to_numpy())[0]
    k = int(sig.sum())
    tot = []
    for _ in range(2000):
        s2 = np.zeros(len(c), bool)
        s2[rng.choice(elig, size=min(k, len(elig)), replace=False)] = True
        tot.append(evaluate(simulate(o.to_numpy(), cc, s2, 1, sd5, 5), c.index, r, lo, hi)["total"])
    tot = np.array(tot)
    pct = (tot < base["total"]).mean() * 100
    ok2 = bool(pct >= 95)
    L += ["", "### Test 2: random days in place of the sharp falls", "",
          f"{k} sharp-fall days among {len(elig)} days that met the other conditions. Real total gain {base['total']*100:+.1f}%; random versions average {tot.mean()*100:+.1f}% (middle 90%: {np.percentile(tot,5)*100:+.1f}% to {np.percentile(tot,95)*100:+.1f}%).",
          f"The real result beats {pct:.0f}% of random versions: {'PASS' if ok2 else 'FAIL'}.", ""]
    # --- test 3: neighbours
    L += ["### Test 3: neighbouring settings on TLT (yearly gain, t)", "", "| Fall threshold | Exit at 0.75 | Exit at 1.0 | Exit at 1.25 |", "|---|---|---|---|"]
    posn, cells = 0, {}
    for thr in (1.0, 1.25, 1.5, 1.75, 2.0):
        s3, _, _, _ = signals(c, vixhi, spy5, thr)
        line = [f"| {thr} "]
        for mult in (0.75, 1.0, 1.25):
            st = evaluate(simulate(o.to_numpy(), cc, s3.to_numpy(), 1, sd5 * mult, 5), c.index, r, lo, hi)
            cells[(thr, mult)] = st
            posn += st["ann"] > 0
            line.append(f"{st['ann']:+.2f}% (t {st['t']:.2f}, {st['n']} trades)")
        L.append(" | ".join(line) + " |")
    nb = [cells[k_]["t"] for k_ in cells if k_ != (1.5, 1.0)]
    ok3 = bool(posn >= 11 and np.median(nb) >= 0.5 * cells[(1.5, 1.0)]["t"])
    L += ["", f"{posn} of 15 positive; original t {cells[(1.5, 1.0)]['t']:.2f}, median of the other fourteen {np.median(nb):.2f}: {'PASS' if ok3 else 'FAIL'}.", "",
          f"## Verdict: {'REAL (all three pass)' if (ok1 and ok2 and ok3) else 'LUCK (not all three pass)'}  [history {'pass' if ok1 else 'fail'}, random days {'pass' if ok2 else 'fail'}, neighbours {'pass' if ok3 else 'fail'}]"]
    text = "\n".join(L)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "trees_check.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
