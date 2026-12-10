# Business Requirements Document

## Business context and objective

A fictional hotel leadership team needs a consistent view of sellable inventory, yield, distribution costs, and cleaning workload. The project demonstrates how to build a shared reporting dataset and evaluate a short-term demand forecast.

## Stakeholder matrix

| Role | Interest | Project responsibility | Review |
|---|---|---|---|
| General manager | Property profit and resource decisions | Sponsor and prioritization | Monthly performance and release |
| Revenue manager | Occupancy, pricing, channel tradeoffs | Own inventory and yield definitions | Daily dashboard and forecast |
| Reservations lead | Booking mix and cancellations | Confirm status and cohort definitions | Weekly distribution review |
| Executive housekeeper | Workload, speed, room readiness | Define task types and late flags | Daily workload review |
| Finance lead | Reconciled revenue and costs | Approve profit scope and balances | Month-end reconciliation |
| BI/data owner | Refresh reliability and consistent metrics | Maintain pipeline, documentation, and CI | Every change and validation failure |

Roles are proposed for the scenario and are not attributed to real stakeholders.

## Requirements and success criteria

| ID | Business requirement | Success criterion | Priority |
|---|---|---|---|
| BR1 | Review performance and operating profit across dates | Occupancy, ADR, RevPAR, profit, and margin reconcile to approved definitions | Must |
| BR2 | Compare distribution cost and cancellations by channel | Users can compare arrival cohorts and stay-date revenue with clear date labels | Must |
| BR3 | Understand housekeeping workload and timeliness | Users can compare time and lateness by task type and service date | Must |
| BR4 | Support short-term planning with a forecast | Users can inspect a dated forecast, see holdout error and a baseline, and download results | Must |
| BR5 | Publish only data that pass operational checks | Invalid keys, stay facts, financial values, or inventory block publication | Must |
| BR6 | Reuse the data in Power BI and reproduce the demo | A fresh install runs tests, regenerates marts and provides instructions for semantic parity | Must |

Scope covers one property, USD, January through December 2025, and simulated rooms and housekeeping operations. The release criterion is documented UAT and reproducible analytics. Pricing decisions, integrations, workforce scheduling, and accounting close are outside project scope.
