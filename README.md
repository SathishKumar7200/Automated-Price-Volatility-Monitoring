# Automated Price Volatility Monitoring: A Distributed Scraping and Multi-Channel Alert Engineering

A Flask-based price monitoring and alert management platform designed to maintain product watchlists, set target prices, analyze historical price movements, identify price fluctuations, and support automated price alerts.

The project focuses on price tracking, volatility analysis, historical data management, and multi-channel notification engineering.

## Overview

Automated Price Volatility Monitoring provides a centralized dashboard for monitoring product prices and identifying products that meet predefined target-price conditions.

The system uses a structured price dataset to display historical price information, compare the latest available in-stock price against user-defined target prices, and identify potential purchasing opportunities.

The architecture is designed to support distributed web scraping and multi-channel alert delivery through email and Telegram integrations.

## Key Features

- **Product Watchlist Management:** Add, monitor, and remove products.
- **Target Price Configuration:** Set a desired price for each product.
- **Price Monitoring Dashboard:** View tracked products and their current available price records.
- **Price Volatility Analysis:** Identify changes in product prices using historical records.
- **Historical Price Tracking:** Maintain and visualize product price history.
- **Target Price Detection:** Identify products whose latest available in-stock price is at or below the configured target.
- **Price Trend Visualization:** Display historical price movements through charts.
- **Alert Management:** Support target-price alert processing.
- **Multi-Channel Alert Architecture:** Designed to support email and Telegram notifications.
- **Sample Data Refresh:** Reload the available historical CSV dataset.

## Dashboard Features

The Flask dashboard provides:

- Dashboard summary cards for tracked products, target hits, stock availability, and stored price records.
- Add products using product ID, product name, retailer URL, target price, and alert email.
- Show the latest matching price from the supplied CSV snapshot.
- Compare product prices with configured target prices.
- Display historical price trends using available CSV records.
- Remove products from the active watchlist.
- Reload sample CSV data using the Refresh Sample Data control.

## System Architecture

The application follows a modular architecture consisting of the following components:

1. **Frontend Dashboard:** Provides the interface for product monitoring and watchlist management.
2. **Flask Backend:** Handles application requests, watchlist operations, and dashboard functionality.
3. **Price Monitoring Module:** Matches product records and evaluates target-price conditions.
4. **Data Processing Module:** Reads and processes historical price records from CSV files.
5. **Database Module:** Manages SQLite storage and CSV data helpers.
6. **Alert Logic Module:** Identifies products that satisfy configured target-price conditions.
7. **Notification Module:** Provides SMTP email-building and sending functionality.

### Architecture Workflow

```text
          User
           |
           v
    Flask Web Dashboard
           |
           v
    Product Watchlist
           |
           v
     Price Monitoring
           |
           v
    Historical Price Data
           |
           v
     Price Analysis
           |
           v
    Target Price Matching
           |
           v
      Alert Processing
           |
      +----+----+
      |         |
      v         v
    Email    Telegram
```

*Note: The architecture illustrates the intended notification and scraping extensions. The current application uses historical CSV data and does not automatically scrape live retailer prices.*

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Data Processing | Pandas |
| Database | SQLite |
| Data Source | CSV Dataset |
| Visualization | Price Trend Charts |
| Email Integration | SMTP |
| Testing | Pytest |
| Development Environment | Visual Studio Code |
| Version Control | Git, GitHub |

## Price Volatility Monitoring

Price volatility monitoring helps identify changes in product prices over time.

The system can analyze price changes using the following formula:

**Percentage Price Change**

\[
\text{Price Change (\%)} =
\frac{P_t-P_{t-1}}{P_{t-1}}\times100
\]

Where:

- \(P_t\) = Current product price.
- \(P_{t-1}\) = Previous product price.

A positive percentage indicates a price increase, while a negative percentage indicates a price decrease.

The target-price matching logic identifies products whose latest available in-stock price is less than or equal to the configured target price.

## Multi-Channel Alert Engineering

The project includes an email notification module and is designed to support multiple notification channels.

| Notification Channel | Purpose |
|---|---|
| Email (SMTP) | Build and send price-related email notifications |
| Telegram | Planned instant price notification integration |
| Dashboard | Display target-price matches and product status |

The notification architecture can be extended to deliver alerts when a product reaches its configured target price.

## Data Management

The project uses a historical CSV dataset and SQLite database helpers.

**Dataset:** `data/clean_prices.csv`

The included dataset contains historical sample price records from Lowe's in USD.

The dashboard uses these records for development, historical price visualization, and demonstration of price-matching functionality.

## Important Data Limitation

The included `data/clean_prices.csv` is a historical sample dataset.

- The dashboard does not automatically scrape retailer websites when a product is added.
- Sample-data refresh reloads the available CSV dataset rather than fetching live prices.
- Live multi-retailer scraping requires retailer-specific scraper implementation.
- Scheduled email and Telegram delivery require additional notification and configuration setup.

These limitations distinguish the current working implementation from the planned distributed scraping and multi-channel alert architecture.

## Running the Project on Windows / VS Code

### 1. Open the Project

Open the project folder in Visual Studio Code.

### 2. Open Terminal

Select **Terminal → New Terminal**.

### 3. Activate Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Start the Flask Dashboard

```powershell
python watchlist_app.py
```

### 6. Open in Browser

```text
http://127.0.0.1:5000
```

Stop the server using `Ctrl + C` in the terminal.

## Testing and Verification

Run the existing alert-logic tests using:

```powershell
python -m pytest -q tests
```

The test suite covers the existing alert-logic functionality.

Testing areas include:

- Target-price matching.
- Product price comparison.
- Alert logic validation.
- Historical price data processing.

## Project Structure

```text
PricePulse/
│
├── watchlist_app.py
├── app.py
├── requirements.txt
│
├── price_monitor/
│   ├── core.py
│   ├── database.py
│   └── emailer.py
│
├── data/
│   └── clean_prices.csv
│
├── tests/
│   └── alert logic tests
│
└── README.md
```

### Main Files

| File | Description |
|---|---|
| `watchlist_app.py` | Flask dashboard and watchlist routes |
| `app.py` | Command-line demo alert runner |
| `price_monitor/core.py` | Target-price matching and alert logic |
| `price_monitor/database.py` | SQLite and CSV data helpers |
| `price_monitor/emailer.py` | SMTP email builder and sender |
| `data/clean_prices.csv` | Historical sample retailer price dataset |
| `tests/` | Alert-logic tests |

## Future Enhancements

- Implement live web scraping across multiple e-commerce websites.
- Introduce distributed scraping workers.
- Implement automated price monitoring schedules.
- Integrate Telegram bot notifications.
- Implement scheduled email alerts.
- Introduce advanced price volatility and anomaly detection.
- Develop machine learning-based price prediction.
- Deploy the application on cloud infrastructure.
- Support additional retailers and product categories.

## Application Screenshots

### 1. Price Monitoring Dashboard

The main dashboard displays tracked products, target-price alerts, stock availability, price records and monitoring status.

<img width="1910" height="1030" alt="image" src="https://github.com/user-attachments/assets/58446bcc-b8ab-4a2a-b5b5-09ab57959788" />



### 2. Product Watchlist and Price Trend

Displays products added to the watchlist, configured target prices, product availability and historical price trend overview.

<img width="1322" height="967" alt="image" src="https://github.com/user-attachments/assets/65484fec-618a-425a-9103-456c728630f2" />


### 3. Add Product and Data Monitoring

Allows users to add products with product ID, product name, retailer URL, target price and alert email. It also provides sample dataset refresh controls and monitoring information.

<img width="531" height="950" alt="image" src="https://github.com/user-attachments/assets/bc5691b1-7612-4b9b-8344-5877340cdba0" />


## Conclusion

Automated Price Volatility Monitoring provides a foundation for intelligent product price tracking and alert management. By combining a Flask-based dashboard, historical price analysis, target-price matching, and an extensible notification architecture, the project aims to simplify product price monitoring.

Future development will focus on distributed scraping, real-time price collection, advanced volatility detection, and multi-channel alert delivery.

---

**Project Title:** Automated Price Volatility Monitoring: A Distributed Scraping and Multi-Channel Alert Engineering

**Developed By:** Sathish Kumar M

**Department:** Artificial Intelligence and Data Science
