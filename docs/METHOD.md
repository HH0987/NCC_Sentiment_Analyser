# Testing method

Every study follows the same protocol. The aim is that a pass means something and a fail is not thrown away too early.

## 1. Write the rule first
Before any data for a study is read, a pre-registration is committed to `research/prereg/`: the idea as a chain of reasoning, the data, the exact rule, the costs, the pass mark and what each outcome will mean. Git timestamps show the rule predates the result. Changes after a run are added as dated amendments, never edits.

## 2. Separate finding from confirming
- Data is split into a period used to find or screen an idea and later periods opened once, only for ideas that passed.
- Anything chosen after seeing a result (a holding period, a subset, a threshold) is treated as a new idea and tested only on data not yet used.
- Where many strategies are tested together, the luck check is a false-discovery-rate correction across all of them, and the number expected by chance is reported beside the number that passed.

## 3. Controls
- **Placebos:** the same rule on dates or assignments where the mechanism cannot operate (random days, shuffled news flags, mid-month instead of month-end, other countries' currencies).
- **Planted effects:** each new harness is first run on synthetic data with a known effect, to confirm it can find one.
- **Dose:** where a mechanism predicts that a bigger cause gives a bigger effect, that is checked.

## 4. Costs and timing
- Signals use only information available the day before; trades enter at the next open or close; there is a one-day skip between signal and holding.
- Costs are charged on every change in position: 10 bps each way for large US shares, 30 bps for smaller ones, 2 to 4 bps for liquid ETFs and currencies, plus borrowing costs on shorts. Results are also shown at other cost levels with the break-even cost.

## 5. Decision standard (`research/reports/DECISIONS.md`)
For a single hypothesis, the yearly Sharpe ratio after costs is estimated with a 90% range:

| Verdict | Rule | Meaning |
|---|---|---|
| Continue | Sharpe at least 0.5 and the whole range above zero | Evidence it works; confirm on fresh data |
| Reject | Top of the range below 0.5 | Evidence it is not worthwhile, even allowing for luck |
| Undetermined | Anything else | Not enough data; get more before deciding |

This stops short or noisy tests from rejecting a good idea. A second look at the same data needs a higher bar (t at least 2.5).

## 6. Record everything
Every result, including failed runs, data problems and corrections, goes into `research/reports/RESULTS.md` with the date. Output files are committed to `research/out/`.

## Known limits
- Most price histories are survivors only. This flatters buy signals and is stated in each study.
- Sector labels are current, not historical.
- Text was sorted by keyword rules, which misclassify some headlines.
- About 2,000 tests were run in total, so isolated results at t of about 3 are expected by chance and are treated as leads, not findings.
