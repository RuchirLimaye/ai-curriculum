# MP7 - Sales EDA: Dirty Data to Insight Report

**Module:** 07 Python data stack | **Needs:** Python 3.10+, `numpy pandas matplotlib tabulate pytest` (`pip install -r requirements.txt`)

## Goal
Run a complete, reproducible analysis pipeline the way a data scientist/AI engineer would: generate a deliberately messy dataset, clean it with documented and tested steps, enrich via joins, compute KPIs and segments, make honest charts, and write a Markdown report. Everything is scripted (no manual notebook steps) and tested.

## Files
| File | Purpose |
|---|---|
| `generate_data.py` | seeded synthetic data: orders, customers, products, with injected data-quality problems |
| `analysis.py` | the pipeline: `load_data`, `clean_orders`, `enrich`, KPI functions, `rfm`, `bootstrap_ci`, `save_charts`, `write_report`, `run` |
| `test_analysis.py` | 9 pytest tests (cleaning rules, invariants, KPI consistency, RFM, bootstrap, end-to-end) |
| `requirements.txt` | dependencies |

## Run
```bash
cd mini-project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py --out data               # 20k orders (+2% duplicates), 8k customers, 60 products
python analysis.py --data data --out reports      # prints KPIs, writes reports/report.md + 6 PNG charts
pytest -q
```
In VS Code, the `# %%` markers in `analysis.py` let you run it cell by cell interactively. To make a notebook: `pip install jupytext && jupytext --to ipynb analysis.py`.

## How it works

```mermaid
flowchart LR
    G[generate_data.py] --> CSV[(orders.csv<br/>customers.csv<br/>products.csv)]
    CSV --> L[load_data]
    L --> C[clean_orders<br/>+ CleaningReport]
    C --> E[enrich<br/>joins + features]
    E --> A1[kpis]
    E --> A2[monthly_revenue / revenue_by]
    E --> A3[rfm segments]
    E --> A4[bootstrap CI]
    A1 --> R[write_report<br/>report.md]
    A2 --> CH[save_charts<br/>6 PNGs]
    A3 --> R
    A4 --> R
    CH --> R
```

### 1. The data and its planted problems
`generate_data.py` creates realistic structure: seasonality (holiday peak mid-Nov to Dec 24, growth trend), heavy-tailed customer activity (Pareto: few customers buy a lot), category-specific prices and margins. Then `add_dirt` injects problems that real data has:
| Problem | How injected | How `clean_orders` handles it |
|---|---|---|
| duplicate orders (2%) | sampled rows appended | `drop_duplicates(subset="order_id")` |
| missing region (3%) | set to NaN | fill with `"Unknown"` (keeps the rows; flagged in report) |
| missing quantity (0.5%) | NaN | drop (cannot compute revenue), counted |
| price typos x10 (0.3%) | multiplied | replaced by product median if > 5x median |
| messy channel labels (5%) | `ONLINE`, ` store `, `Phone` | `.str.strip().str.lower()` |
| mixed date format (1%) | `2024/03/05` | replace `/` -> `-` then `to_datetime(errors="coerce")` |

Every step is counted in a `CleaningReport` and printed in the report: **never silently drop data**.

### 2. Cleaning is pure and tested
`clean_orders(raw)` returns a new DataFrame (it does not modify the input) and a report. The tests construct tiny hand-made inputs so expected outputs are obvious (e.g. 4 rows in, 3 out because one date is invalid), plus invariants on larger generated data: unique order IDs, positive quantities, no missing regions, only 3 channel values, joins do not multiply rows.

### 3. Enrichment and joins
`enrich` merges products and customers with `validate="many_to_one"`: pandas raises if the right side has duplicate keys, protecting against silent row explosion. It also raises if an order has an unknown product. New columns: `profit = revenue - quantity * cost`, `month` (Period), `weekday`.

### 4. Analysis functions
- **Revenue definition**: only `completed` orders count (`sold()`); returned/cancelled orders are excluded from revenue but used for return/cancel rates. Choosing definitions explicitly is the most important analytical decision.
- **groupby + named aggregation** for monthly revenue, by category, by customer. `pct_change()` gives month-over-month growth.
- **RFM segmentation**: Recency (days since last order), Frequency (orders), Monetary (revenue). Each is scored 1-4 via quartiles (`qcut` on ranks to avoid tied edges), then rules (`np.select`) label customers as champions, at risk, recent, lost, regular. A classic marketing technique, built entirely with vectorised pandas.
- **Bootstrap CI**: resample order revenues with replacement 2000 times, take the 2.5/97.5 percentiles of the mean: an assumption-light confidence interval.
- **Repeat purchase rate**: share of customers with at least two completed orders.

### 5. Charts
Six charts with labelled axes and units: monthly revenue line (shows growth and the Nov-Dec peak), revenue by category (horizontal bars), category x region heatmap, unit-price histograms before and after cleaning (visual proof that the typo fix worked), weekday bars, and a revenue concentration curve (how much revenue comes from the top customers). The Agg backend renders to files so the script works on servers/CI with no display.

### 6. Report
`report.md` collects the cleaning table, KPI table (with the CI), category table, RFM counts and embedded chart images. It can be rendered by GitHub or VS Code preview.

## Tasks
Core:
1. Run the pipeline and read the report. Which three insights would you tell a manager? Which caveats?
2. Open each chart and verify one number from it by recomputing with pandas in a notebook.
3. Break a cleaning rule on purpose (comment out `drop_duplicates`) and see which tests fail.
4. Add an analysis: **discount effectiveness** (does a higher discount increase units per order? margin impact?). Include a chart and a test.

Extensions (pick 2):
- **Cohort retention**: group customers by first-purchase month and compute the percentage ordering in each following month; plot a heatmap.
- **Forecasting baseline**: seasonal-naive and moving-average forecast of monthly revenue; compute MAPE on the last 3 months.
- **Anomaly detection**: flag days whose revenue is more than 3 robust z-scores (median/MAD) from a 28-day rolling median.
- **Schema validation** with `pandera` for raw and cleaned data.
- **Speed**: rewrite the heavy group-bys using Polars or DuckDB and compare timings on 5 million generated rows.
- **Parquet**: save cleaned data as Parquet; compare file size and read time with CSV.
- **Streamlit dashboard** with filters (date range, region, category) reusing the analysis functions.
- **Package** as a CLI with `argparse`/`typer` and a `Makefile` (`make data`, `make report`, `make test`).

## Acceptance checklist
- [ ] `pytest -q` passes; you added tests for each new function
- [ ] Report regenerates from raw CSVs with one command
- [ ] Every row dropped or changed is counted in the cleaning table
- [ ] You can explain why `validate=` is used on merges and why only completed orders count as revenue
- [ ] You can explain RFM and the bootstrap CI in plain words

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: tabulate` | `pip install tabulate` (used for the Markdown table; the code falls back to plain text) |
| Matplotlib font/cache warnings | harmless; delete `~/.cache/matplotlib` if it persists |
| Different numbers than the docs | the data is seeded; use the same `--seed`, `--orders`, `--customers` |
| `Pandas4Warning` messages | update pandas/use the replacement API named in the warning |
| Memory errors with huge `--orders` | read with `chunksize` or use Polars/DuckDB |
