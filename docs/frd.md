# Functional Requirements Document

| ID | Parent | Functional behavior | Failure or boundary behavior |
|---|---|---|---|
| FR1 | BR1 | Show five KPIs and monthly occupancy, rate, and finance charts for an inclusive date range | Partial month includes selected dates. Zero denominators are undefined. |
| FR2 | BR2 | Filter channels and show booking counts, cancellations, net room revenue, room-nights, and commissions | Empty channel selection shows an informational state. |
| FR3 | BR3 | Filter checkout and stayover tasks and show volume, efficiency, lateness, and monthly minutes | Empty task selection shows an informational state. |
| FR4 | BR4 | Offer a 7–28 day forecast, holdout MAE and baseline, and CSV download | Uses complete available history. Invalid horizons and discontinuous history are rejected by the forecast function. |
| FR5 | BR5 | Validate source tables and display audit results plus mart row counts | Any failed rule raises an error before creating the SQL marts. |
| FR6 | BR6 | Export ISO-date CSV marts and audit, and run CI tests and export | CLI returns an error on failure. Output directory is created on success. |

## Data contract

| Table | Grain | Important fields |
|---|---|---|
| inventory | Calendar date | Sellable rooms, fixed daily cost |
| bookings | Booking ID | Channel, booked date, scheduled arrival and departure, status, optional cancellation date |
| room_nights | Booking ID and stay date | Room revenue, ancillary revenue, commission, variable cost |
| housekeeping | Booking ID and service date | Checkout or stayover, productive minutes, late indicator, cleaning labor cost |
| daily | Calendar date | Additive capacity, room-nights, revenue, costs and profit |
| channel_daily | Date and channel | Scheduled-arrival counts and stay-date room-night financials in separately aggregated columns |
| task_daily | Date and task type | Additive task count, minutes, late tasks and labor cost |

Departure is exclusive for stays. A cleaning task arises the next day after each occupied night, classified as checkout on departure. Date filters act on each mart's reporting date. Null cancellation date is valid for a stayed booking. Audit rules cover required values, calendar and capacity, booking keys, booking chronology, stay coverage, overselling, financial fields, and task integrity.

## Forecast method

Fit ordinary least squares with an intercept, annual sine and cosine, and six weekday indicators. Fit revenue and occupancy independently and bound predictions to their valid ranges. Hold back the final 28 days, compare with the last training week repeated four times, and evaluate MAE on the same dates. Then refit over all observations for the download. CSV occupancy uses a fraction, while the dashboard renders percentages.

## Nonfunctional requirements

Python 3.12, no operational credentials or external data services, reproducible seed, and CI on pushes and pull requests. Streamlit serves a single dashboard with descriptive controls and chart hover details. Runtime data remain local to the app process. The export creates CSVs suitable for a Power BI import model.
