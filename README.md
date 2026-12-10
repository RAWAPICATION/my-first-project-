# Hotel Revenue & Operations Analytics

## Executive brief

**Decision.** Where should the general manager of a fictional 120-room hotel focus the next operating review: distribution costs, room readiness, or forecast-driven planning?

**Recommendation.** Start by testing the economics of a targeted direct-booking offer. Use checkout mix to estimate housekeeping workload, and compare demand forecasts with forward bookings before using them to set staffing levels.

| Decision area | Evidence from the 2025 simulation | Management implication |
|---|---|---|
| Distribution | OTA bookings cancelled at 30.45%, compared with 11.99% for direct bookings. OTA room revenue was $1.47M after commissions, compared with $1.92M for direct. | Compare incremental profit after discounts and acquisition costs before shifting channel spend. |
| Housekeeping | A checkout averaged 38.46 productive minutes, compared with 22.63 for a stayover. | Estimate labor from the mix of checkout and stayover tasks. Monitor room readiness and quality alongside speed. |
| Forecasting | In a 28-day holdout, room revenue MAE was $682 versus $1,138 for the weekly baseline. Occupancy MAE was 3.71 versus 5.83 percentage points. | Use the model for short-term planning while gathering evidence across additional forecast periods. |

The analysis uses one year of synthetic bookings, room-nights, inventory, and housekeeping tasks. Channel cancellation and commission assumptions are inputs to the simulation. The comparison demonstrates how to evaluate those differences. [Read the executive decision memo](docs/recommendations.md).

![Streamlit overview with annual KPIs, occupancy and rate charts, and monthly profit](docs/screenshots/overview.png)

## Run locally

Requires Python 3.12. SQLite is included with Python.

```bash
git clone https://github.com/ramprabhasmuppavarapu/my-first-project-.git
cd my-first-project-
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m streamlit run app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Open the local URL printed by Streamlit. The app generates its data on first load. GitHub Actions runs the test suite and export on pushes and pull requests.

Export CSV marts for Power BI or spreadsheet analysis:

```bash
python -m hotel.export --output exports --seed 42
```

## Architecture

```mermaid
flowchart LR
    A["NumPy seeded simulation"] --> B["Pandas booking, stay, inventory and cleaning tables"]
    B --> C{"Eight data quality checks"}
    C -->|Pass| D["SQLite daily, channel and task marts"]
    C -->|Fail| E["Raise validation error"]
    D --> F["Streamlit and Plotly dashboard"]
    D --> G["NumPy holdout evaluation and forecast"]
    G --> F
    C -->|Audit| F
    D --> H["CSV export"]
    H --> I["Power BI Desktop model"]
```

| Path | Purpose |
|---|---|
| `app.py` | Interactive dashboard and forecast download |
| `hotel/data.py` | Seeded simulation, validation, and SQLite loading |
| `sql/model.sql` | Grain-safe daily, channel, and task marts |
| `hotel/analytics.py` | KPI formulas, regression, and holdout evaluation |
| `hotel/export.py` | CSV export command |
| `tests/` | Unit, reconciliation, and Streamlit interaction tests |
| `.github/workflows/ci.yml` | Automated tests and export |
| `docs/` | Requirements, UAT, Power BI, interview prep, and screenshots |

## Property performance and forecast validation

| Metric | Synthetic 2025 result |
|---|---:|
| Occupancy | 69.57% |
| ADR | $175.30 |
| RevPAR | $121.96 |
| Room revenue | $5,206,792.02 |
| Total modeled revenue | $5,891,388.02 |
| Modeled operating profit | $2,213,432.89 |
| Modeled operating margin | 37.57% |
| Forecast room revenue MAE | $682.44 vs. $1,138.19 weekly baseline |
| Forecast occupancy MAE | 3.71 vs. 5.83 percentage points weekly baseline |

The model was trained on January 1–December 3 and evaluated on December 4–31, 2025. The benchmark repeats the final seven training days. Both methods were scored on the same 28 dates, then the model was refitted on all 365 days for January 2026. One synthetic holdout cannot establish performance across seasons. [Forecast screenshot](docs/screenshots/forecast.png)

## Metric definitions

| Measure | Calculation and reporting date |
|---|---|
| Occupancy | Sold room-nights ÷ sellable room-nights by stay date |
| ADR | Room revenue ÷ sold room-nights by stay date |
| RevPAR | Room revenue ÷ sellable room-nights by stay date |
| Operating profit | Room and ancillary revenue less commissions, variable stay costs, cleaning labor, and fixed operating costs |
| Operating margin | Operating profit ÷ total modeled revenue |
| Cancellation rate | Cancelled bookings ÷ recorded bookings by scheduled arrival |
| Net room revenue by channel | Room revenue less commission by stay date |
| Minutes per task | Total productive minutes ÷ tasks by service date |
| Tasks per cleaning hour | Tasks × 60 ÷ productive cleaning minutes |
| Late task rate | Late tasks ÷ tasks by service date |

All period ratios use summed numerators and denominators. Zero denominators are displayed as undefined. In a partial month, charts use only the selected dates.

## Business analysis

- [Visual index and project covers](docs/visual/README.md)
- [Business requirements and stakeholder matrix](docs/brd.md)
- [Functional requirements and data contracts](docs/frd.md)
- [AS-IS and TO-BE processes](docs/processes.md)
- [User stories, acceptance criteria, and UAT](docs/uat.md)
- [Power BI implementation guide](docs/power-bi.md)
- [Executive recommendations](docs/recommendations.md)
- [30 project interview questions and answers](docs/interview.md)

## Limitations

The simulation covers one property and one calendar year. Stays are capped at the reporting boundary, and the cleaning work arising on January 1, 2026 is outside the dataset. Demand is occupancy-driven and includes cancellations but does not represent denied demand, no-shows, overbooking, group blocks, or rebooking behavior. Cleaning delays are simulated flags and productive minutes omit non-cleaning paid time. Costs are illustrative and exclude taxes, financing, depreciation, and unmodeled departments. Values are rounded at transaction level and aggregated as floats. The forecast uses a single synthetic annual cycle and no events, pace, budget, or inventory covariates. It supplies point estimates with one temporal holdout. The Power BI guide includes a portable CSV and DAX implementation for Power BI Desktop.


## Project governance and documentation

- [Business and functional requirements, technical design, SOP and UAT](docs/portfolio-standard.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Change history](CHANGELOG.md)

Documentation is maintained alongside the implementation. Unverified execution and acceptance checks are explicitly marked in the project documentation.
