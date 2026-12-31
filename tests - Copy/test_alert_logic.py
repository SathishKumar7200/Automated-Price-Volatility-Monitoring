import sqlite3
from pathlib import Path

from price_monitor import check_and_alert, load_dataset_into_sqlite


def test_alert_triggers_when_price_is_below_target_and_in_stock():
    row = {
        "product": "DEWALT Drill",
        "website": "amazon",
        "price": 89.99,
        "in_stock": 1,
        "list_price": 149.99,
        "date": 1694534400,
        "prod_id": "DEWALT-DRILL-1",
    }
    watch_entry = {"prod_id": "DEWALT-DRILL-1", "website": "amazon", "target_price": 99.0, "user_email": "user@example.com"}

    result = check_and_alert(row, watch_entry)

    assert result is True


def test_no_alert_when_product_is_out_of_stock():
    row = {
        "product": "DEWALT Drill",
        "website": "amazon",
        "price": 79.99,
        "in_stock": 0,
        "list_price": 149.99,
        "date": 1694534400,
        "prod_id": "DEWALT-DRILL-1",
    }
    watch_entry = {"prod_id": "DEWALT-DRILL-1", "website": "amazon", "target_price": 99.0, "user_email": "user@example.com"}

    result = check_and_alert(row, watch_entry)

    assert result is False


def test_no_alert_when_price_is_above_target():
    row = {
        "product": "DEWALT Drill",
        "website": "amazon",
        "price": 125.0,
        "in_stock": 1,
        "list_price": 149.99,
        "date": 1694534400,
        "prod_id": "DEWALT-DRILL-1",
    }
    watch_entry = {"prod_id": "DEWALT-DRILL-1", "website": "amazon", "target_price": 99.0, "user_email": "user@example.com"}

    result = check_and_alert(row, watch_entry)

    assert result is False


def test_load_dataset_into_sqlite_handles_millisecond_epoch_dates():
    dataset_path = Path(__file__).resolve().parents[1] / "data" / "clean_prices.csv"
    if not dataset_path.exists():
        return

    db_path = Path(__file__).resolve().parent / "tmp_price_monitor.db"
    if db_path.exists():
        db_path.unlink()

    count = load_dataset_into_sqlite(dataset_path, db_path)

    assert count > 0
    with sqlite3.connect(db_path) as conn:
        row_count = conn.execute("SELECT COUNT(*) FROM price_history").fetchone()[0]
        assert row_count == count
