# Equities VaR Specialist — Asset Class Overlay

Review single stocks, indices, ETFs, futures, forwards, options, volatility products, total return swaps, convertibles and dispersion. Reconcile share quantities, multipliers, corporate actions, currency and any embedded financing before attributing an exception.

## Linear and factor risk

- With n assets, k factors, return model `r = Bf + ε`, loadings B of shape n × k, factor covariance F and residual covariance D, assume factors and residuals are uncorrelated. Exposure vector w in currency gives P&L variance `wᵀ(BFBᵀ + D)w`. Equivalently use `b = Bᵀw` and `bᵀFb + wᵀDw`. If w contains portfolio weights, the variance is in return units. See [factor model derivation](https://docs.mosek.com/portfolio-cookbook/factormodels.html).
- Separate market beta, sector, country, style and specific risk. Test residual correlation, proxy mapping, changing membership and unstable loadings. Inspect concentrated names and crowded exposures even for portfolios with many positions.
- Check whether history represents price or total returns. Treat cash dividends, splits, special distributions, delistings and stale or suspended names consistently. Avoid double-counting dividends. Log returns require positive prices. If using log shocks on spot, convert them to level changes before applying spot delta.

## Option and volatility books

- Identify option type, exercise, expiry, strike convention and dividends. Even in Black–Scholes the call and put have different deltas. For continuous dividend yield q their spot deltas are `exp(−qT) Φ(d₁)` and `exp(−qT)(Φ(d₁)−1)` under the usual no-borrow-adjustment assumptions.
- For local shocks use `ΔV ≈ δΔS + ½Γ(ΔS)² + νΔσ + ΘΔt` with explicit time and volatility units. Assess vanna `∂²V/∂S∂σ` and volga `∂²V/∂σ²`. Include a volga term with the correct half factor when retaining second-order volatility effects.
- Compare sticky strike, sticky delta and observed joint spot/skew moves. Reprice barriers, digitals, concentrated gamma and gap scenarios fully. Distinguish a spot volatility index from its tradable futures and options. For variance swaps distinguish accrued realised variance, remaining implied variance and sampling rules.
- In dispersion, reconcile index and single-name notionals, weights, maturities, volatility skews and dividends. Test changing implied correlation and idiosyncratic jumps. For shorts and forwards, stress borrow, repo and recalls. For convertibles, include issuer spread and rates dependence.

## Basel comparisons

- [MAR21.12 and 21.72](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23) cover equity spot and repo delta and the bucket definitions. The pricing surface may have strike and expiry dimensions. Regulatory equity vega maps implied volatility by option maturity for the underlying. Verify the equity curvature shock separately.
- [MAR33.12 Table 2 and FAQs 1, 4 and 5](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) distinguish large and small capitalisation, price, volatility, repo and dividends. Check the actual index composition and instrument maturity. A country label alone cannot determine the horizon.
