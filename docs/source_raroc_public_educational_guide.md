# RAROC: A Public Educational Guide

> **Purpose**
> This document is a **generic educational explainer** of **RAROC (Risk-Adjusted Return on Capital)** and related pricing concepts. It is written for **public website posting** and is intentionally:
> - **institution-neutral**,
> - **non-confidential**,
> - **non-attributable**, and
> - **methodology-general rather than implementation-specific**.
>
> It includes the **main variables** commonly used in RAROC-style frameworks, while avoiding organization-specific calibration choices, targets, internal governance structures, implementation details, or proprietary parameter values.

---

# Contents

1. [What RAROC is](#1-what-raroc-is)
2. [Why RAROC matters](#2-why-raroc-matters)
3. [Core formula](#3-core-formula)
4. [The main variables](#4-the-main-variables)
5. [Return components](#5-return-components)
6. [Capital components](#6-capital-components)
7. [Typical product applications](#7-typical-product-applications)
8. [RAROC variants: ex-ante, ex-post projected, realized](#8-raroc-variants-ex-ante-ex-post-projected-realized)
9. [Pricing using RAROC](#9-pricing-using-raroc)
10. [Monitoring and back-testing](#10-monitoring-and-back-testing)
11. [Common strengths and limitations](#11-common-strengths-and-limitations)
12. [Glossary of variables](#12-glossary-of-variables)
13. [Short FAQ](#13-short-faq)

---

# 1) What RAROC is

**RAROC** stands for **Risk-Adjusted Return on Capital**.

It is a framework used to evaluate whether the expected return from a deal, product, client relationship, or portfolio is high enough relative to:
- the **costs incurred**,
- the **expected risk**, and
- the **capital required**.

At a high level, RAROC helps answer:

> **Is the expected reward adequate for the risk and capital consumed?**

RAROC is widely used in discussions about:
- risk-based pricing,
- portfolio steering,
- profitability management,
- and capital-efficient decision-making.

---

# 2) Why RAROC matters

A simple margin or accounting-profit view can miss important economic realities. For example:
- two deals may have the same spread but very different risk,
- two products may generate the same income but require different capital,
- and a deal that looks attractive on gross yield may be weak once funding cost, operating cost, expected loss, and capital usage are included.

RAROC helps by bringing these elements together into one analytical framework.

A RAROC-based approach is often useful when an institution wants to:
- compare opportunities consistently,
- price risk more explicitly,
- understand expected profitability before origination,
- and monitor whether expected profitability is still on track after booking.

---

# 3) Core formula

A generic conceptual form of RAROC is:

```text
RAROC = Risk-Adjusted Return / Capital Required
```

A more detailed representation is often written as:

```text
RAROC = (Income - Funding Cost - Operating Cost - Expected Loss - Taxes) / Capital Required
```

Depending on the framework, some elements may be grouped differently, annualized differently, or adjusted for accounting/tax conventions. However, the broad logic is usually the same:

- **Numerator** = economic return after relevant costs and expected risk cost.
- **Denominator** = capital needed to support the business.

---

# 4) The main variables

Below are the most common variables used in a general RAROC-style framework.

## 4.1 Revenue and pricing variables

- **IR** = Interest Rate
- **CS** = Client Surcharge / Client Spread / Margin
- **Fee** = Upfront or recurring fee income
- **CF** = Credit Fee
- **ComF** = Commitment Fee
- **BGF** = Bank Guarantee Fee (or other contingent fee)
- **XSell** = Cross-sell or relationship income (if included)

## 4.2 Exposure variables

- **Outstanding** = Drawn / utilized amount
- **Limit** = Total committed amount
- **Headroom** = Limit - Outstanding
- **Util** = Utilization ratio, often `Outstanding / Limit`
- **Exposure** = General exposure measure used for pricing, risk, or monitoring
- **EAD** = Exposure at Default
- **EAD_1Y** = Expected one-year EAD (or equivalent forward-looking exposure)

## 4.3 Risk variables

- **PD** = Probability of Default
- **LGD** = Loss Given Default
- **EL** = Expected Loss
- **R** = Correlation parameter (in some capital models)
- **M** or **m** = Effective maturity / tenor
- **MAM** = Maturity Adjustment Multiplier (if used)

## 4.4 Cost variables

- **FTP** = Funds Transfer Pricing rate / internal funding transfer rate
- **FC** = Funding Cost
- **OpEx** = Operating Expense / Operating Cost
- **OpEx%** = Allocated operating cost percentage
- **Tax** or **Tax Rate** = Tax assumption applied to return

## 4.5 Capital variables

- **PC** = Pricing Capital / Risk Capital / Credit Capital
- **RC** = Regulatory Capital (if used in the framework)
- **EC** = Economic Capital (if used)
- **TT1** = Target Tier 1 Capital or management capital proxy
- **SF1, SF2** = Scaling / translation factors
- **SF** = Combined total scaling factor

## 4.6 Steering variables

- **RAROC_Target** = Required risk-adjusted return threshold
- **GT** = Generic Tariff / modeled price
- **ATO** = Automated Tariff Override
- **MTO** = Manual Tariff Override

These variable names differ across institutions, but the conceptual roles are broadly similar.

---

# 5) Return components

The numerator of RAROC is the **risk-adjusted return**. It typically contains the following building blocks.

## 5.1 Income

Income may include one or more of the following:
- interest income,
- client spread or margin,
- credit or commitment fees,
- guarantee fees,
- and sometimes cross-sell or relationship income.

A simplified example for a drawdown-based product might be:

```text
Income = (IR or CS) × Outstanding + Fees
```

For a line-based or contingent product, part of the income may instead be tied to **Limit** or **Headroom** rather than only the drawn amount.

## 5.2 Funding cost

Funding cost reflects that assets are not financed for free. In many frameworks, it is represented using **FTP**.

A generic representation is:

```text
Funding Cost = FTP × Exposure Base
```

The exposure base could be:
- outstanding,
- expected outstanding,
- average exposure,
- or another product-specific exposure measure.

## 5.3 Operating cost

Operating cost is often allocated rather than directly observed at deal level. A common general structure is:

```text
Operating Cost = OpEx% × Exposure Base
```

The operating-cost percentage may depend on variables such as:
- size,
- risk category,
- client complexity,
- product type,
- service intensity,
- or operational burden.

## 5.4 Expected loss

Expected loss is the standard forward-looking risk cost and is often defined as:

```text
EL = PD × LGD × EAD
```

If the framework is one-year forward-looking, then `EAD_1Y` or another expected exposure measure is commonly used.

## 5.5 Taxes

Many RAROC frameworks include a tax effect, often represented by a tax rate or by applying a post-tax adjustment to return.

A simplified post-tax return structure is:

```text
Post-Tax Return = Pre-Tax Return × (1 - Tax Rate)
```

---

# 6) Capital components

The denominator of RAROC is the capital required to support the business.

## 6.1 Pricing capital or risk capital

At the most granular level, the framework may start with a measure such as:
- pricing capital,
- credit-risk capital,
- regulatory capital,
- or economic capital.

Which one is used depends on the design of the methodology.

## 6.2 Capital translation / scaling

In many frameworks, the granular capital measure is not the same as the broader management capital concept used for steering. Therefore one or more scaling factors may be applied.

A common generic form is:

```text
Capital Required = PC × SF
```

or

```text
Capital Required = PC × SF1 × SF2
```

Where scaling factors can be used to bridge from a product-level capital estimate to a broader management-capital view.

## 6.3 Maturity and other adjustments

Some frameworks additionally include adjustments related to:
- effective maturity,
- portfolio overlays,
- model structure,
- or other capital translation choices.

These details vary widely and should be interpreted as framework-specific rather than universal.

---

# 7) Typical product applications

RAROC can be applied consistently across products, but the **income base**, **exposure base**, and **pricing mechanics** can differ.

## 7.1 Term loans

For a simple term loan, the income base is often the **outstanding amount**.

Typical variables used:
- `Outstanding`
- `IR` or `CS`
- `FTP`
- `OpEx%`
- `PD`, `LGD`, `EAD`
- `PC`, `SF`

## 7.2 Revolving credit lines

For revolving products, there may be a mix of:
- spread earned on **Outstanding**,
- fee charged on **Limit**,
- or commitment fee on **Headroom**.

Common variables:
- `Outstanding`
- `Limit`
- `Headroom`
- `Util`
- `CF` or `ComF`
- `PD`, `LGD`, `EAD`

This matters because the economics of a revolving line are not fully captured by the drawn amount alone.

## 7.3 Guarantee or contingent products

For contingent products, income may be mainly fee-based. Exposure and capital treatment may differ from standard lending, but the same high-level logic still applies:

```text
RAROC = (Fees - Cost - EL - Taxes) / Capital Required
```

---

# 8) RAROC variants: ex-ante, ex-post projected, realized

A complete educational understanding of RAROC should include its main variants.

## 8.1 Ex-ante RAROC

**Ex-ante RAROC** is the expected profitability of a new deal at the time of pricing or approval.

It is usually based on:
- expected utilization,
- expected pricing terms,
- expected fees,
- expected exposure,
- expected loss,
- expected operating cost,
- expected capital,
- and current target assumptions.

It answers:

> **What do we expect this deal to earn, relative to its risk and capital, if we book it now?**

## 8.2 Ex-post projected RAROC

**Ex-post projected RAROC** is the updated forward-looking profitability view after a deal has been booked.

It can incorporate newer information such as:
- booked terms,
- latest utilization expectations,
- updated fee patterns,
- changed risk profile,
- updated cost assumptions,
- or refreshed capital/scaling assumptions.

It answers:

> **Given what we know today, what profitability do we currently expect from this deal or portfolio?**

## 8.3 Realized RAROC

**Realized RAROC** is used to compare prior commercial expectations with actual observed behavior.

In many frameworks, it is designed as a **like-for-like comparison tool** rather than as a full accounting profitability measure. That means some components reflect actual realization, while some structural assumptions may remain aligned with the original framework to support fair comparison.

It answers:

> **Did the commercial expectations embedded in pricing materialize?**

---

# 9) Pricing using RAROC

RAROC is often used to support **risk-based pricing**.

The pricing question becomes:

> **What spread, surcharge, or fee is needed so that the expected return reaches the required RAROC target?**

## 9.1 Generic pricing decomposition

A general educational pricing structure can be thought of as having four layers:

1. **Funding component** – covers `FTP` or equivalent funding cost.
2. **Operating component** – covers `OpEx` or cost allocation.
3. **Risk component** – covers `EL`.
4. **Capital component** – provides the required return on `Capital Required`.

## 9.2 Generic tariff or modeled price

A modeled price may be called a **generic tariff**, **economic price**, or **required price**.

Conceptually:

```text
Required Price = Funding Component + Operating Component + Risk Component + Capital Return Component
```

## 9.3 Commercial overlays

In practical pricing, the final price may differ from the modeled economic price because of:
- minimum price floors,
- caps,
- rounding rules,
- strategy overlays,
- market positioning,
- sectoral adjustments,
- or negotiated exceptions.

This distinction between **modeled price** and **final booked price** is important in educational explanations.

---

# 10) Monitoring and back-testing

RAROC is most powerful when used not only at origination, but also in monitoring and validation.

## 10.1 Why monitoring matters

A deal can evolve after booking because:
- utilization changes,
- fee behavior changes,
- risk parameters migrate,
- cost assumptions change,
- or capital views are updated.

That is why ex-post projected RAROC is useful for portfolio steering.

## 10.2 Why back-testing matters

A forward-looking framework can look healthy even when actual realized profitability later disappoints. This can happen when assumptions are too optimistic or no longer aligned with reality.

Back-testing helps evaluate whether assumptions related to variables such as:
- `Util`,
- `PD`, `LGD`, `EAD`,
- `OpEx%`,
- `FTP`,
- `SF`,
- pricing terms,
- or fee realization
remain fit for purpose.

## 10.3 Typical back-testing questions

Examples include:
- Was utilization close to expectation?
- Did fee income materialize as assumed?
- Was expected loss directionally appropriate?
- Did capital translation remain reasonable?
- Did the operating-cost allocation reflect actual servicing burden well enough?

Back-testing is a key part of keeping a RAROC framework credible over time.

---

# 11) Common strengths and limitations

## Strengths

RAROC is helpful because it:
- combines profitability and risk,
- supports pricing decisions,
- creates a more comparable view across products,
- encourages explicit treatment of capital consumption,
- and supports both origination and monitoring.

## Limitations

RAROC also has limitations:
- it depends on assumptions,
- it often relies on cost allocation,
- it can be sensitive to modeling choices,
- it may be hard to compare across institutions,
- and implementation can be complex.

For that reason, RAROC is best seen as a **decision-support framework**, not as a perfect truth.

---

# 12) Glossary of variables

## Income & Pricing

- **IR**: Interest Rate
- **CS**: Client Surcharge / Margin / Spread
- **Fee**: Generic recurring or amortized fee component
- **CF**: Credit Fee
- **ComF**: Commitment Fee
- **BGF**: Bank Guarantee Fee or contingent fee
- **XSell**: Cross-sell income, if included

## Exposure

- **Outstanding**: Drawn amount
- **Limit**: Total committed amount
- **Headroom**: `Limit - Outstanding`
- **Util**: Utilization ratio, often `Outstanding / Limit`
- **Exposure**: Generic exposure base
- **EAD**: Exposure at Default
- **EAD_1Y**: One-year expected EAD

## Risk

- **PD**: Probability of Default
- **LGD**: Loss Given Default
- **EL**: Expected Loss
- **R**: Asset/regulatory correlation parameter in some models
- **M** or **m**: Effective maturity / tenor
- **MAM**: Maturity Adjustment Multiplier

## Cost

- **FTP**: Internal funding transfer rate
- **FC**: Funding Cost
- **OpEx**: Operating Expense / Cost
- **OpEx%**: Allocated operating-cost percentage
- **Tax Rate**: Tax assumption applied in return calculation

## Capital

- **PC**: Pricing Capital / Credit Capital / Risk Capital
- **RC**: Regulatory Capital
- **EC**: Economic Capital
- **TT1**: Target Tier 1 or broader management capital proxy
- **SF1**, **SF2**: Scaling / translation factors
- **SF**: Total scaling factor

## Steering

- **RAROC_Target**: Required risk-adjusted return threshold
- **GT**: Generic Tariff / modeled economic price
- **ATO**: Automated Tariff Override
- **MTO**: Manual Tariff Override

---

# 13) Short FAQ

## Q1. Is there one universal RAROC formula?
No. The broad structure is common, but implementation details differ across institutions.

## Q2. Why include capital in a profitability measure?
Because capital is scarce and business should generate adequate return for the capital it consumes.

## Q3. Why is expected loss used?
Because risk-adjusted pricing should reflect the fact that credit losses are statistically expected, even before they are realized.

## Q4. Why are different product types treated differently?
Because income, exposure behavior, and capital usage are not the same across term loans, revolving lines, and contingent products.

## Q5. Why are there different RAROC variants?
Because institutions need one version for pricing new business, one for updated forward-looking monitoring, and one for expectation-vs-realization comparison.

---

# Final takeaway

RAROC is a practical framework for asking whether expected return is sufficient for the:
- **income earned**,
- **funding cost incurred**,
- **operating cost allocated**,
- **risk taken**, and
- **capital consumed**.

By combining these dimensions into one structured view, RAROC helps support:
- pricing,
- portfolio steering,
- profitability analysis,
- and disciplined risk-adjusted decision-making.

For public educational purposes, the most important message is simple:

> **RAROC is a structured way to evaluate return relative to risk and capital, and to translate that insight into better pricing and better management decisions.**
