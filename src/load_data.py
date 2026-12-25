import sqlite3
import pandas as pd

df = pd.read_csv("data/sales.csv", parse_dates=["date"])
df = df.dropna(subset=["date", "product_id", "product", "quantity"])
df = df.drop_duplicates(subset=["date", "product_id"])
df = df[df["quantity"] >= 0]

if "unit_price" in df.columns:
    df = df[df["unit_price"] > 0]
if "discount_pct" in df.columns:
    df = df[(df["discount_pct"] >= 0) & (df["discount_pct"] <= 100)]

with sqlite3.connect("data/shop.db") as con:
    df.to_sql("sales", con, if_exists="replace", index=False)
print(
    f"Loaded {len(df)} rows ({df['product_id'].nunique()} SKUs) "
    f"with columns: {', '.join(df.columns)}"
)
