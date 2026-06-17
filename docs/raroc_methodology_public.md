# RIVA Public RAROC Methodology

## Purpose

RIVA is a synthetic educational simulator for learning simplified RAROC and price-calibration mechanics. It is not investment advice, not lending advice, not a bank production model, not based on real bank data, not based on employer data, not based on proprietary assumptions, and outputs are illustrative rather than decisioning tools.

## Public-safety note

All data is generated synthetically. Formulas are simplified and methodology-general. The project avoids employer names, internal model names, confidential terminology, private assumptions, real customers, and production claims.

## Core RAROC formula

```text
RAROC = Risk-Adjusted Return / Capital Required
Risk-Adjusted Return = Total Income - Funding Cost - Operating Cost - Expected Loss - Tax Cost
```

## Revenue components

RIVA separates spread income, explicit fee income, credit fee income, commitment fee income, guarantee fee income, and cross-sell income. Product type determines which income sources are meaningful.

## Funding cost

Funding cost is calculated as:

```text
Funding Cost = Exposure Base x FTP bps / 10000
```

The exposure base is outstanding for term loans and one-year expected EAD for revolving credit lines and guarantees.

## Operating cost

Operating cost is calculated as:

```text
Operating Cost = Exposure Base x Operating Cost bps / 10000
```

## Expected loss

Expected loss is calculated as:

```text
Expected Loss = PD x LGD x EAD_1Y
```

## Taxes

Tax cost is applied only to positive pre-tax return:

```text
Tax Cost = max(Pre-Tax Return, 0) x Tax Rate
```

This avoids modeling tax credits on losses in the educational simulator.

## Capital required

Capital required is calculated as:

```text
Capital Required = Pricing Capital x Capital Scaling Factor
```

If capital required is zero or missing, RIVA returns `NaN` for RAROC and lets data-quality checks flag the row.

## RAROC variants

Ex-ante RAROC uses expected synthetic inputs at pricing time. Ex-post projected RAROC applies updated synthetic assumptions such as PD, LGD, FTP, OpEx, or utilization changes. Realized RAROC uses synthetic realized fields if present; otherwise it generates illustrative synthetic realized fields.

## Pricing decomposition

RIVA decomposes required price into:

```text
Required Price bps = Funding Component + Operating Component + Risk Component + Capital Return Component
Pricing Gap bps = Booked Price bps - Required Price bps
```

The gap is an educational comparison, not a recommendation or approval tool.

## Product-specific treatment

Term loans earn spread on outstanding and use outstanding as the cost exposure base. Revolving credit lines earn spread on outstanding plus commitment fees on headroom and use `EAD_1Y` as the cost exposure base. Guarantees are primarily fee-based and use `EAD_1Y` as the cost exposure base.

## Monitoring and back-testing

RIVA includes scenario comparison and RAROC variants to show how assumptions can be refreshed and compared over time. Monitoring is educational and synthetic; it does not validate real portfolios.

## Limitations

RIVA uses simple distributions, fixed formulas, simplified costs, illustrative taxes, and mechanical scenarios. It does not model customer behavior, governance, validation, real calibration, approval policy, market constraints, or production controls.

## Glossary

- `PD`: probability of default.
- `LGD`: loss given default.
- `EAD_1Y`: one-year expected exposure at default.
- `FTP`: funds transfer pricing rate.
- `OpEx`: operating cost.
- `Pricing Capital`: synthetic capital proxy.
- `Capital Scaling Factor`: educational translation factor.
- `RAROC Target`: simplified target return threshold.
- `Required Price`: simplified price needed to cover cost, expected loss, and target capital return.
- `Pricing Gap`: booked synthetic price less required synthetic price.
