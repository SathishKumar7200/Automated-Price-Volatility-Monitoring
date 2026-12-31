from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional


def check_and_alert(current_price_row: Optional[Dict[str, Any]], watchlist_entry: Optional[Dict[str, Any]]) -> bool:
    """Return True when a row meets the configured target-price alert criteria."""
    if not current_price_row or not watchlist_entry:
        return False

    price = current_price_row.get("price")
    target_price = watchlist_entry.get("target_price")
    in_stock = current_price_row.get("in_stock")
    product_id = current_price_row.get("prod_id")
    row_website = str(current_price_row.get("website", "")).strip().lower()
    watch_website = str(watchlist_entry.get("website", "")).strip().lower()

    if price is None or target_price is None:
        return False

    stock_values = {"1", "true", "yes", "y", "available", "in_stock"}
    stock_value = str(in_stock).strip().lower() if in_stock is not None else ""
    if stock_value not in stock_values and in_stock != 1:
        return False

    if product_id is not None and watchlist_entry.get("prod_id") is not None:
        if str(product_id).strip() != str(watchlist_entry.get("prod_id")).strip():
            return False

    if row_website and watch_website and row_website != watch_website:
        return False

    return float(price) <= float(target_price)


def process_price_rows(price_rows: Iterable[Dict[str, Any]], watchlist_entries: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return all triggered alerts for a batch of prices and watchlist records."""
    watchlist = list(watchlist_entries)
    alerts: List[Dict[str, Any]] = []

    for row in price_rows:
        for entry in watchlist:
            if check_and_alert(row, entry):
                alerts.append(
                    {
                        "product": row.get("product"),
                        "website": row.get("website"),
                        "price": row.get("price"),
                        "target_price": entry.get("target_price"),
                        "user_email": entry.get("user_email"),
                        "prod_id": row.get("prod_id"),
                    }
                )

    return alerts
