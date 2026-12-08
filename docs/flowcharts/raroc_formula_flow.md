# Return and pricing calculations

```mermaid
flowchart TD
    I["Total income"] --> R["Pre-tax return less tax"]
    C["Funding, operating costs and expected loss"] --> R
    R --> E["RAROC = return / capital"]
    K["Capital required"] --> E
    C --> P["Simplified required price"]
    K --> P
    T["Target return rate"] --> P
    X["Pricing exposure base"] --> P
    X --> B["Booked margin plus fee equivalent"]
    B --> G["Pricing gap = booked - required"]
    P --> G
```

RAROC divides the after-tax risk-adjusted return by required capital. Required price is a separate cost, risk and target-return decomposition using the pricing exposure base. It is not calculated by inverting the achieved RAROC. The price gap compares booked and simplified required prices.

See [RAROC](../../riva/raroc.py), [pricing decomposition](../../riva/pricing_decomposition.py) and the [methodology notes](../raroc_methodology_public.md) for the exact formulas.
