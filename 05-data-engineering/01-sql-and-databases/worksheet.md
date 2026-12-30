# 01 - SQL and Postgres: Worksheet

Practice database: run `python solutions_code.py --create worksheet.db` to create a small SQLite shop database (customers, products, orders, order_items, categories), then open it with `sqlite3 worksheet.db` or any SQL client. Answers and runnable checks: `solutions.md`, `solutions_code.py`.

Schema:
```
customers(id, email, name, country, created_at)
products(id, name, category, price_cents)
orders(id, customer_id, status, created_at)                 -- status: pending | paid | shipped | cancelled
order_items(order_id, product_id, qty, unit_price_cents)
categories(id, parent_id, name)                             -- a tree
```

## Part A: Concepts
1. What does "declarative" mean for SQL, and who decides how a query runs?
2. Primary key vs foreign key vs unique constraint.
3. Why store money as integer cents or NUMERIC instead of float?
4. Explain the logical evaluation order of a SELECT. Why can't you use a SELECT alias in WHERE?
5. Why does `WHERE x = NULL` return nothing?
6. LEFT JOIN with a condition on the right table in WHERE: what happens and how to fix it?
7. WHERE vs HAVING.
8. Window function vs GROUP BY: what is the difference in output rows?
9. ROW_NUMBER vs RANK vs DENSE_RANK on ties.
10. What does ACID mean? Give a failure each property prevents.
11. What problem does `FOR UPDATE SKIP LOCKED` solve?
12. Why can an index on `(a, b)` serve `WHERE a = ?` but not `WHERE b = ?`?
13. Why might `WHERE date(created_at) = '2025-01-01'` not use an index? Rewrite it.
14. What is SQL injection and how do you prevent it in Python?
15. When would you choose pgvector instead of a dedicated vector database?
16. What is MVCC and why does Postgres need VACUUM?
17. OFFSET pagination vs keyset pagination.
18. Why use migrations instead of editing the schema by hand?
19. What is the N+1 query problem?
20. Which Postgres index types serve JSONB containment, full-text search and vector similarity?

## Part B: Queries (write and run them)
1. List customers from India (`country = 'IN'`) ordered by name.
2. Total revenue (sum of `qty * unit_price_cents`) of **paid or shipped** orders, in currency units.
3. Revenue per product category, highest first.
4. Customers who have **never** placed an order (use NOT EXISTS).
5. Number of orders per status, including statuses with zero orders in a fixed list (`pending, paid, shipped, cancelled`).
6. For each customer: number of non-cancelled orders and total spent; include customers with zero (LEFT JOIN + COALESCE).
7. Top 2 most expensive products per category (window function).
8. Each customer's orders with a running total of spend ordered by date.
9. For each order, days since the same customer's previous order (`LAG` + `julianday`).
10. Customers whose spend is above the average customer spend (CTE).
11. Month-by-month revenue (`strftime('%Y-%m', created_at)`) and month-over-month change.
12. Full category path for every category, e.g. `Electronics > Computers > Laptops` (recursive CTE).
13. Deduplicate: a `raw_events(user_id, event, ts)` table contains duplicates; keep only the latest row per `(user_id, event)`.
14. Write an UPSERT that inserts a product or updates its price if the name already exists (add a UNIQUE constraint first).
15. Show the query plan of `SELECT * FROM orders WHERE customer_id = 3`, add an index, show the plan again.

## Part C: Debug these
```sql
-- C1: why is revenue inflated?
SELECT c.name, SUM(oi.qty * oi.unit_price_cents) AS revenue, COUNT(o.id) AS n_orders
FROM customers c JOIN orders o ON o.customer_id = c.id JOIN order_items oi ON oi.order_id = o.id
GROUP BY c.name;                  -- n_orders looks too big
-- C2
SELECT name FROM customers WHERE id NOT IN (SELECT customer_id FROM orders);   -- returns nothing after a NULL appears
-- C3
SELECT c.name, o.id FROM customers c LEFT JOIN orders o ON o.customer_id = c.id WHERE o.status = 'paid';
-- C4
SELECT country, name, COUNT(*) FROM customers GROUP BY country;
-- C5 (Python)
cur.execute(f"SELECT * FROM users WHERE email = '{email}'")
-- C6
UPDATE orders SET status = 'cancelled';
```

## Part D: Design
1. Design tables for a multi-tenant RAG app: tenants, users, documents (versions), chunks (with metadata and embeddings), conversations, messages, feedback, llm_calls. Mark PKs, FKs, unique constraints, important indexes and where row-level security applies.
2. Write the SQL that finds documents whose current content hash differs from the hash recorded at last indexing (to re-index).
3. Design a `jobs` table and the SQL for a worker to claim one job safely with many concurrent workers.
4. A text-to-SQL agent will query your analytics DB. List 5 safety controls.

## Part E: Quick quiz
1. `COUNT(*)` vs `COUNT(col)`?
2. Default isolation level in Postgres?
3. Operator for cosine distance in pgvector?
4. How do you enable foreign keys in SQLite?
5. Which clause returns generated ids after an INSERT?
