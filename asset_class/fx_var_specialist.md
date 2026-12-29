# FX VaR Specialist — Asset Class Overlay

Review spot, forwards, FX swaps, cross-currency exposures, non-deliverable forwards (NDFs), options and structured products. Begin with the quote, base and counter currencies, reporting currency, position side and fixing convention.

## Quotes, translation and curves

- Define A/B as units of B per unit of A. If A/B changes by simple return r, the inverse changes by `1/(1+r) − 1`. Log returns change sign exactly. State whether a rise represents appreciation of the held currency.
- Generate a consistent set of N−1 independent currency coordinates for N currencies. Common-base rates can be statistically correlated. Derive crosses by multiplication or division in each scenario. Check triangular identities, aligned timestamps and bid/ask effects before diagnosing a correlation problem.
- For a foreign asset worth V in its own currency, report `S₁V₁ − S₀V₀` when S is reporting currency per unit of foreign currency and there are no cash flows. Check whether a separate FX hedge or desk translation already captures part of that move.
- For a simple deliverable forward receiving one unit of foreign currency against strike K, value in domestic currency is `S D_f − K D_d` under consistent discount factors and no extra basis adjustment. Implied forward is `S D_f/D_d`. Reconcile collateral, settlement dates, both curves, forward points, cross-currency basis and any FX swap near leg.

## Nonlinear exposures and regime shifts

- Identify spot versus forward delta, premium adjustment, ATM convention and smile interpolation. For matched call and put deltas the simple risk reversal is call vol minus put vol. A smile butterfly can be the average wing volatility less ATM. A market strangle quote can require a price-matching conversion.
- Stress spot, rates, volatility term structure, risk reversal and butterfly jointly. Inspect vanna and skew. For barriers or target redemptions, check monitoring windows and intraday paths. Two equal closes can correspond to different knock-out outcomes.
- For an NDF, obtain the fixing source, fixing time, settlement currency, holiday calendars and contractual payoff formula. Distinguish fixing basis, convertibility risk and onshore/offshore divergence. Do not assume all contracts settle in the same currency.
- For pegs and managed regimes compare the calibration window with break and gap stresses. The [SNB announcement of 15 January 2015](https://www.snb.ch/public/asset/en/www-snb-ch/publications/communication/press-releases/2015/pre_20150115/publications0_en/pre_20150115.en.pdf) concerned a floor on EUR/CHF of CHF 1.20 per EUR. Inverting the quote reverses the direction of the bound.
- For emerging markets, test devaluation, capital controls, market closure and fixing disruptions. Separate market loss from settlement counterparty risk. Check time-zone cutoffs and the independence of data sources in observed cross rates.

## Basel comparisons

- [MAR21.14 and 21.86–89](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23) define reporting-currency FX factors and the supervisory conditions for a base-currency approach. Decompose non-reporting currency crosses and account for translation. Check specified pairs and eligible crosses separately for risk weight treatment.
- [MAR11.3](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/11/inforce/2023-01-01/published/2020-03-27) sets supervisory conditions for structural FX exclusion, including policy approval. Internal designation alone is insufficient.
- [MAR33.12 Table 2, footnote 1 and FAQs 2–4](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) use specified pairs and qualifying crosses for spot risk. USD/MXN is among the 10-day pairs. FX volatility has a 40-day baseline horizon. Check instrument maturity and use the relevant interest rate mapping for cross-currency basis.
