import pandas as pd
import plotly.express as px
import streamlit as st

from hotel.analytics import forecast, ratio, summarize
from hotel.data import END, START, build

st.set_page_config(page_title="Hotel Revenue & Operations", page_icon="🏨", layout="wide")

TEAL = "#008475"
ORANGE = "#c56837"


@st.cache_data
def load():
    return build()


def window(frame, start, end):
    return frame.loc[frame.date.between(pd.Timestamp(start), pd.Timestamp(end))].copy()


def chart(frame, x, y, *, color=None, kind="line", percent=False):
    plot = getattr(px, kind)(frame, x=x, y=y, color=color,
                              color_discrete_sequence=[TEAL, ORANGE, "#536eab", "#886194"])
    plot.update_layout(height=330, margin=dict(l=12, r=12, t=20, b=12),
                       legend_title_text="", hovermode="x unified")
    plot.update_xaxes(title=None)
    if percent:
        plot.update_yaxes(tickformat=".0%")
    st.plotly_chart(plot, width="stretch")


def money(value, decimals=0):
    return "—" if pd.isna(value) else f"${value:,.{decimals}f}"


def percent(value):
    return "—" if pd.isna(value) else f"{value:.1%}"


marts, audit = load()
st.title("Hotel Revenue & Operations")
st.caption("120-room hotel · Synthetic portfolio dataset · USD")
with st.sidebar:
    st.header("Report controls")
    selection = st.date_input("Reporting dates", (START.date(), END.date()),
                              min_value=START.date(), max_value=END.date())
    section = st.radio("Dashboard", ["Overview", "Bookings", "Housekeeping", "Forecast", "Data quality"])
if len(selection) != 2:
    st.info("Select both ends of the reporting range.")
    st.stop()
start, end = selection
daily = window(marts["daily"], start, end)

if section == "Overview":
    st.header("Property performance")
    st.caption(f"{start:%b %d, %Y} – {end:%b %d, %Y}")
    metrics = summarize(daily)
    for column, label, value in zip(st.columns(5),
        ["Occupancy", "ADR", "RevPAR", "Operating profit", "Operating margin"],
        [percent(metrics["occupancy"]), money(metrics["adr"], 2), money(metrics["revpar"], 2),
         money(metrics["profit"]), percent(metrics["margin"])]):
        column.metric(label, value)
    monthly = daily.groupby(daily.date.dt.to_period("M")).sum(numeric_only=True)
    monthly["Month"] = monthly.index.astype(str)
    monthly["Occupancy"] = ratio(monthly.sold, monthly.available)
    monthly["ADR"] = ratio(monthly.room_revenue, monthly.sold)
    monthly["RevPAR"] = ratio(monthly.room_revenue, monthly.available)
    left, right = st.columns(2)
    with left:
        st.subheader("Occupancy by month")
        chart(monthly, "Month", "Occupancy", percent=True)
    with right:
        st.subheader("Room rates and yield")
        rate = monthly.melt(id_vars="Month", value_vars=["ADR", "RevPAR"],
                            var_name="Measure", value_name="USD")
        chart(rate, "Month", "USD", color="Measure")
    st.subheader("Revenue and operating profit")
    financials = monthly.rename(columns={"total_revenue": "Total revenue", "profit": "Operating profit"})
    chart(financials.melt(id_vars="Month", value_vars=["Total revenue", "Operating profit"],
                          var_name="Measure", value_name="USD"), "Month", "USD", color="Measure")

elif section == "Bookings":
    st.header("Booking channels and cancellations")
    source = window(marts["channel_daily"], start, end)
    options = sorted(marts["channel_daily"].channel.unique())
    chosen = st.multiselect("Channels", options, default=options)
    result = source.loc[source.channel.isin(chosen)].groupby("channel", as_index=False).sum(numeric_only=True)
    if result.empty:
        st.info("No channel records match these filters.")
    else:
        result["Cancellation rate"] = ratio(result.cancellations, result.bookings)
        result["Net room revenue"] = result.room_revenue - result.commission
        st.caption("Bookings and cancellations use scheduled arrival. Revenue and commissions use stay date.")
        left, right = st.columns(2)
        with left:
            chart(result, "channel", "Cancellation rate", kind="bar", percent=True)
        with right:
            chart(result, "channel", "Net room revenue", kind="bar")
        st.dataframe(result.rename(columns={"channel": "Channel", "bookings": "Bookings",
            "cancellations": "Cancellations", "sold": "Room nights", "room_revenue": "Room revenue",
            "commission": "Commission"}), hide_index=True, width="stretch",
            column_config={"Cancellation rate": st.column_config.NumberColumn(format="percent")})

elif section == "Housekeeping":
    st.header("Housekeeping efficiency")
    source = window(marts["task_daily"], start, end)
    chosen = st.multiselect("Task types", ["Checkout", "Stayover"], default=["Checkout", "Stayover"])
    source = source.loc[source.task.isin(chosen)]
    if source.empty:
        st.info("No housekeeping tasks match these filters.")
    else:
        totals = source.sum(numeric_only=True)
        left, middle, right = st.columns(3)
        left.metric("Tasks", f"{totals.tasks:,.0f}")
        middle.metric("Tasks per cleaning hour", f"{totals.tasks * 60 / totals.minutes:.2f}")
        right.metric("Late task rate", percent(totals.delayed / totals.tasks))
        grouped = source.assign(Month=source.date.dt.strftime("%Y-%m")).groupby(
            ["Month", "task"], as_index=False).sum(numeric_only=True)
        grouped["Minutes per task"] = ratio(grouped.minutes, grouped.tasks)
        chart(grouped, "Month", "Minutes per task", color="task")
        summary = source.groupby("task", as_index=False).sum(numeric_only=True)
        summary["Minutes per task"] = ratio(summary.minutes, summary.tasks)
        summary["Late task rate (%)"] = 100 * ratio(summary.delayed, summary.tasks)
        st.dataframe(summary, hide_index=True, width="stretch")
        st.caption("Productive cleaning time excludes travel, breaks and other paid time.")

elif section == "Forecast":
    st.header("Revenue and occupancy forecast")
    st.caption("Uses the full 2025 history. The reporting date filter applies to descriptive views.")
    horizon = st.slider("Forecast horizon in days", 7, 28, 28)
    future, scores = forecast(marts["daily"], horizon)
    observed = marts["daily"].tail(56).copy()
    observed["occupancy"] = ratio(observed.sold, observed.available)
    combined = pd.concat([observed.assign(Series="Observed"), future.assign(Series="Forecast")])
    left, right = st.columns(2)
    with left:
        st.subheader("Room revenue")
        chart(combined.rename(columns={"room_revenue": "USD"}), "date", "USD", color="Series")
    with right:
        st.subheader("Occupancy")
        chart(combined.rename(columns={"occupancy": "Occupancy"}), "date", "Occupancy",
              color="Series", percent=True)
    st.subheader("Holdout accuracy")
    st.caption("Fixed-origin final 28 days of 2025. MAE is shown in USD or percentage points.")
    scores["Unit"] = ["USD", "Percentage points"]
    scores.loc[scores.Unit.eq("Percentage points"), ["Model MAE", "Weekly baseline MAE"]] *= 100
    st.dataframe(scores, hide_index=True, width="stretch",
                 column_config={name: st.column_config.NumberColumn(format="%.2f")
                                for name in ["Model MAE", "Weekly baseline MAE"]})
    st.download_button("Download forecast CSV", future.to_csv(index=False), "forecast.csv", "text/csv")

else:
    st.header("Data quality")
    st.success(f"{audit.passed.sum()} of {len(audit)} validation rules passed.")
    st.dataframe(audit.rename(columns={"rule": "Rule", "passed": "Passed"}), hide_index=True)
    st.dataframe(pd.DataFrame({"Mart": list(marts), "Rows": [len(frame) for frame in marts.values()]}),
                 hide_index=True)
