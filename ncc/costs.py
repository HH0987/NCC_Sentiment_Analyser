"""Trade cost model: price the gross gap net of illiquidity, borrow, hedge and funding.

net_edge = gross_gap
           - full spread            (half-spread paid on entry + exit)
           - 2 x market impact      (square-root law, entry + exit)
           - borrow fee             (shorts only, annual rate x days/360)
           - financing              (longs held with borrowed cash, SOFR-based)
           - hedge cost             (M2K/RTY commissions; margin is capital, reported separately)

All costs are returned in basis points of position notional unless noted.
Inputs you MUST refresh from live sources before trusting outputs:
  - margin_per_contract  (broker/CME; changes with volatility)
  - sofr_rate            (from the SOFR futures strip: rate = (100 - price) / 100)
  - borrow_rate          (per-name, from your broker's borrow availability)
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

# Contract multipliers ($ per index point).
RTY_MULTIPLIER = 50.0
M2K_MULTIPLIER = 5.0


# ---------------------------------------------------------------- spread

def abdi_ranaldo_spread(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 21) -> pd.Series:
    """Rolling bid-ask spread estimate from daily close/high/low (Abdi & Ranaldo 2017).

    Returns the *relative* spread (e.g. 0.004 = 40 bps). Noisy when the true
    spread is small next to daily volatility: on real large caps it reads about
    17 bps where quoted spreads are a few bps. Treat it as an upper bound for
    liquid names; it is more reliable for wide-spread small caps.
    """
    c = np.log(close)
    eta = (np.log(high) + np.log(low)) / 2.0
    s2 = 4.0 * (c - eta) * (c - eta.shift(-1))
    # Average first, THEN floor at zero. Flooring each two-day value before
    # averaging inflated large-cap estimates to ~80 bps on real S&P 500 data;
    # this order gives ~17 bps. Still an overestimate below ~20 bps true spread.
    return np.sqrt(s2.rolling(window, min_periods=max(5, window // 2)).mean().clip(lower=0.0))


def sofr_rate_from_price(futures_price: float) -> float:
    """Implied annual rate from a 3M SOFR futures price (100 - price), as a decimal."""
    return (100.0 - futures_price) / 100.0


# ---------------------------------------------------------------- impact

def sqrt_impact_bps(position_usd: float, adv_usd: float, daily_vol: float, y: float = 1.0) -> float:
    """Square-root-law market impact for ONE side of the trade, in bps.

    impact = Y * sigma_daily * sqrt(Q / ADV). Y ~ 0.5-1 empirically; default 1
    is conservative. Participation above ~10% of ADV is where this gets
    unreliable — treat those trades as unexecutable rather than expensive.
    """
    if adv_usd <= 0:
        return float("inf")
    return y * daily_vol * np.sqrt(position_usd / adv_usd) * 1e4


# ---------------------------------------------------------------- hedge

def m2k_hedge(position_usd: float, beta: float, index_level: float,
              margin_per_contract: float, multiplier: float = M2K_MULTIPLIER) -> dict:
    """Contracts and margin to beta-hedge a stock position with index futures."""
    notional_per_contract = multiplier * index_level
    exact = beta * position_usd / notional_per_contract
    contracts = int(round(exact))
    return {
        "contracts": contracts,
        "contracts_exact": exact,
        "hedge_notional": contracts * notional_per_contract,
        "residual_beta_usd": beta * position_usd - contracts * notional_per_contract,
        "margin_usd": contracts * margin_per_contract,
    }


# ---------------------------------------------------------------- full trade

@dataclass
class TradeCost:
    gross_gap_bps: float
    spread_bps: float
    impact_bps: float
    borrow_bps: float
    financing_bps: float
    hedge_bps: float
    net_edge_bps: float
    capital_usd: float          # cash at work: stock + hedge margin
    hedge: dict = field(default_factory=dict)
    executable: bool = True
    notes: list = field(default_factory=list)

    @property
    def total_cost_bps(self) -> float:
        return self.spread_bps + self.impact_bps + self.borrow_bps + self.financing_bps + self.hedge_bps

    def summary(self) -> str:
        lines = [
            f"gross gap        {self.gross_gap_bps:8.1f} bps",
            f"- spread         {self.spread_bps:8.1f}",
            f"- impact (x2)    {self.impact_bps:8.1f}",
            f"- borrow         {self.borrow_bps:8.1f}",
            f"- financing      {self.financing_bps:8.1f}",
            f"- hedge          {self.hedge_bps:8.1f}",
            f"= NET EDGE       {self.net_edge_bps:8.1f} bps",
            f"capital at work  ${self.capital_usd:,.0f}",
        ]
        if self.hedge:
            lines.append(f"hedge: {self.hedge['contracts']} contract(s), margin ${self.hedge['margin_usd']:,.0f}")
        lines += [f"NOTE: {n}" for n in self.notes]
        return "\n".join(lines)


def price_trade(
    gross_gap: float,            # expected move to target, as a decimal (0.06 = 6%)
    position_usd: float,
    side: str,                   # "long" or "short"
    holding_days: float,
    rel_spread: float,           # relative spread, e.g. from abdi_ranaldo_spread
    adv_usd: float,              # average daily dollar volume
    daily_vol: float,            # daily return std
    sofr_rate: float,            # annual, decimal
    borrow_rate: float = 0.0,    # annual borrow fee, decimal (shorts)
    long_financed: bool = False, # long bought on margin rather than cash
    broker_spread_over_sofr: float = 0.015,
    hedge_beta: float | None = None,
    index_level: float | None = None,
    margin_per_contract: float = 1200.0,
    commission_per_contract_side: float = 0.85,
    impact_y: float = 1.0,
    max_participation: float = 0.10,
) -> TradeCost:
    """Price one trade: gross gap minus every cost that applies to it."""
    notes = []
    gross_bps = gross_gap * 1e4
    spread_bps = rel_spread * 1e4  # half on entry + half on exit = one full spread

    participation = position_usd / adv_usd if adv_usd > 0 else float("inf")
    executable = participation <= max_participation
    if not executable:
        notes.append(f"position is {participation:.0%} of ADV (> {max_participation:.0%}) — not realistically executable")
    impact_bps = 2.0 * sqrt_impact_bps(position_usd, adv_usd, daily_vol, impact_y)

    borrow_bps = 0.0
    financing_bps = 0.0
    if side == "short":
        borrow_bps = borrow_rate * holding_days / 360.0 * 1e4
        if borrow_rate >= 0.10:
            notes.append(f"hard-to-borrow ({borrow_rate:.0%} annual) — fee can spike or the loan can be recalled")
    elif side == "long" and long_financed:
        financing_bps = (sofr_rate + broker_spread_over_sofr) * holding_days / 360.0 * 1e4
    elif side != "long":
        raise ValueError("side must be 'long' or 'short'")

    hedge = {}
    hedge_bps = 0.0
    capital = position_usd
    if hedge_beta is not None and index_level:
        hedge = m2k_hedge(position_usd, hedge_beta, index_level, margin_per_contract)
        commissions = abs(hedge["contracts"]) * commission_per_contract_side * 2
        hedge_bps = commissions / position_usd * 1e4
        capital += hedge["margin_usd"]
        if hedge["contracts"] == 0:
            notes.append("position too small to hedge with whole M2K contracts — beta unhedged")

    net = gross_bps - spread_bps - impact_bps - borrow_bps - financing_bps - hedge_bps
    return TradeCost(
        gross_gap_bps=gross_bps, spread_bps=spread_bps, impact_bps=impact_bps,
        borrow_bps=borrow_bps, financing_bps=financing_bps, hedge_bps=hedge_bps,
        net_edge_bps=net, capital_usd=capital, hedge=hedge,
        executable=executable, notes=notes,
    )


def breakeven_gap_bps(**trade_kwargs) -> float:
    """Minimum gross gap (bps) needed for the trade to break even after all costs."""
    cost = price_trade(gross_gap=0.0, **trade_kwargs)
    return cost.total_cost_bps
