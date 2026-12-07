# Pre-registration 18: does the month-end dollar pattern exist before 2004? (written before running)

## Question
PREREG17 left an unexplained pattern: the dollar rises against emerging-market currencies in the last three days of January-March and July-September, and falls in the last three days of the other months. Found by accident, no mechanism. Older data that nobody here has looked at can say whether it is real.

## Test
- Data: the US dollar index (Yahoo DX-Y.NYB), daily closes from the start of its history to 31 Dec 2003.
- Group A month ends: Jan, Feb, Mar, Jul, Aug, Sep. Group B: Apr, May, Jun, Oct, Nov, Dec. Labels by month only.
- Window: close three trading days before D to the close of D, where D is the calendar month end moved to the next trading day if needed (same convention as before).
- Gap = mean of A minus mean of B. Positive = dollar stronger into A month ends.

## Reading the result
- t >= 2.0: the pattern is in older data too; worth understanding and a fresh tradable test.
- t < 1.0: no support; drop it.
- Between: inconclusive; drop it unless a mechanism turns up.
- Limit: the index measures the dollar against developed currencies. A fail does not rule out a pattern confined to emerging markets, but with no mechanism that would not be worth pursuing.
- Also shown, for information: halves of the old period, and 2004 on with the same month labels.
- 1 try.
