"""PREREG32 amendment 1: the surviving tree on futures and other bond markets.
    python research/studies/trees_check2.py          (run on GitHub Actions)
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
from trees_check import evaluate, signals  # noqa: E402


def main():
    import yfinance as yf
    names = {"TLT": "TLT (original)", "ZB=F": "Treasury bond futures", "IGLT.L": "UK gilts ETF", "XLB.TO": "Canada long bonds ETF", "EXX6.DE": "Germany long bonds ETF",
             "IEF": "IEF, 7-10 year (same market)", "TLH": "TLH, 10-20 year (same market)", "VGLT": "VGLT, long (same market)", "EDV": "EDV, very long (same market)"}
    raw = yf.download(list(names) + ["SPY", "^VIX"], start="2002-01-01", auto_adjust=False, progress=False)
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    vix = raw["Close"]["^VIX"].ffill()
    vixhi = vix > vix.rolling(252, min_periods=200).median()
    spy5 = raw["Adj Close"]["SPY"].ffill().pct_change(5)
    L = ["## The surviving tree on other bond markets", "", "| Market | From | Trades | Won | Gain per trade bps | Yearly gain | t | Reading |", "|---|---|---|---|---|---|---|---|"]
    res = {}
    for tk, label in names.items():
        try:
            c = raw["Adj Close"][tk].dropna()
            if len(c) < 1500:
                L.append(f"| {label} | no usable data | | | | | | |")
                continue
            o = (raw["Open"][tk] * raw["Adj Close"][tk] / raw["Close"][tk]).reindex(c.index)
            o = o.where((o > 0) & ((o / c.shift(1) - 1).abs() < 0.2), c.shift(1))        # missing or bad opens: use the prior close
            sig, filt, sd, r = signals(c, vixhi.reindex(c.index).ffill().fillna(False), spy5.reindex(c.index).ffill())
            if tk == "ZB=F":
                d = c.index
                roll = ((d.month.isin([2, 5, 8, 11])) & (d.day >= 20)) | ((d.month.isin([3, 6, 9, 12])) & (d.day <= 5))
                sig = sig & ~roll
            st = evaluate(simulate(o.to_numpy(), c.to_numpy(), sig.fillna(False).to_numpy(), 1, (sd * np.sqrt(5)).to_numpy(), 5), c.index, r, c.index[0], c.index[-1])
            res[tk] = st
            L.append(f"| {label} | {c.index[0].date()} | {st['n']} | {st['win']*100:.0f}% | {st['ex']:+.0f} | {st['ann']:+.2f}% | {st['t']:.2f} | {'shows it' if st['t'] >= 1.5 else 'does not'} |")
        except Exception as e:  # noqa: BLE001
            L.append(f"| {label} | error: {type(e).__name__} | | | | | | |")
    fut = res.get("ZB=F", {}).get("t", 0) >= 1.5
    foreign = sum(res.get(k, {}).get("t", 0) >= 1.5 for k in ("IGLT.L", "XLB.TO", "EXX6.DE"))
    L += ["", f"Futures show it: {'yes' if fut else 'no'}. Foreign bond ETFs showing it: {foreign} of {sum(k in res for k in ('IGLT.L', 'XLB.TO', 'EXX6.DE'))}.",
          f"verdict: {'EXISTS BEYOND TLT' if (fut or foreign >= 2) else 'CLOSED: luck or a quirk of one fund'}"]
    text = "\n".join(L)
    open(os.path.join(OUT, "trees_check2.md"), "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
