# Pre-registration 3: battery of published strategies (written 3 Dec 2026, before running)

## Why
Price-only snap-back ideas are closed. This screens a fixed list of strategies that have a published basis, with the papers' standard parameters and no tuning.

## Data and stages
- Stage A, explore 2005-2010 (Kaggle survivors-only US stocks). Screening only.
- Stage B, validate 2011-2014. Opened once, only for strategies that clear the Stage A gate, with identical parameters.
- Stage C, fresh 2018-2026 data on GitHub Actions, for anything that passes Stage B. The vault (2015-17) stays shut.

## Common rules
- Universe: close >= $5, 60-day median dollar volume >= $20M, 250+ days history.
- Stock strategies: long the top fifth, short the bottom fifth, equal weight, $1 each side.
- One-day skip: a signal known at the close of day t is traded at the close of day t+1.
- Costs: 10 bps per dollar traded each way for stocks, 0.5% a year borrow on shorts, 1 bp each way for index trades.
- Headline number: return left after removing market exposure (alpha), net of costs, Newey-West t.

## Strategies (code: `battery.py`)
S1 momentum 12-1 months (Jegadeesh-Titman). S2 momentum 12-7 (Novy-Marx). S3 momentum scaled to constant risk (Barroso-Santa-Clara).
S4 one-month reversal (Jegadeesh). S5 one-week reversal (Lehmann). S6 low volatility. S7 betting against beta (Frazzini-Pedersen).
S8 low stock-specific volatility (Ang et al.). S9 avoid lottery stocks, MAX (Bali et al.). S10 nearness to 52-week high (George-Hwang).
S11 high-volume premium (Gervais et al.). S12 drift after news-like days: 3-sigma move on 3x volume (Chan). 
S13 overnight winners held overnight (Lou-Polk-Skouras). S14 fade the opening gap intraday (optimistic: assumes trading at the open print).
M1 hold the market overnight only. M2 turn of the month (last day + first three). M3 200-day trend filter. M4 volatility-managed market (Moreira-Muir).

## Gates
- Stage A gate: net alpha t >= 2.0 and net return positive in at least 4 of 6 years.
- Stage B pass: net alpha t >= 2.0 and net return positive in at least 3 of 4 years.
- 18 strategies are screened, so about one false gate-pass is expected by chance in Stage A; Stage B is the real test.
- Known bias: survivors-only data flatters anything that buys losers or weak companies (S4, S5) and penalises anything that shorts them.
