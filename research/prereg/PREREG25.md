# Pre-registration 25: does random feature search find anything that lasts? (written before running)

## Question
If we combine features at random and keep the ones that back-test well, do they keep working afterwards? This measures how much of a good back-test is luck, for this data.

## Experiment
- Data: the lab store (S&P 500 members, 108 mechanical features from PREREG12, each ranked within sector).
- 400 strategies drawn at random (seed 0): each adds two different features, each with a random sign. Long the top fifth, short the bottom fifth within sector, usual costs.
- Search period: 2012-2019. Hold-out: 2020 to the end of the data. A strategy is "found" using the search period only.

## Measures
1. Across all 400: does the search-period t predict the hold-out t? (rank correlation)
2. The 20 best by search-period t: their average hold-out t and Sharpe, against the average of all 400.
3. How many are CONTINUE in the search period, and how many of those are CONTINUE again in the hold-out, against the number expected by luck.

## Reading
- Rank correlation above 0.15 and the top 20 averaging a hold-out Sharpe of 0.3 or more: searching finds something that lasts; worth refining.
- Otherwise: on this data, a good back-test from random search is luck, and searching harder will only produce more of it.
- The hold-out has been opened before for single models; this is one population-level look. 1 try.
