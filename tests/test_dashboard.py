from streamlit.testing.v1 import AppTest


def test_dashboard_navigation_and_empty_selections():
    app = AppTest.from_file("app.py", default_timeout=25).run()
    assert not app.exception
    assert len(app.metric) == 5

    for page, heading in [
        ("Bookings", "Booking channels and cancellations"),
        ("Housekeeping", "Housekeeping efficiency"),
        ("Forecast", "Revenue and occupancy forecast"),
        ("Data quality", "Data quality"),
    ]:
        app.radio[0].set_value(page).run()
        assert not app.exception
        assert app.header[0].value == heading
        if page in {"Bookings", "Housekeeping"}:
            app.multiselect[0].set_value([]).run()
            assert app.info
        if page == "Forecast":
            app.slider[0].set_value(7).run()
            assert not app.exception
