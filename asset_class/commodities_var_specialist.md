# Commodities VaR Specialist — Asset Class Overlay

Review energy, emissions, metals and agricultural books across physical supply, futures, swaps, options and spreads. Identify grade, location, delivery window, contract unit, currency and position direction before calculating risk.

## Reconcile the trade

- Build a signed quantity by delivery contract. Translate prices to a consistent physical unit and apply correct lot sizes and hedge ratios. A gasoline crack spread can combine USD per gallon with USD per barrel. Use [CME's 42 US gallons per barrel conversion](https://www.cmegroup.com/education/whitepapers/discover-the-relationship-between-crude-oil-and-its-refined-products) where applicable. Check a 3:2:1 refinery hedge separately from a 1:1 crack.
- For a spark spread convert the fuel input using the plant's heat rate and include carbon or other variable costs if specified. Check power delivery hours, daylight-saving changes, baseload versus peak blocks and losses. For crush or processing spreads confirm output yields and units.
- For a calendar spread, opposite contract deltas can cancel a parallel move while leaving slope, roll and delivery risk. Compute `ΔV_linear = Σ Qᵢ ΔFᵢ` with Q including the contract multiplier and sign. Test month-specific moves. Reprice spread options jointly, including cross-gamma and implied volatility.
- Separate grade, location, freight, timing and physical-financial basis. Test regional hub dislocations, refinery outages, delivery constraints and squeezes. A liquid benchmark hedge can leave large local residual risk. Identify hedges crossing currencies and settlement conventions.

## Curves and tails

- Map historical contracts to the current delivery grid explicitly. Avoid artificial price jumps from continuous series at rolls. Check expiry, notice dates, stale back months, proxy interpolation and the residual between a physical exposure and its financial hedge.
- Examine seasonality, calendar shape and correlation by contract distance. Compare a full history with seasonally conditioned shocks, disclosing the smaller effective sample. The Samuelson effect describes a tendency for volatility to rise towards delivery. Test it by product and season before imposing it.
- For storable commodities test the relation between spot, financing, storage and convenience yield. Contrast with capacity constraints and limited storability in power. Do not impose one universal term-structure model.
- If prices or spreads can reach zero or turn negative, log-price processes and relative shocks near zero require special care. Test arithmetic price changes or a process admitting negative values. For jump, mean-reverting or multi-factor models, reconcile joint outright and spread tails, including overlapping delivery periods.
- For curve PCA, compare omitted location, season and contract-specific risks with full historical revaluation. Evaluate inventory, policy and supply disruptions as separate stresses when observations are sparse.

## Basel comparisons

- [MAR21.13, 21.23 and 21.81–82](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23) define commodity delta by the specified price, delivery terms and maturity. Check the electricity exception. Vega uses option maturity. Curvature shifts the tenors of the relevant constructed curve in parallel. Keep desk contract mapping separate from these regulatory definitions.
- [MAR33.12 Table 2 and FAQ 4](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05) distinguish commodity groups, price and volatility. Energy and carbon price risk has a 20-day baseline horizon and the corresponding volatility risk has 60 days. Check instrument maturity. Contract liquidity alone does not determine the mapping.
