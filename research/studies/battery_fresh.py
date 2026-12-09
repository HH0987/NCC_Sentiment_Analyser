"""Battery on fresh 2018+ data (GitHub Actions). Rules: PREREG03.md, Amendment 1.
Screen 2018-2022; only strategies that clear the gate are then run on 2023-2026."""
import os

import battery
from funding_tests import fetch_prices

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
tickers = [t.strip() for t in open(os.path.join(HERE, "data", "spx_members_2017_on.txt")) if t.strip()]
O, C, V, missing = fetch_prices(tickers)
if C.shape[1] < 300:
    raise SystemExit(f"Only {C.shape[1]} tickers downloaded")
print(f"tickers downloaded {C.shape[1]}, unavailable {len(missing)}\n")
res = battery.main(None, "fresh_screen", frames=[O, C, V])
passers = {r["name"].split()[0] for r in res if r["ok"]}
print(f"\nCleared the screen gate: {sorted(passers) or 'none'}\n")
if passers:
    battery.main(None, "fresh_confirm", only=passers, frames=[O, C, V])
