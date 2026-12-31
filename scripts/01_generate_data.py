"""Creates sample retail data (with deliberate quality problems) in data/raw."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)          # same data on every run
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# Customers
cities = ["Patna", "Delhi", "Mumbai", "Bengaluru", "Kolkata", "Pune"]
customers = pd.DataFrame({
    "customer_id": range(1, 501),
    "customer_name": [f"Customer {i}" for i in range(1, 501)],
    "city": rng.choice(cities, 500),
    "signup_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 365, 500), unit="D"),
})

# Products
catalog = {"Electronics": (800, 25000), "Clothing": (300, 3000),
           "Home": (200, 8000), "Books": (150, 900)}
rows = []
for category, (low, high) in catalog.items():
    for n in range(1, 11):
        price = int(rng.integers(low, high))
        rows.append([len(rows) + 1, f"{category} Item {n}", category,
                     price, round(price * rng.uniform(0.55, 0.85), 2)])
products = pd.DataFrame(rows, columns=["product_id", "product_name", "category", "unit_price", "unit_cost"])

# Orders (one product per order, to keep the model simple)
n = 5000
orders = pd.DataFrame({
    "order_id": range(1, n + 1),
    "customer_id": rng.integers(1, 501, n),
    "product_id": rng.integers(1, 41, n),
    "order_date": pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 730, n), unit="D"),
    "quantity": rng.integers(1, 6, n),
    "discount": rng.choice([0, 0.05, 0.10, 0.20], n, p=[0.5, 0.2, 0.2, 0.1]),
    "status": rng.choice(["Delivered", "Returned", "Cancelled"], n, p=[0.88, 0.07, 0.05]),
})

# Add problems on purpose, so there is real cleaning to do
customers.loc[rng.choice(500, 40, replace=False), "city"] = "  patna "
customers.loc[rng.choice(500, 15, replace=False), "city"] = np.nan
orders.loc[rng.choice(n, 100, replace=False), "discount"] = np.nan
orders.loc[rng.choice(n, 20, replace=False), "quantity"] = -1
orders = pd.concat([orders, orders.sample(60, random_state=1)], ignore_index=True)

customers.to_csv(RAW / "customers.csv", index=False)
products.to_csv(RAW / "products.csv", index=False)
orders.to_csv(RAW / "orders.csv", index=False)
print("Raw files created:", len(customers), "customers,", len(products), "products,", len(orders), "orders")
