"""One pre-registered market rule. Rules: research/prereg/PREREG05.md.
    python research/studies/risk_on.py local <cache_dir> <spy_csv>     (2011-14 and 2015-17)
    python research/studies/risk_on.py fresh                           (2023+, GitHub Actions; then pooled verdict)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from battery import Data, nw_t, C_INDEX  # noqa: E402

OUT = os.path.join(HERE, "out")
PERIODS = {"2011-14": ("2011-01-01", "2014-12-31"), "2015-17": ("2015-01-01", "2017-11-10"), "2023-26": ("2023-01-01", "2026-12-31")}


def positions(d):
    C, ret, uni, mkt = d.C, d.ret, d.uni, d.mkt
    level = (1 + mkt.fillna(0)).cumprod()
    calm = mkt.rolling(5).std() < 1.5 * mkt.rolling(60).std()
    rising = level > level.shift(21)
    disp = ret.where(uni).std(axis=1).rolling(21).mean()
    orderly = disp < disp.rolling(252).median()
    ma200 = C.rolling(200, min_periods=150).mean()
    breadth = (C > ma200).where(uni).mean(axis=1)
    improving = breadth > breadth.shift(21)
    newhi = (C >= C.rolling(252, min_periods=200).max()) & uni
    newlo = (C <= C.rolling(252, min_periods=200).min()) & uni
    leaders = (newhi.sum(axis=1) - newlo.sum(axis=1)).rolling(10).mean() > 0
    sig = pd.DataFrame({"calm": calm, "rising": rising, "orderly": orderly, "improving": improving, "leaders": leaders}).astype(float)
    return sig.mean(axis=1), sig


def daily(d, spy_close):
    pos, sig = positions(d)
    p = pos.shift(2).fillna(0)                      # signal at close t, traded at close t+1
    turn = (p - p.shift(1)).abs().fillna(0)
    spy = spy_close.reindex(d.C.index).pct_change()
    return pd.DataFrame({"pos": p, "mkt": d.mkt, "spy": spy, "turn": turn,
                         "net": d.mkt * p - turn * C_INDEX, "net_spy": spy * p - turn * C_INDEX})


def stats(x, bench="mkt", net="net"):
    x = x.dropna(subset=[bench, net])
    X = np.column_stack([np.ones(len(x)), x[bench].to_numpy()])
    b = np.linalg.lstsq(X, x[net].to_numpy(), rcond=None)[0]
    a = x[net].to_numpy() - b[1] * x[bench].to_numpy()
    dd = lambda r: ((1 + r).cumprod() / (1 + r).cumprod().cummax() - 1).min()
    sh = lambda r: r.mean() / r.std() * np.sqrt(252)
    return dict(days=len(x), alpha=a.mean() * 252, t=nw_t(a), beta=b[1], ret=x[net].mean() * 252, bh=x[bench].mean() * 252,
                sharpe=sh(x[net]), sharpe_bh=sh(x[bench]), dd=dd(x[net]), dd_bh=dd(x[bench]), avg_pos=x["pos"].mean(),
                trades_per_month=(x["turn"] > 0).sum() / len(x) * 21)


def line(label, s):
    return (f"| {label} | {s['days']} | {s['ret']*100:+.1f} | {s['bh']*100:+.1f} | {s['alpha']*100:+.1f} | {s['t']:.2f} | "
            f"{s['sharpe']:.2f} vs {s['sharpe_bh']:.2f} | {s['dd']*100:.0f} vs {s['dd_bh']*100:.0f} | {s['avg_pos']*100:.0f}% |")


def verdict(parts):
    pooled = pd.concat(parts.values())
    P = stats(pooled)
    T = stats(pooled, "spy", "net_spy")
    per = {k: stats(v) for k, v in parts.items()}
    out = ["| Period | Days | Rule %/yr | Buy-hold %/yr | Alpha %/yr | t | Sharpe rule vs hold | Worst drawdown % rule vs hold | Avg invested |",
           "|---|---|---|---|---|---|---|---|---|"]
    out += [line(k, s) for k, s in per.items()] + [line("Pooled", P), line("Pooled, on SPY", T)]
    checks = [("pooled alpha t >= 2.0", P["t"] >= 2.0, f"t = {P['t']:.2f}"),
              ("alpha positive in every period", all(s["alpha"] > 0 for s in per.values()),
               ", ".join(f"{k} {s['alpha']*100:+.1f}" for k, s in per.items())),
              ("smaller worst drawdown than buy-and-hold", P["dd"] > P["dd_bh"], f"{P['dd']*100:.0f}% vs {P['dd_bh']*100:.0f}%"),
              ("tradable on SPY: alpha t >= 1.5", T["t"] >= 1.5 and T["alpha"] > 0, f"alpha {T['alpha']*100:+.1f}%/yr, t = {T['t']:.2f}")]
    out += [""] + [f"{'PASS' if ok else 'FAIL'}  {name} ({detail})" for name, ok, detail in checks]
    out += ["", f"OVERALL: {'PASS' if all(ok for _, ok, _ in checks) else 'FAIL'}", f"Trades about {P['trades_per_month']:.0f} days a month."]
    return "\n".join(out)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "local":
        cache, spy_csv = sys.argv[2], sys.argv[3]
        O, C, V = (pd.read_pickle(os.path.join(cache, f"{c}.pkl")).astype("float64") for c in ("Open", "Close", "Volume"))
        spy = pd.read_csv(spy_csv, parse_dates=["Date"]).set_index("Date")["Close"]
        df = daily(Data(O, C, V), spy)
        parts = {k: df.loc[PERIODS[k][0]:PERIODS[k][1]] for k in ("2011-14", "2015-17")}
        pd.concat(parts.values()).round(6).to_csv(os.path.join(OUT, "risk_on_local.csv"))
        for k, v in parts.items():
            print(k, {a: round(float(b), 3) for a, b in stats(v).items()})
            print("   on SPY", {a: round(float(b), 3) for a, b in stats(v, "spy", "net_spy").items() if a in ("alpha", "t", "ret", "bh", "dd", "dd_bh")})
    else:
        import yfinance as yf
        from funding_tests import fetch_prices
        tickers = [t.strip() for t in open(os.path.join(HERE, "data", "spx_members_2017_on.txt")) if t.strip()]
        O, C, V, missing = fetch_prices(tickers)
        if C.shape[1] < 300:
            raise SystemExit("partial universe")
        s = yf.download("SPY", start="2016-06-01", auto_adjust=True, progress=False)["Close"]
        s = s.iloc[:, 0] if isinstance(s, pd.DataFrame) else s
        s.index = pd.to_datetime(s.index).tz_localize(None)
        df = daily(Data(O, C, V.astype("float64")), s)
        fresh = df.loc[PERIODS["2023-26"][0]:PERIODS["2023-26"][1]]
        fresh.round(6).to_csv(os.path.join(OUT, "risk_on_fresh.csv"))
        loc = pd.read_csv(os.path.join(OUT, "risk_on_local.csv"), index_col=0, parse_dates=True)
        parts = {"2011-14": loc.loc[:"2014-12-31"], "2015-17": loc.loc["2015-01-01":], "2023-26": fresh}
        text = verdict(parts)
        open(os.path.join(OUT, "risk_on_verdict.md"), "w").write(text + "\n")
        print("\nRISK-ON RULE, unseen periods\n\n" + text)
