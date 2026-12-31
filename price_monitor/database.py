from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, List, Optional

import pandas as pd


def load_dataset_csv(csv_path: str | Path) -> pd.DataFrame:
    """Load and normalize a prices CSV file."""
    df = pd.read_csv(csv_path)

    if "website" not in df.columns and "platform" in df.columns:
        df["website"] = df["platform"]

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], unit="ms", errors="coerce")

    if "prod_id" in df.columns:
        df = df.drop_duplicates(subset=["prod_id", "website", "date"], keep="last")

    return df.reset_index(drop=True)


def ensure_database(db_path: str | Path = "price_monitor.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prod_id TEXT,
            product_name TEXT,
            website TEXT,
            target_price REAL,
            user_email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS alert_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prod_id TEXT,
            product_name TEXT,
            website TEXT,
            current_price REAL,
            target_price REAL,
            user_email TEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            alert_status TEXT DEFAULT 'sent'
        )
        """
    )
    conn.commit()
    return conn


def save_price_history(df: pd.DataFrame, db_path: str | Path = "price_monitor.db") -> None:
    conn = ensure_database(db_path)
    df.to_sql("price_history", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()


def load_dataset_into_sqlite(csv_path: str | Path, db_path: str | Path = "price_monitor.db") -> int:
    """Load the dataset into SQLite and return the number of rows inserted."""
    df = load_dataset_csv(csv_path)
    conn = ensure_database(db_path)
    table_df = df.copy()
    if "date" in table_df.columns:
        table_df["date"] = pd.to_datetime(table_df["date"], errors="coerce")
    table_df.to_sql("price_history", conn, if_exists="replace", index=False)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_price_history_prod_website_date ON price_history (prod_id, website, date)"
    )
    conn.commit()
    conn.close()
    return len(df)


def add_watchlist_entry(
    db_path: str | Path,
    prod_id: str,
    product_name: str,
    website: str,
    target_price: float,
    user_email: str,
) -> int:
    conn = ensure_database(db_path)
    cursor = conn.execute(
        """
        INSERT INTO watchlist (prod_id, product_name, website, target_price, user_email, is_active)
        VALUES (?, ?, ?, ?, ?, 1)
        """,
        (prod_id, product_name, website, float(target_price), user_email),
    )
    conn.commit()
    entry_id = cursor.lastrowid
    conn.close()
    return int(entry_id)


def get_watchlist(db_path: str | Path = "price_monitor.db") -> List[dict]:
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT prod_id, product_name, website, target_price, user_email FROM watchlist WHERE is_active = 1"
    ).fetchall()
    conn.close()
    return [
        {
            "prod_id": prod_id,
            "product_name": product_name,
            "website": website,
            "target_price": float(target_price),
            "user_email": user_email,
        }
        for prod_id, product_name, website, target_price, user_email in rows
    ]


def get_price_history(
    prod_id: str | None = None,
    website: str | None = None,
    db_path: str | Path = "price_monitor.db",
    limit: int = 30,
) -> List[dict]:
    conn = sqlite3.connect(db_path)
    query = "SELECT prod_id, product, website, price, date FROM price_history"
    params: list[str | int] = []
    clauses: list[str] = []

    if prod_id is not None:
        clauses.append("prod_id = ?")
        params.append(str(prod_id))

    if website is not None:
        clauses.append("website = ?")
        params.append(str(website))

    if clauses:
        query += " WHERE " + " AND ".join(clauses)

    query += " ORDER BY date DESC LIMIT ?"
    params.append(int(limit))

    rows = conn.execute(query, params).fetchall()
    conn.close()

    history = []
    for prod_id_value, product_name, website_value, price_value, date_value in rows:
        if price_value is None:
            continue
        history.append(
            {
                "prod_id": prod_id_value,
                "product": product_name,
                "website": website_value,
                "price": float(price_value),
                "date": str(date_value),
            }
        )
    return list(reversed(history))
