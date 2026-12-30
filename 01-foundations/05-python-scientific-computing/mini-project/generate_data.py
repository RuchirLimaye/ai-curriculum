"""Generate a realistic, deliberately messy e-commerce dataset (seeded, reproducible).

python generate_data.py --out data --orders 20000 --seed 7
Creates: data/orders.csv, data/customers.csv, data/products.csv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = ["North", "South", "East", "West"]
CATEGORIES = {"Electronics": (150, 600), "Home": (20, 150), "Clothing": (15, 120), "Books": (8, 40), "Sports": (20, 200)}


def make_products(rng: np.random.Generator, per_category: int = 12) -> pd.DataFrame:
    rows, pid = [], 1
    for cat, (lo, hi) in CATEGORIES.items():
        for _ in range(per_category):
            price = round(float(rng.uniform(lo, hi)), 2)
            rows.append({
                "product_id": f"P{pid:03d}",
                "category": cat,
                "name": f"{cat[:3].upper()}-{pid:03d}",
                "base_price": price,
                "cost": round(price * float(rng.uniform(0.45, 0.8)), 2),
            })
            pid += 1
    return pd.DataFrame(rows)


def make_customers(rng: np.random.Generator, n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(1, n + 1)],
        "signup_date": (pd.Timestamp("2023-01-01") + pd.to_timedelta(rng.integers(0, 700, n), unit="D")).strftime("%Y-%m-%d"),
        "segment": rng.choice(["consumer", "small_business", "enterprise"], n, p=[0.7, 0.25, 0.05]),
        "region": rng.choice(REGIONS, n),
    })


def make_orders(rng: np.random.Generator, n_orders: int, customers: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    days = pd.date_range("2024-01-01", "2025-06-30", freq="D")
    doy = days.day_of_year.to_numpy()
    holiday = ((days.month == 11) & (days.day >= 15)) | ((days.month == 12) & (days.day <= 24))
    w = 1 + 0.3 * np.sin(2 * np.pi * (doy - 80) / 365) + np.where(holiday, 0.9, 0.0) + np.linspace(0, 0.4, len(days))
    order_dates = np.sort(rng.choice(days.to_numpy(), n_orders, p=w / w.sum()))

    activity = rng.pareto(2.0, len(customers)) + 1          # a few customers buy a lot
    cust_idx = rng.choice(len(customers), n_orders, p=activity / activity.sum())
    prod_idx = rng.choice(len(products), n_orders)

    base = products["base_price"].to_numpy()[prod_idx]
    is_electronics = (products["category"].to_numpy()[prod_idx] == "Electronics")
    quantity = np.where(is_electronics, rng.choice([1, 2], n_orders, p=[0.9, 0.1]),
                        rng.choice([1, 2, 3, 4, 5], n_orders, p=[0.55, 0.25, 0.1, 0.07, 0.03]))

    return pd.DataFrame({
        "order_id": [f"O{i:06d}" for i in range(1, n_orders + 1)],
        "order_date": pd.to_datetime(order_dates).strftime("%Y-%m-%d"),
        "customer_id": customers["customer_id"].to_numpy()[cust_idx],
        "product_id": products["product_id"].to_numpy()[prod_idx],
        "quantity": quantity.astype(float),
        "unit_price": np.round(base * rng.uniform(0.95, 1.05, n_orders), 2),
        "discount": rng.choice([0.0, 0.05, 0.10, 0.20], n_orders, p=[0.6, 0.2, 0.15, 0.05]),
        "region": customers["region"].to_numpy()[cust_idx],
        "channel": rng.choice(["online", "store", "phone"], n_orders, p=[0.6, 0.3, 0.1]),
        "status": rng.choice(["completed", "returned", "cancelled"], n_orders, p=[0.90, 0.06, 0.04]),
    })


def add_dirt(rng: np.random.Generator, orders: pd.DataFrame) -> pd.DataFrame:
    """Inject realistic data-quality problems the analysis must handle."""
    df = orders.copy()
    n = len(df)
    df.loc[rng.random(n) < 0.03, "region"] = np.nan                                  # missing region
    df.loc[rng.random(n) < 0.005, "quantity"] = np.nan                               # missing quantity
    df.loc[rng.random(n) < 0.003, "unit_price"] *= 10                                # price typos
    messy = rng.random(n) < 0.05
    df.loc[messy, "channel"] = df.loc[messy, "channel"].map(lambda s: rng.choice([s.upper(), s.capitalize(), f" {s} "]))
    slash = rng.random(n) < 0.01
    df.loc[slash, "order_date"] = df.loc[slash, "order_date"].str.replace("-", "/", regex=False)   # mixed date format
    dup = df.sample(frac=0.02, random_state=int(rng.integers(0, 10_000)))
    return pd.concat([df, dup], ignore_index=True).sample(frac=1, random_state=1).reset_index(drop=True)


def generate(n_orders: int = 20_000, n_customers: int = 8_000, seed: int = 7) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    products = make_products(rng)
    customers = make_customers(rng, n_customers)
    orders = add_dirt(rng, make_orders(rng, n_orders, customers, products))
    return {"orders": orders, "customers": customers, "products": products}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="data")
    p.add_argument("--orders", type=int, default=20_000)
    p.add_argument("--customers", type=int, default=8_000)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, frame in generate(a.orders, a.customers, a.seed).items():
        frame.to_csv(out / f"{name}.csv", index=False)
        print(f"wrote {out / (name + '.csv')} ({len(frame):,} rows)")


if __name__ == "__main__":
    main()
