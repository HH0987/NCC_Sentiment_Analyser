"""Screen 2 (2018-2022) for all strategies, then confirm (2023-2026) only for those that cleared both screens.
Rules: PREREG04.md. Runs on GitHub Actions."""
import os

import pandas as pd

import battery100 as b
from battery import Data
from funding_tests import fetch_prices

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
tickers = [t.strip() for t in open(os.path.join(HERE, "data", "spx_members_2017_on.txt")) if t.strip()]
O, C, V, missing = fetch_prices(tickers)
Hi, Lo = fetch_prices.high_low
if C.shape[1] < 300:
    raise SystemExit(f"Only {C.shape[1]} tickers downloaded")
d = Data(O, C, V.astype("float64"))
s2 = b.run(d, Hi, Lo, "screen2")
s2.round(5).to_csv(os.path.join(OUT, "b100_screen2.csv"), index=False)
print(f"\nSCREEN 2  2018-2022  strategies {len(s2)}  tickers {C.shape[1]} (unavailable {len(missing)})\n")
b.show(s2)
s1 = pd.read_csv(os.path.join(OUT, "b100_screen1.csv")).set_index("id")
t2 = s2.set_index("id")
both = [i for i in t2.index if i in s1.index and s1.loc[i, "t"] >= 1.5 and t2.loc[i, "t"] >= 1.5
        and s1.loc[i, "alpha"] > 0 and t2.loc[i, "alpha"] > 0]
print(f"\nscreen 2: net alpha t >= 1.5 for {int((s2.t >= 1.5).sum())} of {len(s2)}")
print(f"PROMOTED (t >= 1.5 in both screens): {both or 'none'}\n")
if both:
    cf = b.run(d, Hi, Lo, "confirm", only=set(both))
    cf["passed"] = (cf.t >= 2.0) & (cf.pos >= 3)
    cf.round(5).to_csv(os.path.join(OUT, "b100_confirm.csv"), index=False)
    print("CONFIRM  2023-2026 (promoted strategies only)\n")
    b.show(cf)
    for r in cf.itertuples():
        print(f"{'PASS' if r.passed else 'FAIL'}  {r.name}: alpha {r.alpha*100:+.1f}%/yr, t={r.t:.2f}, {r.pos}/{r.nyr} years positive; by year {r.years}")
