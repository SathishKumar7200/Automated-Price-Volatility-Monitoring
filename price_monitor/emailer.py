from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from typing import Any, Dict


def build_alert_email(price_row: Dict[str, Any], watch_entry: Dict[str, Any]) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = f"Price Alert: {price_row.get('product', 'Tracked Product')}"
    msg["From"] = os.getenv("FROM_EMAIL", "your_email@gmail.com")
    msg["To"] = watch_entry.get("user_email", os.getenv("TO_EMAIL", "recipient@example.com"))
    msg.set_content(
        "\n".join(
            [
                "Price Drop Alert!",
                "",
                f"Product: {price_row.get('product', 'Unknown product')}",
                f"Website: {price_row.get('website', 'Unknown website')}",
                f"Current Price: ${price_row.get('price', 0):.2f}",
                f"Target Price: ${watch_entry.get('target_price', 0):.2f}",
                f"Link: {price_row.get('link', 'Not available')}",
            ]
        )
    )
    return msg


def send_email_alert(price_row: Dict[str, Any], watch_entry: Dict[str, Any], *, test_mode: bool = False) -> bool:
    """Send the email if SMTP credentials are configured. If not, return True in test mode."""
    if test_mode:
        return True

    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")

    if not host or not username or not password:
        return False

    msg = build_alert_email(price_row, watch_entry)
    with smtplib.SMTP(host, port) as server:
        server.starttls()
        server.login(username, password)
        server.send_message(msg)
    return True
