"""Worksheet 02-data/01 reference solutions (SQLite, stdlib only).

python solutions_code.py                    # build an in-memory DB and assert every Part B answer
python solutions_code.py --create ws.db     # also write the practice database to a file
"""
from __future__ import annotations

import sqlite3
import sys

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE customers (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
                        country TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
                       price_cents INTEGER NOT NULL CHECK (price_cents >= 0));
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
                     status TEXT NOT NULL CHECK (status IN ('pending','paid','shipped','cancelled')),
                     created_at TEXT NOT NULL);
CREATE TABLE order_items (order_id INTEGER NOT NULL REFERENCES orders(id), product_id INTEGER NOT NULL REFERENCES products(id),
                          qty INTEGER NOT NULL CHECK (qty > 0), unit_price_cents INTEGER NOT NULL,
                          PRIMARY KEY (order_id, product_id));
CREATE TABLE categories (id INTEGER PRIMARY KEY, parent_id INTEGER REFERENCES categories(id), name TEXT NOT NULL);
CREATE TABLE raw_events (user_id INTEGER, event TEXT, ts TEXT, payload TEXT);
"""

DATA = """
INSERT INTO customers VALUES
 (1,'asha@x.com','Asha','IN','2025-01-02'),(2,'ben@x.com','Ben','US','2025-01-05'),
 (3,'chen@x.com','Chen','CN','2025-01-09'),(4,'dev@x.com','Dev','IN','2025-02-01'),
 (5,'eva@x.com','Eva','DE','2025-02-11');
INSERT INTO products VALUES
 (1,'Laptop','Electronics',90000),(2,'Phone','Electronics',50000),(3,'Earbuds','Electronics',5000),
 (4,'Desk','Home',20000),(5,'Lamp','Home',3000),(6,'Novel','Books',800),(7,'Textbook','Books',4500);
INSERT INTO orders VALUES
 (1,1,'paid','2025-01-10'),(2,1,'shipped','2025-02-15'),(3,2,'paid','2025-01-20'),
 (4,2,'cancelled','2025-02-02'),(5,3,'pending','2025-02-20'),(6,1,'paid','2025-03-01'),(7,4,'shipped','2025-03-05');
INSERT INTO order_items VALUES
 (1,1,1,90000),(1,3,2,5000),(2,6,3,800),(3,2,1,50000),(3,5,2,3000),
 (4,4,1,20000),(5,7,1,4500),(6,4,1,20000),(7,3,1,5000),(7,6,2,800);
INSERT INTO categories VALUES (1,NULL,'Electronics'),(2,1,'Computers'),(3,2,'Laptops'),(4,1,'Audio'),(5,NULL,'Home');
INSERT INTO raw_events VALUES (1,'login','2025-01-01T10:00','a'),(1,'login','2025-01-01T11:00','b'),
 (1,'buy','2025-01-01T12:00','c'),(2,'login','2025-01-02T09:00','d'),(2,'login','2025-01-02T09:00','d');
"""

Q = {
    "B1": "SELECT name FROM customers WHERE country = 'IN' ORDER BY name",
    "B2": """SELECT SUM(oi.qty * oi.unit_price_cents) / 100.0 FROM order_items oi
             JOIN orders o ON o.id = oi.order_id WHERE o.status IN ('paid','shipped')""",
    "B3": """SELECT p.category, SUM(oi.qty * oi.unit_price_cents) / 100.0 AS revenue
             FROM order_items oi JOIN orders o ON o.id = oi.order_id JOIN products p ON p.id = oi.product_id
             WHERE o.status IN ('paid','shipped') GROUP BY p.category ORDER BY revenue DESC""",
    "B4": """SELECT c.name FROM customers c
             WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id) ORDER BY c.name""",
    "B5": """WITH s(status) AS (VALUES ('pending'),('paid'),('shipped'),('cancelled'))
             SELECT s.status, COUNT(o.id) FROM s LEFT JOIN orders o ON o.status = s.status
             GROUP BY s.status ORDER BY s.status""",
    "B6": """WITH spend AS (
               SELECT o.customer_id, COUNT(DISTINCT o.id) AS n, SUM(oi.qty * oi.unit_price_cents) AS cents
               FROM orders o JOIN order_items oi ON oi.order_id = o.id
               WHERE o.status <> 'cancelled' GROUP BY o.customer_id)
             SELECT c.name, COALESCE(s.n, 0), COALESCE(s.cents, 0) / 100.0
             FROM customers c LEFT JOIN spend s ON s.customer_id = c.id ORDER BY c.id""",
    "B7": """SELECT category, name FROM (
               SELECT category, name, ROW_NUMBER() OVER (PARTITION BY category ORDER BY price_cents DESC) AS rn
               FROM products) WHERE rn <= 2 ORDER BY category, rn""",
    "B8": """WITH ot AS (
               SELECT o.id, o.customer_id, o.created_at, SUM(oi.qty * oi.unit_price_cents) AS cents
               FROM orders o JOIN order_items oi ON oi.order_id = o.id GROUP BY o.id)
             SELECT customer_id, id, cents,
                    SUM(cents) OVER (PARTITION BY customer_id ORDER BY created_at
                                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running
             FROM ot WHERE customer_id = 1 ORDER BY created_at""",
    "B9": """SELECT id, customer_id,
                    julianday(created_at) - julianday(LAG(created_at) OVER (PARTITION BY customer_id ORDER BY created_at))
             FROM orders WHERE customer_id = 1 ORDER BY created_at""",
    "B10": """WITH spend AS (
                SELECT o.customer_id, SUM(oi.qty * oi.unit_price_cents) AS cents
                FROM orders o JOIN order_items oi ON oi.order_id = o.id
                WHERE o.status <> 'cancelled' GROUP BY o.customer_id)
              SELECT c.name FROM spend s JOIN customers c ON c.id = s.customer_id
              WHERE s.cents > (SELECT AVG(cents) FROM spend) ORDER BY c.name""",
    "B11": """WITH m AS (
                SELECT strftime('%Y-%m', o.created_at) AS month, SUM(oi.qty * oi.unit_price_cents) / 100.0 AS revenue
                FROM orders o JOIN order_items oi ON oi.order_id = o.id
                WHERE o.status IN ('paid','shipped') GROUP BY month)
              SELECT month, revenue, revenue - LAG(revenue) OVER (ORDER BY month) FROM m ORDER BY month""",
    "B12": """WITH RECURSIVE path(id, full_path) AS (
                SELECT id, name FROM categories WHERE parent_id IS NULL
                UNION ALL
                SELECT c.id, p.full_path || ' > ' || c.name FROM categories c JOIN path p ON c.parent_id = p.id)
              SELECT full_path FROM path ORDER BY full_path""",
    "B13": """SELECT user_id, event, ts FROM (
                SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id, event ORDER BY ts DESC) AS rn FROM raw_events)
              WHERE rn = 1 ORDER BY user_id, event""",
}


def build(path: str = ":memory:") -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.executescript(SCHEMA + DATA)
    return con


def check(con: sqlite3.Connection) -> None:
    r = {k: con.execute(q).fetchall() for k, q in Q.items()}
    assert r["B1"] == [("Asha",), ("Dev",)]
    assert r["B2"] == [(1850.0,)]
    assert r["B3"] == [("Electronics", 1550.0), ("Home", 260.0), ("Books", 40.0)]
    assert r["B4"] == [("Eva",)]
    assert r["B5"] == [("cancelled", 1), ("paid", 3), ("pending", 1), ("shipped", 2)]
    assert r["B6"] == [("Asha", 3, 1224.0), ("Ben", 1, 560.0), ("Chen", 1, 45.0), ("Dev", 1, 66.0), ("Eva", 0, 0.0)]
    assert r["B7"] == [("Books", "Textbook"), ("Books", "Novel"), ("Electronics", "Laptop"),
                       ("Electronics", "Phone"), ("Home", "Desk"), ("Home", "Lamp")]
    assert r["B8"] == [(1, 1, 100000, 100000), (1, 2, 2400, 102400), (1, 6, 20000, 122400)]
    assert r["B9"] == [(1, 1, None), (2, 1, 36.0), (6, 1, 14.0)]
    assert r["B10"] == [("Asha",), ("Ben",)]
    assert r["B11"] == [("2025-01", 1560.0, None), ("2025-02", 24.0, -1536.0), ("2025-03", 266.0, 242.0)]
    assert r["B12"] == [("Electronics",), ("Electronics > Audio",), ("Electronics > Computers",),
                        ("Electronics > Computers > Laptops",), ("Home",)]
    assert r["B13"] == [(1, "buy", "2025-01-01T12:00"), (1, "login", "2025-01-01T11:00"), (2, "login", "2025-01-02T09:00")]

    # B14 upsert
    con.execute("CREATE UNIQUE INDEX ux_products_name ON products(name)")
    upsert = """INSERT INTO products (name, category, price_cents) VALUES (?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET price_cents = excluded.price_cents"""
    con.execute(upsert, ("Lamp", "Home", 3500))
    con.execute(upsert, ("Chair", "Home", 7000))
    assert con.execute("SELECT price_cents FROM products WHERE name='Lamp'").fetchone() == (3500,)
    assert con.execute("SELECT COUNT(*) FROM products").fetchone() == (8,)

    # B15 plan before/after index
    plan = lambda: " ".join(row[-1] for row in con.execute("EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 3"))
    assert plan().startswith("SCAN")
    con.execute("CREATE INDEX idx_orders_customer ON orders(customer_id)")
    assert "USING INDEX idx_orders_customer" in plan()

    # C1 demonstration: joining items multiplies order counts
    inflated = con.execute("""SELECT COUNT(o.id) FROM orders o JOIN order_items oi ON oi.order_id = o.id
                              WHERE o.customer_id = 1""").fetchone()[0]
    correct = con.execute("SELECT COUNT(*) FROM orders WHERE customer_id = 1").fetchone()[0]
    assert (inflated, correct) == (4, 3)

    # C2 demonstration: NOT IN with a NULL returns nothing
    con.execute("CREATE TABLE ids (customer_id INTEGER)")
    con.execute("INSERT INTO ids VALUES (1), (NULL)")
    assert con.execute("SELECT name FROM customers WHERE id NOT IN (SELECT customer_id FROM ids)").fetchall() == []
    assert len(con.execute("SELECT name FROM customers c WHERE NOT EXISTS "
                           "(SELECT 1 FROM ids i WHERE i.customer_id = c.id)").fetchall()) == 4


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--create":
        build(sys.argv[2]).commit()
        print(f"created {sys.argv[2]}")
    check(build())
    print("worksheet 02-data/01 reference solutions: all asserts passed")
