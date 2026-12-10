import sqlite3
import random
from datetime import datetime, timedelta
import pandas as pd


def create_sample_ecommerce_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            segment TEXT NOT NULL,
            signup_date TEXT NOT NULL
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit_price REAL NOT NULL,
            cost_price REAL NOT NULL
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            discount_pct REAL NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """
    )

    cities = ["Mumbai", "Bengaluru", "Delhi", "Ahmedabad", "Pune", "Hyderabad"]
    segments = ["Enterprise", "SMB", "Consumer"]
    customers = []
    for cid in range(1, 51):
        signup = (datetime(2025, 1, 1) + timedelta(days=cid * 5)).strftime("%Y-%m-%d")
        customers.append((cid, f"Customer_{cid:03d}", cities[cid % len(cities)], segments[cid % len(segments)], signup))
    cur.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", customers)

    products = [
        (1, "Cloud ERP Pro", "Software", 25000.0, 8000.0),
        (2, "AI Analytics Suite", "Software", 18000.0, 5000.0),
        (3, "Smart POS Terminal", "Hardware", 12000.0, 7500.0),
        (4, "Thermal Receipt Printer", "Hardware", 4500.0, 2600.0),
        (5, "Annual Support AMC", "Services", 6000.0, 1500.0),
        (6, "Custom API Integration", "Services", 15000.0, 6000.0),
        (7, "Barcode Scanner Pro", "Hardware", 3200.0, 1800.0),
        (8, "HR Payroll Module", "Software", 9500.0, 2500.0),
    ]
    cur.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", products)

    rng = random.Random(42)
    statuses = ["Completed", "Completed", "Completed", "Completed", "Returned"]
    orders = []
    base_date = datetime(2026, 1, 1)
    for oid in range(1, 321):
        cid = rng.randint(1, 50)
        prod = products[rng.randint(0, len(products) - 1)]
        pid, _, _, unit_price, _ = prod
        order_date = (base_date + timedelta(days=rng.randint(0, 330))).strftime("%Y-%m-%d")
        qty = rng.randint(1, 6)
        disc = rng.choice([0.0, 5.0, 10.0, 15.0])
        total = round(unit_price * qty * (1.0 - disc / 100.0), 2)
        status = rng.choice(statuses)
        orders.append((oid, cid, pid, order_date, qty, disc, total, status))

    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", orders)
    conn.commit()
    return conn


def load_csv_to_sqlite(uploaded_file, table_name: str = "uploaded_data") -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    df = pd.read_csv(uploaded_file)
    df.columns = [
        "".join(ch if ch.isalnum() else "_" for ch in str(col).strip().lower()).strip("_") or f"col_{i}"
        for i, col in enumerate(df.columns)
    ]
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    return conn
