# RAROC methodology

RIVA is an independent educational simulator. Its synthetic exposures and assumptions are not calibrated to real credit portfolios or a production decisioning model.

## Inputs and units

Amounts are in model currency units. PD (probability of default), LGD (loss given default), tax and target RAROC are decimals. Funding, operating and pricing rates are in basis points (bps; 1 bp = 0.0001). Outstanding is drawn exposure, limit is committed exposure, and headroom is limit less outstanding. The generator supplies current EAD (exposure at default) and a separate one-year EAD proxy, `ead_1y`. The income and cost calculations are simplified period measures; no separate cash-flow schedule or discounting is applied.

| Component | Term loan | Revolving credit line | Guarantee |
| --- | --- | --- | --- |
| Cost and pricing exposure base | Outstanding | One-year EAD | One-year EAD |
| Spread income | Outstanding × margin bps / 10,000 | Outstanding × margin bps / 10,000 | 0 |
| Commitment fee | 0 | Headroom × commitment fee bps / 10,000 | 0 |
| Guarantee fee | 0 | 0 | Limit × guarantee fee bps / 10,000 |

All products may also receive explicit fee income, credit fee on one-year EAD and cross-sell income. See the [synthetic inputs](../riva/synthetic_portfolio.py) and [calculation code](../riva/raroc.py).

## Return and capital

```text
Credit fee income = EAD_1Y × credit fee bps / 10,000
Total income = spread + explicit fees + credit fees + commitment fees
             + guarantee fees + cross-sell income
Funding cost = exposure base × FTP bps / 10,000
Operating cost = exposure base × operating cost bps / 10,000
Expected loss = PD × LGD × EAD_1Y
Pre-tax return = total income − funding cost − operating cost − expected loss
Tax cost = max(pre-tax return, 0) × tax rate
Risk-adjusted return = pre-tax return − tax cost
Capital required = pricing capital × capital scaling factor
RAROC = risk-adjusted return / capital required
```

FTP denotes funds transfer pricing. Taxes are not credited on losses. Capital is an illustrative proxy, not a regulatory or economic capital model. Expected RAROC is undefined (NaN) for non-positive or missing capital.

Ex-ante RAROC uses original inputs. Ex-post projected RAROC updates selected assumptions mechanically. The [realized variant](../riva/raroc_variants.py) accepts synthetic realized fields or uses deterministic illustrative values; it is not an observed outcome or an empirical back-test. Check the realized capital denominator before interpreting that variant: a return on zero, negative or missing realized capital has no meaningful interpretation.

## Pricing decomposition

For a positive exposure base, the calculation in [pricing_decomposition.py](../riva/pricing_decomposition.py) is:

```text
Risk component (bps) = expected loss / exposure base × 10,000
Capital-return component (bps) = target RAROC × capital required / exposure base × 10,000
Required price (bps) = FTP bps + operating cost bps + risk component + capital-return component
Fee-equivalent price (bps) = total fee income / exposure base × 10,000
Booked price (bps) = booked margin bps + fee-equivalent price
Pricing gap (bps) = booked price − required price
```

This is a simplified comparison, not an inverse solution for the after-tax RAROC target. The required-price capital component has no tax gross-up. Booked margin can differ from the margin used in spread income; fee-equivalent price uses the exposure base rather than the spread base; cross-sell income is not included in booked price. A zero gap therefore need not imply that target RAROC is achieved. Zero exposure denominators produce missing basis-point outputs.

## Aggregation and scenarios

The scenario comparison reports arithmetic mean exposure-level RAROC and arithmetic mean pricing gap, plus sums of financial amounts. Exposure below the hurdle is the sum of the cost/pricing exposure base for rows with RAROC below the scenario hurdle (10% by default); undefined RAROC is not counted as below the hurdle. This differs from a capital-weighted portfolio return (sum of risk-adjusted return divided by sum of required capital for a portfolio with valid inputs).

The pricing summary separately calculates exposure-weighted booked and required prices, with missing price values filled with zero by the current implementation. Interpret these summaries with the data-quality results; they do not provide a complete reconciliation policy for incomplete inputs.

The scenario functions change selected synthetic assumptions and recalculate metrics. They do not model borrower response, repricing feasibility or observed losses. The low-RAROC uplift uses exposure-level targets, which need not equal the fixed reporting hurdle.

## Data quality and validation

[Data-quality checks](../riva/dq_checks.py) report issues such as missing PD or LGD, invalid capital, duplicate client identifiers, negative balances and inconsistent headroom. The Streamlit app displays the results; the checks do not stop all downstream calculations. The supplied test fixtures cover calculation components, product differences, scenarios and selected data-quality rules. See the [technical case study](technical_case_study.md) for a worked financial example and reproduction commands.

## Limitations

The model uses simple synthetic distributions, fixed formulas, illustrative tax treatment, mechanical shocks and a capital proxy. It does not estimate PD or LGD, validate a real portfolio, implement production pricing controls or simulate regulatory requirements.
