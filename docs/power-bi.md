# Power BI Desktop implementation guide

1. Run `python -m hotel.export --output exports` from the project root.
2. In Power BI Desktop, import `daily.csv`, `channel_daily.csv`, `task_daily.csv`, and `quality.csv` with Get Data → Text/CSV. Name the queries `Daily`, `ChannelDaily`, `TaskDaily`, and `Quality`.
3. In Power Query, set each `date` column to Date, quantities to whole numbers, financial columns to fixed decimal, and `passed` to True/False. If changing machines, update the CSV folder paths in Data Source Settings and refresh.
4. Create the following date table in Modeling → New table. Mark it as the date table using Date. Create active one-to-many relationships from Calendar[Date] to each fact table's date, with single-direction filtering. Keep Quality disconnected and avoid fact-to-fact relationships.

```dax
Calendar = ADDCOLUMNS(
    CALENDAR(DATE(2025, 1, 1), DATE(2025, 12, 31)),
    "Month", FORMAT([Date], "yyyy-MM")
)
```

Create each line below as a separate measure. Set rates and margin to percentage, and room rate and revenue measures to USD.

```dax
Sold Nights = SUM(Daily[sold])
Sellable Nights = SUM(Daily[available])
Room Revenue = SUM(Daily[room_revenue])
Total Revenue = SUM(Daily[total_revenue])
Operating Profit = SUM(Daily[profit])
Occupancy = DIVIDE([Sold Nights], [Sellable Nights])
ADR = DIVIDE([Room Revenue], [Sold Nights])
RevPAR = DIVIDE([Room Revenue], [Sellable Nights])
Operating Margin = DIVIDE([Operating Profit], [Total Revenue])
Bookings = SUM(ChannelDaily[bookings])
Cancellations = SUM(ChannelDaily[cancellations])
Cancellation Rate = DIVIDE([Cancellations], [Bookings])
Net Room Revenue = SUM(ChannelDaily[room_revenue]) - SUM(ChannelDaily[commission])
Tasks = SUM(TaskDaily[tasks])
Cleaning Minutes = SUM(TaskDaily[minutes])
Minutes per Task = DIVIDE([Cleaning Minutes], [Tasks])
Tasks per Cleaning Hour = DIVIDE(60 * [Tasks], [Cleaning Minutes])
Late Task Rate = DIVIDE(SUM(TaskDaily[delayed]), [Tasks])
```

| Report page | Visuals |
|---|---|
| Property | Calendar date slicer, KPI cards, monthly occupancy and rate lines, revenue/profit chart |
| Distribution | Channel slicer, cancellation-rate and net-room-revenue bars, booking and commission matrix |
| Housekeeping | Task type slicer, volume and throughput cards, monthly minutes by task, late-rate table |
| Data quality | Audit table and page showing failed rules if present |

For a forecast page, download the CSV from Streamlit and import as Forecast. Type date as Date and occupancy as Decimal Number, format occupancy as a percentage, and plot dates directly from that table on a separate page. Keep the forecast independent of the 2025 date slicer. Add the fixed-origin holdout context from the Streamlit forecast page.

With all date filters cleared, verify the annual KPIs against [UAT-01](uat.md). Scope the channel slicer to distribution and the task slicer to housekeeping. Validate again with a partial-month selection. This guide provides a reproducible Desktop build. Power BI Desktop execution was outside the Linux verification environment.
