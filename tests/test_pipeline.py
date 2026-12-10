import numpy as np
import pandas as pd
import pytest

from hotel.analytics import forecast, ratio, summarize
from hotel.data import END, START, build, generate, validate


@pytest.fixture(scope="module")
def source():
    return generate()


@pytest.fixture(scope="module")
def pipeline():
    return build()


def test_seed_is_reproducible(source):
    for name, frame in generate().items():
        pd.testing.assert_frame_equal(source[name], frame)


def test_full_calendar_and_audit(pipeline):
    marts, audit = pipeline
    assert list(marts["daily"].date) == list(pd.date_range(START, END))
    assert len(audit) == 8 and audit.passed.all()


@pytest.mark.parametrize(("table", "rule"), [
    ("room_nights", "Room-night grain and stay coverage"),
    ("housekeeping", "Task grain, timing and metrics"),
])
def test_duplicate_facts_fail_validation(source, table, rule):
    broken = {**source, table: pd.concat([source[table], source[table].iloc[:1]])}
    assert not validate(broken).set_index("rule").at[rule, "passed"]


def test_cancelled_booking_cannot_become_stay(source):
    bookings = source["bookings"].copy()
    bookings.loc[bookings.status.eq("Cancelled").idxmax(), "status"] = "Stayed"
    audit = validate({**source, "bookings": bookings}).set_index("rule")
    assert not audit.at["Booking chronology and status", "passed"]
    assert not audit.at["Room-night grain and stay coverage", "passed"]


def test_invalid_inventory_fails_validation(source):
    inventory = source["inventory"].copy()
    inventory.loc[0, "available"] = 1
    audit = validate({**source, "inventory": inventory}).set_index("rule")
    assert not audit.at["Occupancy within sellable supply", "passed"]


def test_publication_stops_on_failed_audit(source, monkeypatch):
    import hotel.data
    broken = {**source, "room_nights": source["room_nights"].iloc[1:]}
    monkeypatch.setattr(hotel.data, "generate", lambda seed: broken)
    with pytest.raises(ValueError, match="Room-night grain"):
        hotel.data.build()


def test_marts_reconcile_to_source(source, pipeline):
    marts, _ = pipeline
    daily, channel, tasks = (marts[name] for name in ["daily", "channel_daily", "task_daily"])
    assert daily.sold.sum() == channel.sold.sum() == len(source["room_nights"])
    assert channel.bookings.sum() == len(source["bookings"])
    assert channel.cancellations.sum() == source["bookings"].status.eq("Cancelled").sum()
    assert tasks.tasks.sum() == len(source["housekeeping"])
    for col in ["room_revenue", "commission"]:
        assert daily[col].sum() == pytest.approx(channel[col].sum())
        assert daily[col].sum() == pytest.approx(source["room_nights"][col].sum())
    assert daily.labor_cost.sum() == pytest.approx(tasks.labor_cost.sum())
    assert daily.profit.sum() == pytest.approx(
        daily.total_revenue.sum() - daily[["fixed_cost", "commission", "variable_cost",
                                           "labor_cost"]].to_numpy().sum())


def test_weighted_metrics_and_zero_denominators():
    daily = pd.DataFrame({"sold": [1, 9], "available": [2, 18], "room_revenue": [150, 900],
                          "profit": [-20, 400], "total_revenue": [200, 1000]})
    result = summarize(daily)
    assert result == pytest.approx({"occupancy": 0.5, "adr": 105, "revpar": 52.5,
                                    "profit": 380, "margin": 380 / 1200})
    assert np.isnan(ratio(0, 0))


def test_forecast_dates_bounds_and_scores(pipeline):
    future, evaluation = forecast(pipeline[0]["daily"], 14)
    assert list(future.date) == list(pd.date_range(END + pd.Timedelta(days=1), periods=14))
    assert future.occupancy.between(0, 1).all()
    assert future.room_revenue.ge(0).all()
    assert np.isfinite(evaluation.select_dtypes("number")).all().all()


def test_forecast_holdout_baseline_uses_last_training_week(pipeline):
    daily = pipeline[0]["daily"]
    _, scores = forecast(daily)
    expected = np.abs(daily.room_revenue.iloc[-28:].to_numpy() -
                      np.tile(daily.room_revenue.iloc[-35:-28], 4)).mean()
    assert scores.loc[0, "Weekly baseline MAE"] == pytest.approx(expected)


def test_forecast_rejects_invalid_horizon_and_history(pipeline):
    daily = pipeline[0]["daily"]
    with pytest.raises(ValueError, match="horizon"):
        forecast(daily, 29)
    with pytest.raises(ValueError, match="consecutive"):
        forecast(daily.drop(index=100))
