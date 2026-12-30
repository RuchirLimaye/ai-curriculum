# 07 - Python Data Stack: Notes

Goal: load, clean, explore, visualise and summarise data with Jupyter, NumPy, pandas and Matplotlib/seaborn; understand why these tools are fast and how they connect to ML (module 09) and to embeddings, images and datasets for AI work.

## Contents
1. Environment and Jupyter
2. NumPy: arrays, indexing, broadcasting, linear algebra
3. pandas: Series and DataFrame
4. Loading, inspecting, cleaning
5. Selecting, filtering, transforming
6. Aggregation: groupby, pivot, joins, time series
7. Visualisation
8. Exploratory data analysis (EDA) recipe
9. Statistics you must know
10. Performance and big data (Parquet, Polars, DuckDB)
11. Data for AI work: text, images, embeddings
12. Reproducibility and good notebook practice
13. Common pitfalls

---

## 1. Environment and Jupyter

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install numpy pandas matplotlib seaborn scipy scikit-learn jupyterlab pyarrow
jupyter lab                       # or use VS Code notebooks (.ipynb) / "# %%" cells in .py files
```
- **Notebook** = ordered cells of code/markdown with saved outputs. Great for exploration and communication; poor for production.
- Habits: restart kernel and **Run All** before sharing (hidden state bugs); keep cells small; one idea per cell; set seeds; move reusable code to `.py` modules and import it (`%load_ext autoreload`, `%autoreload 2`).
- Magics: `%timeit expr`, `%%time`, `%matplotlib inline`, `%who`, `!pip list`.
- Version control: strip outputs with `nbstripout`, or pair with `jupytext` (`.py` percent format).
- Free GPUs for experiments: Google Colab, Kaggle notebooks (do not upload sensitive data).

## 2. NumPy: arrays, indexing, broadcasting, linear algebra

Why NumPy: homogeneous typed arrays stored contiguously in memory, with operations implemented in C (vectorised, 10-100x faster than Python loops). pandas, scikit-learn, PyTorch tensors all follow its model.

```python
import numpy as np
a = np.array([[1, 2, 3], [4, 5, 6]])            # shape (2, 3), dtype int64
a.shape; a.ndim; a.dtype; a.size
np.zeros((3, 3)); np.ones(4); np.full((2, 2), 7); np.eye(3); np.arange(0, 10, 2); np.linspace(0, 1, 5)
rng = np.random.default_rng(42); rng.normal(size=(100, 3)); rng.integers(0, 10, 5); rng.choice(10, 3, replace=False)
a.reshape(3, 2); a.T; a.flatten(); a.ravel(); a[:, None]; np.expand_dims(a, 0); np.squeeze(b)
np.concatenate([a, a], axis=0); np.stack([x, y]); np.vstack; np.hstack; np.split
```
**Indexing and slicing**
```python
a[0, 1]; a[:, 1]; a[1, :]; a[::2]; a[-1]
a[a > 3]                         # boolean mask -> 1D array
a[[0, 1], [2, 0]]                # fancy indexing (pairs)
np.where(a > 3, a, 0)            # conditional select
```
Slices are **views** (share memory); fancy/boolean indexing returns **copies**. `.copy()` when you need independence.

**Axis semantics**: `axis=0` operates down rows (per column), `axis=1` across columns (per row).
```python
a.sum(); a.sum(axis=0); a.mean(axis=1); a.std(); a.min(); a.argmax(axis=1); np.cumsum(a); np.sort(a); np.argsort(a)
np.unique(x, return_counts=True); np.percentile(x, [50, 95]); np.median(x); np.corrcoef(x, y)
```
**Broadcasting**: arrays of different shapes combine if, aligned from the right, each dimension is equal or 1.
```python
X = np.random.rand(1000, 3)           # (1000, 3)
mean = X.mean(axis=0)                 # (3,)
Xc = X - mean                         # (1000, 3) - (3,) -> broadcast
col = np.array([[1], [2], [3]]); row = np.array([10, 20, 30]); col + row   # (3,1)+(3,) -> (3,3)
```
```mermaid
flowchart LR
    A["(1000,3)"] --> M{{"align right:<br/>3 vs 3 ok<br/>1000 vs (none) stretch"}}
    B["(3,)"] --> M
    M --> R["(1000,3)"]
```
**Linear algebra** (the language of embeddings and neural nets)
```python
A @ B; np.dot(a, b); np.linalg.norm(v); np.linalg.inv(A); np.linalg.solve(A, b); np.linalg.svd(A); np.linalg.eig(A)
# cosine similarity of rows
def cosine_matrix(X): Xn = X / np.linalg.norm(X, axis=1, keepdims=True); return Xn @ Xn.T
np.einsum("ij,jk->ik", A, B)
```
**dtypes and memory**: `float32` (4 B), `float64` (8 B), `int8`...; `arr.nbytes`; `astype`. Mixed int/float upcasts; integer overflow wraps silently in fixed-width types. NaN is a float: `np.isnan`, `np.nanmean`. `np.allclose(a, b)` for float comparison.
**Performance**: avoid Python loops; use vectorised ops; preallocate; use `np.add.at` or `bincount` for scatter-add; `numba` for custom loops (optional).
**Random**: always `np.random.default_rng(seed)` for reproducibility.

## 3. pandas: Series and DataFrame

```python
import pandas as pd
s = pd.Series([10, 20, 30], index=["a", "b", "c"])
df = pd.DataFrame({"name": ["Ada", "Bob"], "age": [36, 41], "city": ["London", "NYC"]})
df.shape; df.columns; df.dtypes; df.index; df.head(); df.tail(); df.sample(5, random_state=0)
df.info(); df.describe(include="all"); df.memory_usage(deep=True)
```
- A **DataFrame** is a table of named columns (each a typed Series) with a row index.
- Common dtypes: `int64`, `float64`, `bool`, `object`/`string` (text), `category`, `datetime64[ns]`, `timedelta`; nullable `Int64`, `boolean`, `string[pyarrow]`.
- pandas 2/3 notes: Copy-on-Write semantics (modifying a derived object never changes the parent) and a dedicated string dtype; avoid chained assignment `df[df.x > 0]["y"] = 1`; use `df.loc[df.x > 0, "y"] = 1`.

## 4. Loading, inspecting, cleaning

```python
df = pd.read_csv("data.csv", parse_dates=["date"], dtype={"id": "string"}, na_values=["", "NA", "-"])
df = pd.read_parquet("data.parquet"); pd.read_json("a.json", lines=True); pd.read_excel("a.xlsx"); pd.read_sql(query, conn)
df.to_csv("out.csv", index=False); df.to_parquet("out.parquet")
pd.read_csv("big.csv", chunksize=100_000)            # iterate chunks
```
**Inspection checklist**: shape, dtypes, `isna().sum()`, `duplicated().sum()`, `nunique()`, `value_counts(dropna=False)`, `describe()`, min/max of dates, suspicious values (negative quantities, impossible ages), units.

**Cleaning toolkit**
| Problem | Tools |
|---|---|
| Missing values | `isna`, `dropna(subset=...)`, `fillna(value)`, group-wise fill: `df.groupby("g")["x"].transform("median")`; keep a "was missing" flag if informative |
| Duplicates | `df.duplicated(subset=[...])`, `drop_duplicates(subset=[...], keep="first")` |
| Wrong types | `pd.to_numeric(errors="coerce")`, `pd.to_datetime(errors="coerce")`, `astype("category")` |
| Text inconsistency | `.str.strip().str.lower()`, `.str.replace`, `.str.extract(regex)`, mapping dict |
| Outliers | IQR rule: `q1 - 1.5*IQR`, `q3 + 1.5*IQR`; z-score; domain rules; winsorise/clip; **investigate before removing** |
| Inconsistent categories | `.map`, `.replace`, fuzzy matching (rapidfuzz) |
| Units/currency | normalise early |
| Dates | time zones (`tz_localize`, `tz_convert`), mixed formats (`format="mixed"`), invalid -> NaT |

Document every cleaning step and count rows affected (a "cleaning report"); never silently drop data.

## 5. Selecting, filtering, transforming

```python
df["col"]; df[["a", "b"]]                     # columns
df.loc[row_labels, col_labels]; df.iloc[0:5, 1:3]       # label vs position
df[df.age > 30]; df.query("age > 30 and city == 'NYC'")
df[df.city.isin(["NYC", "SF"])]; df[df.name.str.contains("A", case=False, na=False)]
df.assign(age_next=lambda d: d.age + 1)                 # new columns without mutating
df["flag"] = np.where(df.age > 40, "senior", "junior")
pd.cut(df.age, bins=[0, 30, 50, 120], labels=["young", "mid", "old"]); pd.qcut(df.x, 4)
df.rename(columns={"a": "b"}); df.drop(columns=["x"]); df.sort_values(["a", "b"], ascending=[True, False])
df.set_index("id"); df.reset_index(drop=True)
df["x"].map({...}); df["x"].apply(func)    # prefer vectorised ops over apply
df.explode("tags"); df.melt(id_vars="id"); df.pivot(index="id", columns="k", values="v")
df.pipe(clean).pipe(enrich)                # readable pipelines
```
**Method chaining** gives readable, linear transformations:
```python
result = (
    raw.rename(columns=str.lower)
       .assign(date=lambda d: pd.to_datetime(d.date, errors="coerce"))
       .query("amount > 0")
       .dropna(subset=["date"])
)
```
Avoid loops over rows (`iterrows` is slow); vectorise, use `groupby`, `merge`, or `.apply` as a last resort.

## 6. Aggregation: groupby, pivot, joins, time series

```python
df.groupby("category")["revenue"].sum()
df.groupby(["region", "category"]).agg(
    revenue=("revenue", "sum"), orders=("order_id", "nunique"), avg_price=("unit_price", "mean")
).reset_index()
df.groupby("g")["x"].transform("mean")        # same length as input (e.g., normalise within group)
df.groupby("g").apply(func)                   # custom, slower
df["x"].rolling(7).mean(); df["x"].expanding().sum(); df["x"].shift(1); df["x"].pct_change(); df["x"].diff()
pd.crosstab(df.a, df.b, normalize="index"); df.pivot_table(index="a", columns="b", values="v", aggfunc="sum", margins=True)
```
**Split-apply-combine**:
```mermaid
flowchart LR
    D[DataFrame] --> S[split by key]
    S --> G1[group A] --> A1[aggregate]
    S --> G2[group B] --> A2[aggregate]
    A1 --> C[combine]
    A2 --> C
    C --> R[result]
```
**Joins**
```python
pd.merge(orders, customers, on="customer_id", how="left", validate="many_to_one")
pd.concat([df1, df2], axis=0, ignore_index=True)
```
| how | keeps |
|---|---|
| inner | keys in both |
| left | all left, matching right (NaN if none) |
| right | all right |
| outer | all |
Always check row counts before/after (`validate=`, `indicator=True`): a many-to-many join silently multiplies rows.

**Time series**
```python
df["date"] = pd.to_datetime(df["date"])
df.set_index("date").resample("MS")["revenue"].sum()       # month start (use "ME" for month end)
df["month"] = df.date.dt.to_period("M"); df.date.dt.dayofweek; df.date.dt.hour; df.date.dt.month_name()
df.set_index("date").rolling("7D")["x"].mean(); pd.date_range("2025-01-01", periods=30, freq="D")
```
Beware time zones, daylight saving, partial periods at the ends, and leakage (never use future info when modelling).

## 7. Visualisation

```python
import matplotlib.pyplot as plt, seaborn as sns
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(x, y, marker="o", label="revenue"); ax.set(title="Revenue", xlabel="Month", ylabel="USD"); ax.legend(); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig("out.png", dpi=150)
df.plot(kind="bar"); df["x"].hist(bins=30); sns.boxplot(data=df, x="g", y="v"); sns.heatmap(corr, annot=True, cmap="vlag", center=0)
sns.scatterplot(data=df, x="a", y="b", hue="g"); sns.pairplot(df.sample(500)); sns.histplot(df.x, kde=True)
```
| Question | Chart |
|---|---|
| distribution of one variable | histogram, KDE, box/violin |
| compare groups | bar (with error bars), box |
| change over time | line |
| relationship of two numbers | scatter (+ trend line) |
| correlation overview | heatmap |
| parts of a whole | stacked bar (avoid pies with many slices) |
| geographic | map (geopandas, plotly) |
Rules: label axes and units, start bars at zero, avoid 3D and dual axes, choose colour-blind-friendly palettes, one message per chart, annotate key points, consistent scales when comparing. Interactive: **plotly**, **altair**. Apps: **Streamlit**, **Gradio**, **Dash**.

## 8. Exploratory data analysis (EDA) recipe

```mermaid
flowchart TD
    A[Define the question and the unit of analysis] --> B[Load and inspect: shape, types, missing, duplicates]
    B --> C[Clean + document changes]
    C --> D[Univariate: distributions, outliers]
    D --> E[Bivariate: groups, correlations, time trends]
    E --> F[Check leakage and sampling bias]
    F --> G[Hypotheses + simple tests]
    G --> H[Summarise findings + next steps]
```
Always ask: Where did the data come from? What does one row represent? What is missing and why? Are there duplicates? Does the sample represent the population? What would change my conclusion?

## 9. Statistics you must know

- **Descriptive**: mean, median, mode, variance, standard deviation, quantiles, skewness; prefer median for skewed data.
- **Distributions**: normal, uniform, binomial, Poisson, exponential, long-tail/power-law (web traffic, order values).
- **Correlation**: Pearson (linear), Spearman (rank); **correlation is not causation**; Simpson's paradox.
- **Sampling & uncertainty**: standard error $\text{SE}=\sigma/\sqrt{n}$; 95% CI $\approx \bar{x} \pm 1.96\,\text{SE}$; bootstrap: resample with replacement to estimate uncertainty of any metric.
- **Hypothesis testing**: null/alternative, p-value (probability of data at least this extreme if the null were true; not the probability the null is true), significance level, power, multiple-comparison problem; t-test, chi-square, Mann-Whitney (`scipy.stats`). Effect size matters as much as significance.
- **A/B testing**: randomise, pre-define metric and sample size, avoid peeking, check sample ratio mismatch.
- **Bias & leakage**: selection bias, survivorship bias, label leakage, train/test contamination.

## 10. Performance and big data

- **Formats**: CSV (slow, ambiguous types) vs **Parquet** (columnar, compressed, typed; default for analytics). Arrow for in-memory columnar exchange.
- **Memory tricks**: read only needed columns (`usecols`), downcast (`pd.to_numeric(downcast=...)`), `category` dtype for low-cardinality strings, chunked reading, `float32`.
- **Faster engines**: **Polars** (multi-threaded, lazy API), **DuckDB** (SQL on files/DataFrames, out-of-core), Dask/PySpark (clusters).
```python
import duckdb
duckdb.sql("select category, sum(revenue) from 'orders.parquet' group by 1 order by 2 desc").df()
import polars as pl
pl.scan_parquet("orders.parquet").group_by("category").agg(pl.col("revenue").sum()).collect()
```
- Profile before optimising: `%timeit`, `df.memory_usage(deep=True)`, `pandas-profiling/ydata-profiling` for quick EDA.

## 11. Data for AI work: text, images, embeddings

- **Text**: normalise (Unicode, whitespace), deduplicate, language detection, length distributions, token counts (`tiktoken`), PII removal; JSONL for datasets; `datasets` (Hugging Face) library for large corpora.
- **Images**: Pillow/OpenCV load as `H x W x C` uint8 arrays; normalise to float; channels-first for PyTorch (`C x H x W`); check class balance, image sizes, corrupt files, duplicates (perceptual hash).
- **Embeddings**: matrices of shape `(n_items, dim)` in float32; cosine similarity via normalised dot products; `np.argpartition` for top-k; storage in Parquet/NumPy `.npy` or a vector DB; 1M x 768 float32 ≈ 3 GB.
- **Splits**: train/validation/test with stratification and grouping (do not leak the same user/document into both); fixed seeds; save split IDs.
- **Labels**: quality control, inter-annotator agreement.

## 12. Reproducibility and good notebook practice

- Pin dependencies (`requirements.txt`/lock file), set seeds, record data versions (DVC/hash), keep raw data immutable (`data/raw`), write processed data to `data/processed`.
- Structure: `data/`, `notebooks/`, `src/`, `reports/`, `tests/`.
- Test cleaning functions (MP7 does); assert invariants in code (`assert df.order_id.is_unique`); use `pandera` or Great Expectations for schema checks.
- Parameterise paths and dates; avoid hard-coded absolute paths; log row counts at each step.

## 13. Common pitfalls

| Pitfall | Fix |
|---|---|
| Chained assignment / `SettingWithCopyWarning` | use `.loc` and `.assign` |
| `apply(axis=1)` on big data | vectorise |
| Merge duplicates rows | check keys uniqueness, `validate=` |
| Mixed dtypes after CSV read | specify `dtype`, `parse_dates` |
| Comparing floats / NaN | `np.isclose`, `isna` (NaN != NaN) |
| Dropping NaNs blindly | understand why missing |
| Averaging averages | weight by counts |
| Using mean on skewed data | median, log scale |
| Ignoring time zones | normalise to UTC |
| Leakage in feature engineering | compute stats on train only |
| Pie charts, truncated axes | choose honest charts |
| Notebook out-of-order execution | Run All from a fresh kernel |
