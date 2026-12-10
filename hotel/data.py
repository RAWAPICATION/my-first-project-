"""Generate a reproducible, single-property hotel dataset."""
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

START = pd.Timestamp("2025-01-01")
END = pd.Timestamp("2025-12-31")
ROOMS = 120
CHANNELS = {"Direct": (0.04, 0.12), "OTA": (0.19, 0.29),
            "Corporate": (0.07, 0.08), "Travel agency": (0.14, 0.18)}
SQL = Path(__file__).resolve().parents[1] / "sql" / "model.sql"


def generate(seed=42):
    rng = np.random.default_rng(seed)
    dates = pd.date_range(START, END)
    seasonal = np.cos(2 * np.pi * (dates.dayofyear.to_numpy() - 210) / 365)
    weekend = dates.dayofweek.to_numpy() >= 4
    available = ROOMS - rng.poisson(3, len(dates)).clip(0, 10)
    inventory = pd.DataFrame({"date": dates, "available": available,
                              "fixed_cost": np.where(dates.month >= 7, 5850, 5600)})
    occupied = np.zeros(len(dates), dtype=int)
    reservations, nights, cleaning = [], [], []
    booking_id = 0
    for i, date in enumerate(dates):
        target = np.clip(0.70 + 0.15 * seasonal[i] + 0.08 * weekend[i]
                         + rng.normal(0, 0.055), 0.35, 0.96)
        arrivals = max(0, round(available[i] * target) - occupied[i])
        for _ in range(arrivals + rng.poisson(4)):
            channel = rng.choice(list(CHANNELS), p=[0.34, 0.40, 0.18, 0.08])
            fee, cancel_rate = CHANNELS[channel]
            length = int(rng.choice([1, 2, 3, 4, 5], p=[0.34, 0.31, 0.19, 0.11, 0.05]))
            length = min(length, len(dates) - i)
            lead = max(1, int(rng.gamma(2.2, 7 if channel == "Corporate" else 12)))
            end = i + length
            cancelled = rng.random() < cancel_rate
            if not cancelled and (occupied[i] >= round(available[i] * target)
                                  or np.any(occupied[i:end] >= available[i:end])):
                continue
            booking_id += 1
            departure = date + pd.Timedelta(days=length)
            cancellation = date - pd.Timedelta(days=int(rng.integers(0, lead))) if cancelled else pd.NaT
            reservations.append((booking_id, channel, date - pd.Timedelta(days=lead),
                                 date, departure, "Cancelled" if cancelled else "Stayed", cancellation))
            if cancelled:
                continue
            occupied[i:end] += 1
            premium = rng.choice([0, 35, 85], p=[0.72, 0.22, 0.06])
            for j in range(i, end):
                rate = round(max(85, 154 + 32 * seasonal[j] + 19 * weekend[j]
                                 + premium - (17 if channel == "Corporate" else 0)
                                 + rng.normal(0, 12)), 2)
                nights.append((booking_id, dates[j], rate, round(rate * fee, 2),
                               round(max(0, rng.normal(23, 10)), 2), 23.0))
                task_date = dates[j] + pd.Timedelta(days=1)
                if task_date > END:
                    continue
                task = "Checkout" if j == end - 1 else "Stayover"
                minutes = int(max(10, rng.normal(39 if task == "Checkout" else 23, 7)))
                delayed = int(rng.random() < (0.13 if occupied[j] > 95 else 0.055))
                cleaning.append((booking_id, task_date, task, minutes, delayed,
                                 round(minutes * 24 / 60, 2)))
    return {
        "inventory": inventory,
        "bookings": pd.DataFrame(reservations, columns=[
            "booking_id", "channel", "booked", "arrival", "departure", "status", "cancelled"]),
        "room_nights": pd.DataFrame(nights, columns=[
            "booking_id", "date", "room_revenue", "commission", "ancillary", "variable_cost"]),
        "housekeeping": pd.DataFrame(cleaning, columns=[
            "booking_id", "date", "task", "minutes", "delayed", "labor_cost"]),
    }


def validate(tables):
    """Return an audit table and block publication if any rule fails."""
    inv, bookings, nights, tasks = (tables[k] for k in (
        "inventory", "bookings", "room_nights", "housekeeping"))
    dates = pd.date_range(START, END)
    stayed = bookings.loc[bookings.status.eq("Stayed")]
    cancelled = bookings.status.eq("Cancelled")
    linked = nights.merge(stayed[["booking_id", "arrival", "departure"]], on="booking_id")
    task_links = tasks.assign(stay_date=tasks.date - pd.Timedelta(days=1)).merge(
        linked[["booking_id", "date", "departure"]], left_on=["booking_id", "stay_date"],
        right_on=["booking_id", "date"], suffixes=("", "_night"))
    required = {"inventory": list(inv.columns), "bookings": [c for c in bookings if c != "cancelled"],
                "room_nights": list(nights.columns), "housekeeping": list(tasks.columns)}
    checks = {
        "Required values": all(tables[name][cols].notna().all().all()
                               for name, cols in required.items()),
        "Calendar and capacity": inv.date.is_unique and set(inv.date) == set(dates)
        and inv.available.between(1, ROOMS).all(),
        "Booking identifiers and channels": bookings.booking_id.is_unique
        and bookings.channel.isin(CHANNELS).all(),
        "Booking chronology and status": (bookings.booked < bookings.arrival).all()
        and (bookings.arrival < bookings.departure).all()
        and bookings.arrival.between(START, END).all()
        and bookings.departure.le(END + pd.Timedelta(days=1)).all()
        and bookings.status.isin(["Stayed", "Cancelled"]).all()
        and bookings.cancelled.notna().eq(cancelled).all()
        and bookings.loc[cancelled, "cancelled"].between(
            bookings.loc[cancelled, "booked"], bookings.loc[cancelled, "arrival"]).all(),
        "Room-night grain and stay coverage": not nights.duplicated(["booking_id", "date"]).any()
        and len(linked) == len(nights)
        and linked.date.ge(linked.arrival).all() and linked.date.lt(linked.departure).all()
        and len(nights) == (stayed.departure - stayed.arrival).dt.days.sum(),
        "Occupancy within sellable supply": nights.groupby("date").size().reindex(
            inv.date, fill_value=0).le(inv.set_index("date").available).all(),
        "Nonnegative financial values": all((frame[columns] >= 0).all().all()
            for frame, columns in [(inv, ["fixed_cost"]), (nights, ["room_revenue", "commission",
            "ancillary", "variable_cost"]), (tasks, ["labor_cost"])])
        and nights.commission.le(nights.room_revenue).all(),
        "Task grain, timing and metrics": not tasks.duplicated(["booking_id", "date"]).any()
        and tasks.date.between(START, END).all()
        and len(task_links) == len(tasks) == nights.date.lt(END).sum()
        and tasks.minutes.gt(0).all() and tasks.delayed.isin([0, 1]).all()
        and task_links.task.eq(np.where(task_links.date.eq(task_links.departure),
                                        "Checkout", "Stayover")).all(),
    }
    return pd.DataFrame({"rule": list(checks), "passed": list(checks.values())})


def build(seed=42):
    tables = generate(seed)
    audit = validate(tables)
    if not audit.passed.all():
        raise ValueError("Data quality failed: " + ", ".join(audit.loc[~audit.passed, "rule"]))
    with sqlite3.connect(":memory:") as db:
        for name, frame in tables.items():
            export = frame.copy()
            for col in export.select_dtypes(include=["datetime"]):
                export[col] = export[col].dt.strftime("%Y-%m-%d")
            export.to_sql(name, db, index=False, if_exists="fail")
        db.executescript(SQL.read_text())
        marts = {name: pd.read_sql_query(f"SELECT * FROM {name} ORDER BY date", db,
                                       parse_dates=["date"])
                 for name in ["daily", "channel_daily", "task_daily"]}
    return marts, audit
