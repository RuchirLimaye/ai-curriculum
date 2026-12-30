# SQL Server Mastery (Optional 6-Level Side-Quest)

> [`../01-sql-and-databases`](../01-sql-and-databases/README.md) (PostgreSQL + `pgvector`) remains the **core** database track. This module is an optional 6-level T-SQL side-quest that culminates in **Arcade A8: "Ask My Database"**. Start with the full walkthrough in [`lesson.md`](lesson.md).

---

## 1. The 6-Level T-SQL Side-Quest

| Level | Title | Core Topics | Hands-On Quest |
|---|---|---|---|
| **L1** | **Talking to Tables** | `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`, `HAVING`, `JOIN`, `INSERT`/`UPDATE`/`DELETE` | Rebuild your own lab notes ([`_sources/_converted/sql-notes-labs.md`](../../_sources/_converted/sql-notes-labs.md)) as a progressive SQL escape room |
| **L2** | **Joins, Subqueries & CTEs** | Multi-table `INNER`/`LEFT` joins, correlated subqueries, `WITH` CTEs | AdventureWorksDW: find the top customer per sales territory in 3 different ways |
| **L3** | **Trees, Pivots & Window Functions** | Recursive CTEs, `hierarchyid`, `PIVOT`/`UNPIVOT`, `OVER (PARTITION BY ... ORDER BY ...)` | Org-chart recursion + build an ML feature table (rolling 30-day sales) |
| **L4** | **Teaching the Database Tricks** | Stored procedures, scalar/table-valued functions (TVF), DML/DDL triggers | `usp_score_customer` returning ML-ready features + audit trigger for data lineage |
| **L5** | **Make It Fast** | Execution plans, statistics, B-tree vs. **columnstore** indexes, plan cache | Benchmark rowstore vs. columnstore on a 10M-row synthetic table and inspect the plan |
| **L6** | **Lock the Vault** | Principals, roles, encryption, auditing, **SQL injection** | Attack and fix an injectable Python endpoint; bridge to prompt-to-SQL injection |
| **Boss** | **Arcade A8: "Ask My Database"** | Text-to-SQL agent over `AdventureWorksDW` with read-only role & allow-list guardrails | Natural-language questions -> validated read-only SQL -> answer |

> **Read-alongside references:** Pluralsight SQL Server courses in `_sources/courses/sql/` (personal study only) and your own lab notes in [`_sources/_converted/sql-notes-labs.md`](../../_sources/_converted/sql-notes-labs.md).

---

## 2. Docker Setup (`AdventureWorksDW` on Linux)

1. Start SQL Server 2022 with `_sources/datasets/` mounted at `/backups`:

```bash
docker run \
  -e ACCEPT_EULA=Y \
  -e MSSQL_SA_PASSWORD='<ChooseAStrongPassword!>' \
  -p 1433:1433 \
  -v "$PWD/_sources/datasets:/backups" \
  --name sqlserver-practice \
  -d mcr.microsoft.com/mssql/server:2022-latest
```

2. Inspect the logical file names inside `AdventureWorksDW.bak`:

```sql
RESTORE FILELISTONLY FROM DISK = '/backups/AdventureWorksDW.bak';
```

3. Restore the database (adjust the logical names if your `.bak` version differs):

```sql
RESTORE DATABASE AdventureWorksDW
FROM DISK = '/backups/AdventureWorksDW.bak'
WITH
    MOVE 'AdventureWorksDW2022'     TO '/var/opt/mssql/data/AdventureWorksDW.mdf',
    MOVE 'AdventureWorksDW2022_log' TO '/var/opt/mssql/data/AdventureWorksDW_log.ldf',
    REPLACE;
```

---

## 3. T-SQL <-> PostgreSQL Cheat-Sheet

| Concept | T-SQL (SQL Server) | PostgreSQL |
|---|---|---|
| Row limit | `SELECT TOP (10) * FROM t;` | `SELECT * FROM t LIMIT 10;` |
| Offset / Fetch | `ORDER BY id OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY;` | `ORDER BY id LIMIT 10 OFFSET 20;` |
| Null fallback | `ISNULL(a, b)` / `COALESCE(a, b)` | `COALESCE(a, b)` |
| Current timestamp | `GETDATE()` / `SYSDATETIME()` | `NOW()` / `CURRENT_TIMESTAMP` |
| Auto-increment PK | `id INT IDENTITY(1,1) PRIMARY KEY` | `id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY` |
| Unicode text | `NVARCHAR(100)` / `NVARCHAR(MAX)` | `VARCHAR(100)` / `TEXT` |
| Safe type cast | `TRY_CAST(x AS INT)` | Custom helper or regex check before `CAST` |
| String aggregation | `STRING_AGG(name, ', ')` | `STRING_AGG(name, ', ')` |
| Hierarchies | `hierarchyid` or recursive `WITH` CTE | `ltree` extension or recursive `WITH RECURSIVE` CTE |
| Analytical storage | Clustered / nonclustered `COLUMNSTORE` index | Columnar extensions / Parquet + DuckDB |

---

## 4. Arcade A8: Text-to-SQL Guardrail Spec

When an LLM generates SQL for `AdventureWorksDW`, defense-in-depth requires **both** database-level permissions and application-level validation:

1. **Database Role (Least Privilege):** Connect using a dedicated login mapped only to `db_datareader` (no `db_datawriter`, no `db_ddladmin`, no `sysadmin`).
2. **Statement Allow-List:** Accept only a single `SELECT` or `WITH ... SELECT` statement.
3. **Forbidden Operations:** Reject `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `DROP`, `ALTER`, `CREATE`, `TRUNCATE`, `EXEC`/`EXECUTE`, `GRANT`, `REVOKE`, `DENY`, `BACKUP`, `RESTORE`, `DBCC`, `SHUTDOWN`, `OPENROWSET`, `OPENDATASOURCE`, `BULK`, and `SELECT ... INTO`.
4. **No Stacked Statements or Comments:** Reject any `;` inside the body (only an optional trailing `;` is allowed) and reject `--` or `/* ... */` comments outside string literals.
5. **Result Bound:** Enforce a row cap (e.g., `TOP (100)` / `LIMIT 100`) and query timeout.

See [`sql_guardrails.py`](sql_guardrails.py) for the reference validator and run its test suite:

```bash
python3 -m unittest discover -s 05-data-engineering/09-sql-server-mastery/tests -v
```
