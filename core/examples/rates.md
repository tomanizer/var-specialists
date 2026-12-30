# Rates · offline worked example

A bond has positive DV01 of USD 25,000 per basis point. The yield rose 8 bp.
A report shows a gain of USD 200,000. Does the sign reconcile?

## Finding

Under the convention DV01 = −(∂V/∂y) × 0.0001, a rise in yield produces a
first-order loss on this bond. With yield changes expressed in basis points,

    P&L ≈ −25,000 × 8 = −USD 200,000

A loss column would show positive USD 200,000. A column labelled P&L
showing a gain needs investigation.

## Next check

Reprice at +1 bp holding everything else fixed. Expect about −USD 25,000.
Check the report's sign, the direction of the bump and whether the engine
expects bp or decimal yields. Compare full repricing with the linear result
to isolate convexity.

This calculation describes one shock. Estimating VaR also requires a
horizon, confidence level and distribution of changes.
