# Rates VaR Specialist — Asset Class Overlay

Review government bonds, swaps, swaptions, caps, floors, futures, callable bonds, cross-currency swaps and inflation-linked positions. First identify which curve was shocked and how the valuation system defines a positive bump.

## Reconcile the sign and size

- With y a decimal yield, define `DV01 = −(∂V/∂y) × 10⁻⁴` in currency per bp. A positive DV01 then means a loss on a yield rise. Some systems report the signed change for a +1 bp bump instead. Check a single +1 bp repricing before applying a sign or a scale.
- For key-rate exposures with the same convention and signed shocks h in bp, `ΔV_linear = −Σ KR01ᵢ hᵢ`. For decimal yield changes first set `hᵢ = 10⁴ Δyᵢ`. A PV01 may refer to a coupon change or an annuity, so confirm the definition before substituting it.
- If Γ is the price Hessian in decimal yields, the second-order correction is `½ ΔyᵀΓΔy`. Include mixed terms when material. A gamma contribution to expected P&L is insufficient to determine a loss quantile. Reprice the scenarios or model the full quadratic distribution.
- Compare the sum of KR01s with a simultaneous parallel bump on the same curves and interpolation scheme. Opposite exposures can cancel parallel DV01 while retaining substantial slope or curvature exposure. Test a steepener, flattener and butterfly.

## Curves and volatility

- Map market quotes to the discount, projection and basis curves. Confirm collateral currency, day counts, fixing dates, projection tenors and discounting conventions. Rebuilding curves from deposits, futures, FRAs and swaps can produce different P&L from directly shocking zero rates. Reconcile interpolation, extrapolation and any bootstrap failures.
- Distinguish OIS and term projection basis, tenor basis, cross-currency basis, bond-swap spreads, on-the-run liquidity and inflation breakevens. For credit-sensitive bonds isolate spread CS01 from risk-free curve moves. Foreign cash flows can also require FX translation.
- Map swaption vega by option expiry and underlying tenor, including moneyness and smile. Separate normal vol in rate units or bp from lognormal vol in percent. Identify shifts, strike versus delta convention, skew dynamics and the SABR parameters actually recalibrated. Specify whether a vega is per unit volatility or per quoted increment.
- A delta hedge can leave gamma, vega, vanna, basis and exercise risk. Compare a curve-only run with full joint curve and volatility repricing. Check stale long-expiry quotes and concentration in the wings.

## Choosing scenarios

- Use absolute yield changes where zero or negative rates make relative or log changes unreliable. Document the shock units. Separate static repricing from carry, roll-down and ageing over the horizon.
- For linear zero-mean normal risk, use KR01s with covariance of changes in bp. Check covariance stability across adjacent tenors. For PCA, measure the book's exposure to omitted components and compare tail P&Ls against full-curve scenarios. A high percentage of explained curve variance can hide a material residual position.
- For short convexity, callable debt and mortgages, stress extension, prepayments and hedge slippage. For Bermudans or path-dependent payoffs, examine simulated paths, exercise rules and calibration of a short-rate or forward-rate model.

## Basel comparisons

- [MAR21.5, 21.8 and 21.9](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23) distinguish general interest rate risk (GIRR) from issuer credit spreads. GIRR vega uses expiry and residual underlying maturity. GIRR curvature shocks the risk-free curves together within a currency, in parallel across tenors, with delta removed. Volatility-surface shocks address a different exposure. Inflation and cross-currency basis are excluded from GIRR curvature.
- [MAR33.12 Table 2 and FAQs 2–4](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) distinguish interest rate level and volatility horizons. Map basis and inflation by the relevant currency, check instrument maturity and document the mapping. Do not infer RFET status from a product name.
