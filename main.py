"""Interactive Sales Performance Dashboard using Pandas and NumPy."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
SALES_FILE = ROOT / "sales_data.csv"
PRODUCTS_FILE = ROOT / "products.csv"

def load_data(sales_file=SALES_FILE, products_file=PRODUCTS_FILE):
    """Load, clean, merge, and calculate sales metrics."""
    sales = pd.read_csv(sales_file)
    products = pd.read_csv(products_file)
    sales_required = {"transaction_id", "date", "product_id", "region", "quantity", "unit_price", "discount"}
    product_required = {"product_id", "product_name", "category", "unit_cost"}
    if sales_required - set(sales.columns) or product_required - set(products.columns):
        raise ValueError("One or more required CSV columns are missing.")

    sales = sales.drop_duplicates(subset="transaction_id").copy()
    products = products.drop_duplicates(subset="product_id").copy()
    sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
    for col in ["quantity", "unit_price", "discount"]:
        sales[col] = pd.to_numeric(sales[col], errors="coerce")
    products["unit_cost"] = pd.to_numeric(products["unit_cost"], errors="coerce")
    sales["region"] = sales["region"].astype("string").str.strip()
    products["product_name"] = products["product_name"].astype("string").str.strip()
    products["category"] = products["category"].astype("string").str.strip()

    sales = sales.dropna(subset=["transaction_id", "date", "product_id", "region", "quantity", "unit_price"])
    sales = sales[(sales["quantity"] > 0) & (sales["unit_price"] >= 0)]
    sales["discount"] = sales["discount"].fillna(0).clip(0, 1)
    products = products.dropna(subset=["product_id", "product_name", "category", "unit_cost"])
    products = products[products["unit_cost"] >= 0]

    data = sales.merge(products, on="product_id", how="inner", validate="many_to_one")
    qty = data["quantity"].to_numpy(dtype=float)
    net_price = data["unit_price"].to_numpy(dtype=float) * (1 - data["discount"].to_numpy(dtype=float))
    data["revenue"] = np.multiply(qty, net_price)
    data["cost"] = np.multiply(qty, data["unit_cost"].to_numpy(dtype=float))
    data["profit"] = np.subtract(data["revenue"].to_numpy(), data["cost"].to_numpy())
    revenue = data["revenue"].to_numpy(dtype=float)
    data["profit_margin_pct"] = np.divide(
        data["profit"].to_numpy(dtype=float), revenue,
        out=np.zeros(len(data), dtype=float), where=revenue != 0
    ) * 100
    data["month"] = data["date"].dt.to_period("M").astype(str)
    return data

def currency(value):
    return f"${value:,.2f}"

def overview(data):
    if data.empty:
        print("\nNo transactions found for this selection.")
        return
    revenue = data["revenue"].sum()
    profit = data["profit"].sum()
    order_count = data["transaction_id"].nunique()
    print("\n========== SALES OVERVIEW ==========")
    print(f"Transactions : {order_count:,}")
    print(f"Units sold   : {data['quantity'].sum():,.0f}")
    print(f"Revenue      : {currency(revenue)}")
    print(f"Gross profit : {currency(profit)}")
    print(f"Profit margin: {(profit / revenue * 100) if revenue else 0:.2f}%")
    print(f"Avg. order   : {currency(revenue / order_count if order_count else 0)}")
    print("====================================")

def filter_report(data):
    print("\nAvailable months:", ", ".join(sorted(data["month"].unique())))
    month = input("Month (YYYY-MM, blank for all): ").strip()
    print("Available regions:", ", ".join(sorted(data["region"].unique())))
    region = input("Region (blank for all): ").strip()
    print("Product categories:", ", ".join(sorted(data["category"].unique())))
    category = input("Product line/category (blank for all): ").strip()
    result = data.copy()
    if month:
        result = result[result["month"] == month]
    if region:
        result = result[result["region"].str.casefold() == region.casefold()]
    if category:
        result = result[result["category"].str.casefold() == category.casefold()]
    overview(result)
    if not result.empty:
        top = result.groupby("product_name", as_index=False).agg(
            units=("quantity", "sum"), revenue=("revenue", "sum"), profit=("profit", "sum")
        ).sort_values("revenue", ascending=False).head(5)
        top["revenue"] = top["revenue"].map(currency)
        top["profit"] = top["profit"].map(currency)
        print("\nTop products in selection:\n", top.to_string(index=False))

def grouped_summary(data):
    result = data.groupby(["region", "category"], as_index=False).agg(
        transactions=("transaction_id", "nunique"),
        units=("quantity", "sum"), revenue=("revenue", "sum"), profit=("profit", "sum")
    ).sort_values("revenue", ascending=False)
    if result.empty:
        print("No data available.")
        return
    result["revenue"] = result["revenue"].map(currency)
    result["profit"] = result["profit"].map(currency)
    print("\nRevenue by region and product category:\n", result.to_string(index=False))

def monthly_trend(data):
    monthly = data.groupby("month", as_index=False)["revenue"].sum().sort_values("month")
    if monthly.empty:
        print("No data available.")
        return
    values = monthly["revenue"].to_numpy(dtype=float)
    # NumPy trailing three-month moving average.
    monthly["three_month_avg"] = [
        np.mean(values[max(0, i - 2):i + 1]) for i in range(len(values))
    ]
    monthly["revenue"] = monthly["revenue"].map(currency)
    monthly["three_month_avg"] = monthly["three_month_avg"].map(currency)
    print("\nMonthly revenue trend:\n", monthly.to_string(index=False))

def top_products(data):
    result = data.groupby(["product_name", "category"], as_index=False).agg(
        units=("quantity", "sum"), revenue=("revenue", "sum"), profit=("profit", "sum")
    ).sort_values("profit", ascending=False).head(5)
    if result.empty:
        print("No data available.")
        return
    result["revenue"] = result["revenue"].map(currency)
    result["profit"] = result["profit"].map(currency)
    print("\nTop five products by gross profit:\n", result.to_string(index=False))

def main():
    print("\nWelcome to the Sales Performance Dashboard")
    while True:
        try:
            # Reload on each menu cycle so saved CSV changes appear in later reports.
            data = load_data()
        except (FileNotFoundError, ValueError, pd.errors.ParserError) as exc:
            print(f"Unable to load data: {exc}")
            return
        print("\n1. Sales overview")
        print("2. Filter by month, region, or product category")
        print("3. Revenue by region and category")
        print("4. Monthly revenue and moving average")
        print("5. Top products by gross profit")
        print("6. Exit")
        choice = input("Select 1-6: ").strip()
        if choice == "1":
            overview(data)
        elif choice == "2":
            filter_report(data)
        elif choice == "3":
            grouped_summary(data)
        elif choice == "4":
            monthly_trend(data)
        elif choice == "5":
            top_products(data)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1 to 6.")

if __name__ == "__main__":
    main()
