"""Cleans the raw CSV files with Pandas and saves them in data/clean."""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent / "data"
RAW, CLEAN = BASE / "raw", BASE / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

customers = pd.read_csv(RAW / "customers.csv")
products = pd.read_csv(RAW / "products.csv")
orders = pd.read_csv(RAW / "orders.csv")

# Customers: fix spaces/capital letters and fill missing city
customers["city"] = customers["city"].str.strip().str.title().fillna("Unknown")

# Orders: remove duplicates and invalid quantities, fill missing discount
before = len(orders)
orders = orders.drop_duplicates(subset="order_id")
duplicates = before - len(orders)
invalid = int((orders["quantity"] <= 0).sum())
orders = orders[orders["quantity"] > 0].copy()
missing = int(orders["discount"].isna().sum())
orders["discount"] = orders["discount"].fillna(0)   # assumption: blank = no discount

customers.to_csv(CLEAN / "customers.csv", index=False)
products.to_csv(CLEAN / "products.csv", index=False)
orders.to_csv(CLEAN / "orders.csv", index=False)

print(f"Duplicates removed : {duplicates}")
print(f"Invalid quantities : {invalid}")
print(f"Discounts filled   : {missing}")
print(f"Clean orders       : {len(orders)}")
