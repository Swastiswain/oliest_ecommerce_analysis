"""Dashboard smoke tests using only the checked-in CSV exports."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30)
    app.run()
    assert not app.exception
    assert len(app.metric) == 4
    for page in ["Sales analytics", "Customer insights", "Delivery analytics",
                 "Seller performance", "Business insights"]:
        app.radio[0].set_value(page).run()
        assert not app.exception
        assert app.title[0].value == page
        if page == "Sales analytics":
            app.select_slider[0].set_range("Jan 2017", "Mar 2017").run()
            assert not app.exception
        if page in ("Delivery analytics", "Seller performance"):
            app.multiselect[0].select("SP").run()
            assert not app.exception
            assert set(app.dataframe[0].value["State"]) == {"SP"}
