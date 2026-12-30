# Cross-Asset · offline worked example

Can the portfolio's 99% VaR exceed the sum of both desk VaRs?

## Finding

Yes. Use 500 equally likely dates. Desk A loses 100 on dates 1–3 only.
Desk B loses 100 on dates 4–6 only. All other losses are zero. Sum the
two losses on each date before sorting.

At 99%, take the 495th smallest loss (inverse empirical CDF). For expected
shortfall, average the five worst losses.

    Position      Zero losses    Losses of 100    VaR    ES
    A                     497                3      0    60
    B                     497                3      0    60
    Portfolio             494                6    100   100

The VaR diversification benefit is 0 + 0 − 100 = −100. A percentage
benefit would divide by zero. ES has a positive benefit of 60 + 60 − 100 = 20.

## Next check

Confirm that both desks use the same dates, scenario weights, horizon and
reporting currency. Sorting the desks independently changes their dependence.
Averaging only losses strictly above VaR would miss the zeros needed in
each desk's tail and leave the portfolio with no observations.
