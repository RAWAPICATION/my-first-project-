"""Weighted metrics and a transparent daily forecast with a seasonal-naive benchmark."""
import numpy as np
import pandas as pd

TARGETS = {"room_revenue": "Room revenue", "occupancy": "Occupancy"}


def ratio(numerator, denominator):
    denominator = np.asarray(denominator, dtype=float)
    return np.divide(numerator, denominator, out=np.full(denominator.shape, np.nan),
                     where=denominator != 0)


def summarize(daily):
    totals = daily.select_dtypes("number").sum()
    return {
        "occupancy": ratio(totals.sold, totals.available).item(),
        "adr": ratio(totals.room_revenue, totals.sold).item(),
        "revpar": ratio(totals.room_revenue, totals.available).item(),
        "profit": totals.profit,
        "margin": ratio(totals.profit, totals.total_revenue).item(),
    }


def features(dates):
    day = dates.dayofyear.to_numpy()
    angle = 2 * np.pi * day / 365.25
    return np.column_stack([np.ones(len(dates)), np.sin(angle), np.cos(angle),
                            *[(dates.dayofweek == i).astype(float) for i in range(1, 7)]])


def predict(train, dates, target):
    weights = np.linalg.lstsq(features(pd.DatetimeIndex(train.date)), train[target], rcond=None)[0]
    upper = 1 if target == "occupancy" else np.inf
    return np.clip(features(pd.DatetimeIndex(dates)) @ weights, 0, upper)


def forecast(daily, horizon=28):
    """Evaluate a fixed-origin 28-day holdout, then refit on all history."""
    if not 1 <= horizon <= 28:
        raise ValueError("Forecast horizon must be between 1 and 28 days.")
    history = daily.sort_values("date").copy()
    if len(history) < 90 or not history.date.diff().iloc[1:].eq(pd.Timedelta(days=1)).all():
        raise ValueError("Forecast requires at least 90 consecutive daily observations.")
    history["occupancy"] = ratio(history.sold, history.available)
    train, test = history.iloc[:-28], history.iloc[-28:]
    future = pd.DataFrame({"date": pd.date_range(history.date.iloc[-1] + pd.Timedelta(days=1),
                                                periods=horizon)})
    scores = []
    for key, label in TARGETS.items():
        held_out = predict(train, test.date, key)
        naive = np.tile(train[key].iloc[-7:].to_numpy(), 4)
        actual = test[key].to_numpy()
        scores.append({"Metric": label, "Model MAE": np.abs(actual - held_out).mean(),
                       "Weekly baseline MAE": np.abs(actual - naive).mean()})
        future[key] = predict(history, future.date, key)
    return future, pd.DataFrame(scores)
