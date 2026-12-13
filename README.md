# Sales Performance Dashboard

An interactive command-line sales analytics project using **Python, Pandas, and NumPy**.

## Features
- Loads and merges two CSV files with Pandas.
- Cleans missing and invalid values, removes duplicate IDs, and converts data types.
- Uses NumPy vectorized calculations for revenue, cost, gross profit, profit margin, and a trailing three-month moving average.
- Displays KPIs and grouped revenue/profit by region and product category.
- Filters reports by month, region, and product category.
- Includes fictional sample data so it runs immediately.

## Project files
- `main.py` — dashboard application
- `sales_data.csv` — transaction data
- `products.csv` — product reference data
- `requirements.txt` — Python dependencies

## Run the project
```bash
git clone https://github.com/itzkrutikam0re/sales-performance-dashboard.git
cd sales-performance-dashboard
python -m venv .venv
```
Activate the environment (Windows PowerShell: `.venv\\Scripts\\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`), then run:
```bash
pip install -r requirements.txt
python main.py
```

## KPI formulas
- Revenue = quantity × unit price × (1 − discount)
- Cost = quantity × unit cost
- Gross profit = revenue − cost
- Profit margin = gross profit ÷ revenue × 100
- Average order value = revenue ÷ distinct transaction count

## Data and refresh note
The sample data is fictional. Replace the CSV files with your own data while preserving the required column names. The dashboard reloads both local CSV files each time it returns to the menu, so saved file changes appear in later reports. It is not connected to a live sales platform or streaming feed; a true live dashboard would require a database, API, or streaming source.

## Data cleaning
Duplicate transaction and product IDs are removed. Invalid dates, missing required transaction fields, invalid quantities/prices, invalid product references, and invalid costs are excluded. Missing discounts default to zero and discounts are clipped to the 0–1 range.
