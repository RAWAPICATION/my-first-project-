# 30 project interview questions and answers

1. **What problem does this project address?** It combines revenue, distribution, housekeeping, and forecasting into one reporting workflow for a fictional hotel.
2. **Who owns the metric definitions?** The revenue manager owns yield definitions, finance reviews costs and profit, and housekeeping defines work types and timeliness.
3. **Why use synthetic data?** The project can demonstrate repeatable analytics without guest identifiers, permission dependencies, or claims about real hotel results.
4. **How is the data reproducible?** NumPy's generator uses seed 42 by default. Python and primary dependency versions are documented.
5. **What produces plausible variation?** Annual seasonality, weekday effects, channel-specific policies, stay lengths, maintenance capacity, and random variation.
6. **What is the booking grain?** One row per booking ID, including cancelled and stayed reservations.
7. **What is the room-night grain?** One exercised booking and stay date. A three-night stay contributes three facts.
8. **What is the housekeeping grain?** One booking and service date. Each task follows an occupied night, with checkout determined by departure date.
9. **How do you prevent overselling?** Every prospective stay checks capacity across all its nights, and validation independently checks sold nights against sellable inventory.
10. **How do you calculate occupancy?** Divide summed sold room-nights by summed sellable room-nights for the stay dates.
11. **How do ADR and RevPAR differ?** ADR uses sold nights as the denominator. RevPAR uses sellable nights and therefore reflects utilization as well as rate.
12. **Why recompute ratios for each period?** Summing inputs weights days by relevant volume. An average of daily ratios gives equal weight to each date.
13. **How is operating profit modeled?** Room and ancillary revenue less commissions, variable stay costs, housekeeping labor, and fixed operating costs.
14. **What is excluded from profit?** Taxes, financing, depreciation, and other departmental activity are outside the modeled scope.
15. **What does the cancellation rate measure?** The fraction of recorded bookings cancelled, grouped by scheduled arrival date and channel.
16. **Why use arrival date for cancellations?** It associates cancellation exposure with the intended arrival cohort. A cancellation-event view would answer a different workload question.
17. **How do you avoid join fan-out?** SQL aggregates sales, labor, and arrival cohorts to the target grain before joining the results.
18. **How are channel economics compared?** Show net room revenue after commission alongside booking volume and cancellation rate. A full acquisition-cost model would also include marketing and service costs.
19. **What can housekeeping throughput tell you?** It compares tasks completed per productive cleaning hour. It excludes travel, breaks, and other paid time.
20. **How would you compare teams fairly?** Control for checkout mix, time requirements, and quality inspections before interpreting speed as efficiency.
21. **What makes the quality gate a gate?** Publication raises an error before SQL marts are built whenever a validation rule fails.
22. **How do you check stay completeness?** Every room-night must link to a stayed reservation, fall within the stay, have a unique key, and reconcile to expected nights.
23. **Why use SQLite?** The embedded database supports explicit SQL transformations with no server provisioning and lets Python verify reconciliation in tests.
24. **How does the forecast work?** Separate least-squares models use weekday indicators and annual sine/cosine predictors. Predictions are bounded for occupancy and revenue.
25. **How do you avoid forecast leakage?** The holdout is chronological and model weights are fitted on observations before it. The benchmark repeats the final training week.
26. **How do you interpret holdout MAE?** It measures average absolute error in dollars for room revenue and percentage points for occupancy. It summarizes one fixed-origin December test.
27. **What would you improve in forecasting?** Add multiple years, evaluate rolling origins, incorporate events and forward bookings when available, and estimate forecast intervals.
28. **How do you reproduce Power BI metrics?** Import exported marts, attach each to a shared date dimension, and write DAX measures using sums and DIVIDE.
29. **What does CI cover?** It installs project dependencies, runs unit, reconciliation, and dashboard interaction tests, then executes the export command.
30. **What outcome can you claim in an interview?** A working synthetic portfolio project with reproducible KPIs and a measured holdout comparison. Business impact and employment experience are outside the project's claims.
