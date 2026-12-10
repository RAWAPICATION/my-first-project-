# AS-IS and TO-BE reporting processes

## AS-IS scenario

This is a hypothetical manual workflow for the portfolio case.

```mermaid
flowchart TD
    A["Reservations exports booking records"] --> D["Analyst assembles spreadsheets"]
    B["Finance exports revenue and cost totals"] --> D
    C["Housekeeping reports workload separately"] --> D
    D --> E["Reconcile booking, stay and service dates"]
    E --> F{"Totals agree?"}
    F -->|No| G["Ask source owner and revise spreadsheet"]
    G --> D
    F -->|Yes| H["Send static management report"]
```

## TO-BE scenario

```mermaid
flowchart TD
    A["Run seeded data generation"] --> B["Validate keys, dates, capacity and costs"]
    B --> C{"Rules pass?"}
    C -->|No| D["Stop refresh and identify failed rule"]
    D --> E["Data owner corrects generator or source logic"]
    E --> A
    C -->|Yes| F["Build SQL reporting marts"]
    F --> G["Review filtered KPIs in Streamlit"]
    F --> H["Evaluate forecast versus weekly baseline"]
    F --> I["Export marts for Power BI"]
    H --> J["Revenue and housekeeping review planning assumptions"]
    G --> J
    I --> J
```
