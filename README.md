# Automated Price volatility monitoring : A Distributed Scraping and multi-channel Alert Engineering

A Flask-based dashboard for maintaining a product watchlist, setting target prices, viewing sample price history, and identifying products whose latest available in-stock price is at or below the target.

## Run on Windows / VS Code

1. Open this project folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Activate the existing virtual environment if it is not already active:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the Flask dashboard:

   ```powershell
   python watchlist_app.py
   ```

6. Open **http://127.0.0.1:5000** in your browser.

Stop the server with `Ctrl+C` in the terminal.

## Dashboard features

- Dashboard summary cards for tracked products, target hits, stock availability, and stored price records.
- Add products to the watchlist with product ID, name, retailer URL, target price, and alert email.
- Show the latest matching price from the supplied CSV snapshot and compare it with the target.
- Display a price trend chart using the available historical CSV rows.
- Remove products from the active watchlist.
- Reload the sample CSV data using the **Refresh sample data** control.

## Important data limitation

The included `data/clean_prices.csv` is a historical sample dataset (Lowe's USD price records). The dashboard uses this data for development and demonstration. Adding a product to the watchlist does **not** automatically scrape a retailer website, and the sample-data refresh does not fetch live prices. Live multi-retailer scraping and scheduled email/Telegram delivery require separate retailer-specific scraper and notification configuration.

## Tests

Run the existing alert-logic tests with:

```powershell
python -m pytest -q tests
```

## Project structure

- `watchlist_app.py` — Flask dashboard and watchlist routes
- `app.py` — command-line demo alert runner
- `price_monitor/core.py` — target-price matching and alert logic
- `price_monitor/database.py` — SQLite and CSV data helpers
- `price_monitor/emailer.py` — SMTP email builder and sender
- `data/clean_prices.csv` — sample retailer price dataset
- `tests/` — alert-logic tests
