"""Loads the clean CSV files into MySQL. Run sql/01_schema.sql first."""
import os
from getpass import getpass
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

CLEAN = Path(__file__).resolve().parent.parent / "data" / "clean"

url = URL.create(
    "mysql+pymysql",
    username=os.getenv("MYSQL_USER", "root"),
    password=os.getenv("MYSQL_PASSWORD") or getpass("MySQL password: "),
    host=os.getenv("MYSQL_HOST", "localhost"),
    database="retail_db",
)
engine = create_engine(url)

with engine.begin() as conn:
    # empty the tables so the script can be run again safely
    for table in ["orders", "customers", "products"]:
        conn.execute(text(f"DELETE FROM {table}"))
    for table in ["customers", "products", "orders"]:
        df = pd.read_csv(CLEAN / f"{table}.csv")
        df.to_sql(table, conn, if_exists="append", index=False)
        print(f"{table}: {len(df)} rows loaded")
