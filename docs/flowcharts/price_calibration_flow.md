# Portfolio analysis workflow

```mermaid
flowchart TD
    P["Filtered synthetic portfolio"] --> A["Product economics, RAROC and pricing decomposition"]
    P --> D["Advisory data quality checks"]
    P --> S["Scenario simulation and before/after comparison"]
    A --> O["Tables and charts"]
    D --> O
    S --> O
    D --> M["Stakeholder memo"]
    S --> M
```

The [Streamlit app](../../app/streamlit_app.py) filters the generated portfolio by sector and product. Financial calculations and scenario comparison run independently of [data-quality checks](../../riva/dq_checks.py). The checks flag input caveats rather than act as a blocking validation gate. The [memo generator](../../riva/memo_generator.py) consumes the scenario comparison and quality summary.

See the [technical case study](../technical_case_study.md) for the numerical example and [methodology](../raroc_methodology_public.md) for the assumptions.
