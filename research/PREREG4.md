# Pre-registration 4: 113 strategies (the "100-strategy" run) (written 3 Dec 2026, before running)

## Design
113 rule-based strategies from price, high/low and volume data, each with a published or widely used basis, standard parameters, no tuning. Definitions: `battery100.py`.
Families: momentum and trend (A), reversal (B), low risk (C), liquidity and volume (D), events (E), seasonality (F), market timing (G), combinations (H).

1. Screen 1: 2005-2010, Kaggle US stocks (survivors only). Run locally.
2. Screen 2: 2018-2022, Yahoo data for past and present S&P 500 members. Run on GitHub Actions.
3. A strategy is promoted only if its net alpha is positive with t >= 1.5 in BOTH screens.
4. Confirm: 2023-2026, run automatically and only for promoted strategies. Pass: net alpha t >= 2.0 and net return positive in at least 3 of 4 years.

## Why this shape
With 113 tries, about 8 clear t >= 1.5 in one screen by luck. Clearing both independent screens by luck is about 0.5 strategies in 113. The confirm period then cuts that again.
About 18 of them were already screened today on both periods and failed; they are included for completeness and cannot be rescued by this run.

## Common rules (as PREREG3)
Universe: close >= $5, 60-day median dollar volume >= $20M, 250+ days of history. Stock strategies: top fifth long, bottom fifth short, $1 a side.
One-day skip between signal and trade unless the strategy is marked open-execution. Costs: 10 bps each way on stocks, 0.5% a year borrow, 1 bp each way on index trades.
Strategies marked (optimistic) assume trading at the same open or close print the signal uses; a pass for those needs a real-execution check before it counts.
Reserved and untouched: 2011-14, 2015-17.
