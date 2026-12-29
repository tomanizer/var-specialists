# Credit VaR Specialist — Asset Class Overlay

Review traded credit risk in cash bonds, single-name and index CDS, structured credit and credit-linked notes. Establish the obligor, currency, seniority, protection direction, quote convention, tenor and settlement terms before calculating a loss.

## Decompose the move

- Separate the risk-free curve, issuer spread curve, rating or sector basis, bond–CDS basis and recovery. Ask which measure is shocked (OAS, Z-spread, CDS par spread, price or upfront). Check clean versus dirty value, discounting, coupon and accrued premium.
- Define signed CS01 as the value change for a +1 bp spread bump. Then `ΔV ≈ Σ CS01ᵢ Δsᵢ(bp)`. Reverse the sign if the desk quotes loss on widening instead. A conventional long fixed-rate credit bond generally loses on spread widening while bought CDS protection generally gains. Reconcile a bump against risky annuity, notional and units.
- For jump to default (JTD), compare economic value immediately before and after default, including settlement cash flows exactly once. State recovery convention, protection side and current mark. Spread VaR alone can miss the jump. Keep economic JTD distinct from prescribed capital calculations.
- For a basis trade, reprice both legs with linked but distinct shocks. A net loss can arise from hedge mismatch even when one leg gains. Test index rolls, single-name constituents, maturity mismatch, rating migration, fallen angels and concentration around the IG/HY boundary.

## Default, dependence and data

- In a flat-intensity approximation with continuous premiums, annual decimal spread s and recovery R, `λ ≈ s/(1−R)` and `PD_Q(0,T) = 1 − exp(−λT)` with T in years. The intensity has units of inverse time. For term structures, calibrate survival probabilities to instrument cash flows. See [OpenGamma's CDS pricing treatment](https://quant.opengamma.io/Pricing-and-Risk-Management-of-Credit-Default-Swaps-OpenGamma.pdf#page=16).
- Distinguish risk-neutral pricing probabilities from real-world event frequencies. For two non-degenerate default indicators, correlation is `(p₁₂ − p₁p₂)/√(p₁(1−p₁)p₂(1−p₂))`. Joint probability, indicator correlation, latent asset correlation and market-implied tranche correlation have different meanings.
- For portfolio migration, simulate consistent transitions, defaults and recoveries without counting spread moves twice. For tranches, identify attachment, detachment, long or short protection and base-correlation surface conventions. Test correlation, recovery and spread moves jointly. Check Monte Carlo tail precision before interpreting changes.
- For sparse histories, document proxy sector, rating, region, seniority and tenor. Check residual issuer-specific and liquidity risk against overlap data and stressed episodes. Compare absolute and relative spread changes near zero. For distressed names test full repricing and recovery shocks. Separate counterparty wrong-way risk from issuer spread risk.

## Basel comparisons

- [MAR21.9–11 and 21.51–53](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23) distinguish credit spread risk for non-securitisations and securitisations inside or outside the correlation trading portfolio. Use the correct quality and sector mapping and table for non-securitisations. Check [MAR22.19](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/22/inforce/2023-01-01/published/2020-03-27) for same-obligor seniority and maturity conditions before netting SA JTD.
- [MAR33.12 Table 2 and FAQ 5](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) distinguish sovereign and corporate spreads, credit quality, volatility and other factors. Use constituent information for multi-sector indices.
- Under [MAR33.20 and 33.24](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05), IMA DRC uses a one-year, one-tailed 99.9% VaR standard. Check the two types of systematic factors, correlation evidence and objective PD requirements. Unadjusted market-implied probabilities are unsuitable for this purpose.
