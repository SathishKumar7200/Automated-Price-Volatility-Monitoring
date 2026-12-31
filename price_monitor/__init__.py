from .core import check_and_alert, process_price_rows
from .database import (
    add_watchlist_entry,
    ensure_database,
    get_price_history,
    get_watchlist,
    load_dataset_csv,
    load_dataset_into_sqlite,
    save_price_history,
)
from .emailer import build_alert_email, send_email_alert

__all__ = [
    "check_and_alert",
    "process_price_rows",
    "ensure_database",
    "load_dataset_csv",
    "load_dataset_into_sqlite",
    "save_price_history",
    "add_watchlist_entry",
    "get_watchlist",
    "get_price_history",
    "build_alert_email",
    "send_email_alert",
]
