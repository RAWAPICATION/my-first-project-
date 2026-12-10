# User stories, acceptance criteria, and UAT

Expected results use seed 42. The tests are a repeatable acceptance script for the fictional stakeholders. Automated suite coverage is identified where applicable.

| Story | Acceptance criteria | Reqs |
|---|---|---|
| As a GM, I want period KPIs so I can compare revenue and profitability | Inclusive dates update all descriptive property KPIs. Rates are weighted from period totals. | FR1 |
| As a reservations lead, I want to compare channels so I can review cancellation exposure | Channel selection updates results. The difference between cohort and revenue dates is visible. | FR2 |
| As an executive housekeeper, I want to examine work mix so I can review cleaning capacity | Task filter updates volume, productive-hour throughput, and lateness. | FR3 |
| As a revenue manager, I want an evaluated demand forecast so I can judge its planning value | Valid horizons produce future daily rows and holdout errors in the appropriate units. | FR4 |
| As a data owner, I want a quality gate and documented exports so I can reproduce the analyses | A passing refresh shows the audit. A failed refresh blocks publication. CSVs reconcile against the dashboard. | FR5, FR6 |

| Case | Steps | Expected result | Verification route |
|---|---|---|---|
| UAT-01 Annual overview | Open Overview with Jan 1–Dec 31 | 69.6% occupancy, $175.30 ADR, $121.96 RevPAR, $2,213,433 operating profit, 37.6% margin | Automated KPI and app tests, browser screenshot |
| UAT-02 Partial month | Select Jan 1–7 | One plotted period. KPI totals use seven daily rows. | Manual dashboard |
| UAT-03 OTA cohort | Select Bookings and only OTA at full year | 6,633 bookings, 2,020 cancellations, approximately 30.45% cancellation rate | Manual dashboard and reconciliation tests |
| UAT-04 Empty filter | Clear all channels or task types | Informational state and no exception | Automated app test |
| UAT-05 Housekeeping | Filter to Checkout at full year | 13,393 tasks and about 38.46 productive minutes per task | Manual dashboard and reconciliation tests |
| UAT-06 Forecast horizon | Set 7 days and download CSV | Jan 1–7, 2026. Seven rows, bounded occupancy, nonnegative revenue. | Automated forecast and app tests, manual download |
| UAT-07 Holdout | Open Forecast | MAE pairs of 682.44 and 1,138.19 USD, and 3.71 and 5.83 percentage points | Browser screenshot and baseline test |
| UAT-08 Invalid data | Duplicate a room night or drop a booked room-night fact | Validation fails and marts are withheld | Automated tests |
| UAT-09 Export parity | Run export and load the CSVs into Power BI, then clear filters | 365 daily rows and the same annual KPIs as UAT-01 | CLI execution, Power BI Desktop acceptance |
