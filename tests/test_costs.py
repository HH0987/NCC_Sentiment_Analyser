"""Offline tests for the cost model."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ncc.costs import (abdi_ranaldo_spread, breakeven_gap_bps, m2k_hedge, price_trade,
                       sofr_rate_from_price, sqrt_impact_bps)


def _bouncing_series(true_spread=0.01, n=600, seed=0):
    """Mid follows a random walk; trades print at bid or ask; daily H/L span the trades."""
    rng = np.random.default_rng(seed)
    intraday = 50
    mids = 100 * np.exp(np.cumsum(rng.normal(0, 0.01 / np.sqrt(intraday), n * intraday)))
    side = rng.choice([-1, 1], n * intraday)
    trades = mids * (1 + side * true_spread / 2)
    t = trades.reshape(n, intraday)
    idx = pd.bdate_range("2020-01-01", periods=n)
    return (pd.Series(t.max(1), idx), pd.Series(t.min(1), idx), pd.Series(t[:, -1], idx))


def test_spread_estimator_recovers_known_spread():
    for true in (0.005, 0.02):
        h, l, c = _bouncing_series(true_spread=true)
        est = abdi_ranaldo_spread(h, l, c, window=200).dropna().median()
        assert 0.4 * true < est < 2.5 * true, f"true {true}, estimated {est}"


def test_sofr_conversion():
    assert abs(sofr_rate_from_price(96.99) - 0.0301) < 1e-9


def test_impact_rises_with_size():
    small = sqrt_impact_bps(10_000, 1_000_000, 0.03)
    big = sqrt_impact_bps(100_000, 1_000_000, 0.03)
    assert big > small > 0
    assert abs(big / small - np.sqrt(10)) < 1e-9


def test_hedge_contract_count():
    h = m2k_hedge(position_usd=50_000, beta=1.2, index_level=2_400, margin_per_contract=1_200)
    # 1.2 * 50k / (5 * 2400) = 5 contracts
    assert h["contracts"] == 5
    assert h["margin_usd"] == 6_000


def test_net_edge_accounts_for_every_cost():
    t = price_trade(gross_gap=0.06, position_usd=20_000, side="short", holding_days=10,
                    rel_spread=0.004, adv_usd=2_000_000, daily_vol=0.04, sofr_rate=0.035,
                    borrow_rate=0.25, hedge_beta=1.0, index_level=2_400)
    recon = t.gross_gap_bps - t.spread_bps - t.impact_bps - t.borrow_bps - t.financing_bps - t.hedge_bps
    assert abs(recon - t.net_edge_bps) < 1e-9
    assert t.borrow_bps > 0 and t.notes  # hard-to-borrow flagged


def test_illiquid_trade_flagged_unexecutable():
    t = price_trade(gross_gap=0.10, position_usd=500_000, side="long", holding_days=5,
                    rel_spread=0.01, adv_usd=1_000_000, daily_vol=0.05, sofr_rate=0.035)
    assert not t.executable


def test_breakeven_equals_total_cost():
    kw = dict(position_usd=20_000, side="long", holding_days=5, rel_spread=0.004,
              adv_usd=5_000_000, daily_vol=0.03, sofr_rate=0.035)
    be = breakeven_gap_bps(**kw)
    at_be = price_trade(gross_gap=be / 1e4, **kw)
    assert abs(at_be.net_edge_bps) < 1e-6


if __name__ == "__main__":
    import traceback

    passed = failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
                passed += 1
            except Exception:
                print(f"FAIL {name}")
                traceback.print_exc()
                failed += 1
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
