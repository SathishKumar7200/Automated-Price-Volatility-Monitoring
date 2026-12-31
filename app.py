from __future__ import annotations

import os
from pathlib import Path

from price_monitor import (
    add_watchlist_entry,
    ensure_database,
    get_watchlist,
    load_dataset_csv,
    process_price_rows,
    send_email_alert,
)


def ensure_demo_watchlist(db_path: str = "price_monitor.db") -> list[dict]:
    entries = get_watchlist(db_path)
    if entries:
        return entries

    add_watchlist_entry(
        db_path,
        prod_id="797362",
        product_name="20-Volt Max 1/2-in Brushless Cordless Drill (Charger Included)",
        website="https://www.lowes.com/",
        target_price=100.0,
        user_email="user@example.com",
    )
    return get_watchlist(db_path)


def main() -> None:
    dataset_path = Path(os.getenv("DATASET_PATH", "data/clean_prices.csv"))
    ensure_database("price_monitor.db")
    df = load_dataset_csv(dataset_path)
    watchlist = ensure_demo_watchlist("price_monitor.db")

    in_stock_rows = df[df["in_stock"].fillna(0).astype(float) == 1].to_dict("records")
    matches = process_price_rows(in_stock_rows, watchlist)

    if not matches:
        print("No alert triggers found for the current demo watchlist.")
        return

    for match in matches[:10]:
        row = {
            "product": match["product"],
            "website": match["website"],
            "price": match["price"],
            "in_stock": 1,
            "prod_id": match["prod_id"],
        }
        send_email_alert(row, {"target_price": match["target_price"], "user_email": match["user_email"]}, test_mode=True)
        print(
            f"Alert triggered: {match['product']} | {match['website']} | "
            f"Current price ${match['price']:.2f} | Target ${match['target_price']:.2f}"
        )


if __name__ == "__main__":
    main()
