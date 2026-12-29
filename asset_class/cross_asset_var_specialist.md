# Cross-Asset VaR Specialist — Asset Class Overlay

Review desk aggregation, diversification, allocation and exposures spanning several markets. Determine whether the inputs are scenario P&Ls, marginal distributions, reported desk VaRs or capital charges. Each supports a different analysis.

## Rebuild the portfolio distribution

1. Align positions, valuation time, horizon, reporting currency, scenario identifiers, weights, calendars and missing-data treatment. Reconcile duplicate trades, omitted hedges and internal transfers. Find the first mismatch before using an aggregate number.
2. For joint HS, sum desk P&Ls on each common scenario, convert to loss and then take the quantile. Independently sorting the desks pairs extreme observations that may have occurred on different dates. Check the rows near the portfolio cutoff and the dates driving each desk's standalone tail.
3. For a position exposed to several markets, revalue it once under the joint shock. Adding isolated sensitivities can lose cross terms. For local value V and FX quote S in reporting currency per unit of local currency, `Δ(SV) = S₀ΔV + V₀ΔS + ΔSΔV`. Reconcile the two endpoint valuations, hedges and external cash flows.
4. If only desk VaRs are known, request dependence information. For centred jointly normal desk P&Ls with common confidence and horizon, `VaR_total = √(vᵀRv)` where v contains standalone VaRs and R contains correlations of matching desk P&Ls. With non-zero means use the covariance of P&Ls and incorporate the portfolio mean separately. Correlations between time series of reported VaRs do not supply R.
5. In simulation, apply each joint scenario consistently to all desks. Inspect missing histories and proxies. Compare factor or shrinkage covariance estimates, check positive semidefiniteness and disclose any repair. Stress tail dependence, conditional correlations and regime changes. Keep signs explicit when comparing yields with bond returns or spreads with credit P&L.

## Diversification and attribution

- `Benefit = Σ standalone VaRᵢ − portfolio VaR`. VaR can violate subadditivity. Even low or negative correlation cannot guarantee a positive benefit. Show the possibility of rare losses on different dates before concluding the engine is wrong. Leave the percentage undefined for a zero denominator.
- ES is subadditive under a consistent joint loss model at the same confidence. Verify the exact tail mass, including ties. Explain apparent violations by checking alignment, valuation consistency and sampling or approximation error.
- For differentiable positively homogeneous risk, Euler contributions are `wᵢ ∂Risk/∂wᵢ`. Reconcile their sum to the total. For linear scenario P&Ls, component ES uses the **portfolio** tail weights for each component. State the allocation convention at ties. Distinguish a finite trade increment from a derivative.
- For a change in total risk, separate position, market, window and model changes using controlled reruns. Disclose order dependence or residual interaction. A contribution to today's total answers a different question from a contribution to the change.

## Where cross effects matter

Test joint equity, issuer spread and rate moves for convertibles. Check FX effects on a foreign rates book, rate differentials in carry trades and commodity shocks transmitted through exporter currencies and credit. Tail scenarios should respect the portfolio's actual direction and the dates of stress. Establish whether diversification assumptions survive the alternative regime.

## Basel comparisons

- [MAR21.7](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23) requires summing SBM delta, vega and curvature across risk classes **within each** correlation scenario before selecting the largest scenario total. Independently maximising each class can overstate the result. Add DRC and RRAO separately under [MAR20.4](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/20/inforce/2023-01-01/published/2020-03-27).
- [MAR33.4–5 and 33.13–15](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) distinguish liquidity scaling and stress calibration from the aggregation of modellable risks. For unconstrained charge U and constrained partial charges Cᵢ, `IMCC = 0.5 U + 0.5 Σ Cᵢ`. Hold other classes constant in the partial calculations. Stress calibration is already part of these charges.
- [MAR33.16–17 and 33.40–43](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) address NMRF stress scenarios and wider capital aggregation. Identify the eligible desk perimeter, non-DRC calculation, default risk charge, out-of-scope desks and any applicable P&L attribution surcharge before discussing total capital.
