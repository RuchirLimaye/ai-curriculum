# 07 - Python Data Stack: Cheatsheet

## NumPy
```python
import numpy as np; rng = np.random.default_rng(42)
np.array([[1,2],[3,4]])  np.zeros((2,3))  np.ones(3)  np.eye(3)  np.arange(0,10,2)  np.linspace(0,1,5)
a.shape a.ndim a.dtype a.size a.nbytes   a.reshape(3,-1) a.T a.ravel() a[:,None] np.concatenate([a,b],axis=0) np.stack([a,b])
a[0,1] a[:,1] a[1:,:2] a[a>3] a[[0,2]] np.where(c, x, y)       # slices = views, masks = copies
a.sum(axis=0) a.mean(axis=1) a.std() a.min() a.max() a.argmax(axis=1) np.cumsum(a) np.sort(a) np.argsort(a)
np.percentile(a,[50,95]) np.unique(a, return_counts=True) np.corrcoef(x,y) np.isnan(a) np.nanmean(a) np.allclose(a,b)
A @ B  np.linalg.norm(v)  np.linalg.inv(A)  np.linalg.solve(A,b)  np.einsum("ij,jk->ik",A,B)
rng.normal(size=(3,3)) rng.integers(0,10,5) rng.choice(10,3,replace=False) rng.permutation(10)
```
| Memory | Bytes |
|---|---|
| float64 / float32 / float16 | 8 / 4 / 2 |
| int64 / int32 / int8 | 8 / 4 / 1 |
| 1M x 768 float32 | ~3.07 GB |

Broadcasting rule: align shapes from the right; each pair must be equal or 1. `axis=0` -> collapses rows (per column result), `axis=1` -> collapses columns (per row result).

## pandas: IO and inspection
```python
pd.read_csv(p, usecols=[...], dtype={...}, parse_dates=[...], na_values=[...], chunksize=N)
pd.read_parquet(p) pd.read_json(p, lines=True) df.to_csv(p, index=False) df.to_parquet(p)
df.shape df.dtypes df.info() df.describe() df.head() df.sample(5, random_state=0)
df.isna().sum() df.duplicated().sum() df.nunique() df.col.value_counts(dropna=False)
```

## pandas: select/transform
```python
df["a"]  df[["a","b"]]  df.loc[mask, "a"]  df.iloc[0:5]  df.query("a > 3 and b == 'x'")  df[df.a.isin([1,2])]
df.assign(c=lambda d: d.a * 2)  df.rename(columns=...)  df.drop(columns=...)  df.sort_values(["a","b"], ascending=[1,0])
df.astype({"a":"int32"})  pd.to_numeric(s, errors="coerce")  pd.to_datetime(s, errors="coerce")
s.str.strip().str.lower()  s.str.contains("x", na=False)  s.str.extract(r"(\d+)")  s.map({...})  s.fillna(0)  s.clip(0, 100)
np.where(cond, a, b)  pd.cut(s, bins, labels)  pd.qcut(s, 4)  df.drop_duplicates(subset=["id"])  df.dropna(subset=["a"])
df.pipe(f).pipe(g)
```

## pandas: aggregation
```python
df.groupby("g")["x"].agg(["sum","mean","count"])
df.groupby(["a","b"]).agg(total=("x","sum"), n=("id","nunique")).reset_index()
df.groupby("g")["x"].transform("mean")         # same shape as df
df.pivot_table(index="a", columns="b", values="x", aggfunc="sum", fill_value=0, margins=True)
pd.crosstab(df.a, df.b, normalize="index")
pd.merge(a, b, on="k", how="left", validate="many_to_one", indicator=True)
pd.concat([a, b], ignore_index=True)    df.melt(id_vars="id")    df.explode("tags")
s.rolling(7).mean()  s.shift(1)  s.pct_change()  s.diff()  s.cumsum()  s.rank()
df.set_index("date").resample("MS").sum()      df.date.dt.to_period("M")   df.date.dt.dayofweek
```
| Join `how` | Rows kept |
|---|---|
| inner | both |
| left | all left |
| right | all right |
| outer | all |

## Matplotlib / seaborn
```python
fig, ax = plt.subplots(figsize=(8,4)); ax.plot(x, y); ax.set(title="", xlabel="", ylabel=""); fig.tight_layout(); fig.savefig("a.png", dpi=150)
fig, axes = plt.subplots(2, 2, figsize=(10,8)); axes[0,0].hist(x, bins=30)
df.plot(x="a", y="b", kind="line|bar|scatter|hist|box"); df.col.hist(bins=30)
sns.histplot(df.x, kde=True)  sns.boxplot(data=df, x="g", y="v")  sns.heatmap(df.corr(numeric_only=True), annot=True, cmap="vlag", center=0)
sns.scatterplot(data=df, x="a", y="b", hue="g")  sns.barplot(data=df, x="g", y="v", errorbar="ci")
```
| Question | Chart |
|---|---|
| distribution | histogram / box |
| compare groups | bar / box |
| over time | line |
| relationship | scatter |
| correlations | heatmap |

## Stats quick card
| Need | Code |
|---|---|
| mean CI (bootstrap) | `np.percentile([rng.choice(x, len(x)).mean() for _ in range(2000)], [2.5, 97.5])` |
| t-test | `scipy.stats.ttest_ind(a, b, equal_var=False)` |
| chi-square | `scipy.stats.chi2_contingency(pd.crosstab(a, b))` |
| correlation | `df.corr(method="spearman")` |
| IQR outliers | `q1, q3 = s.quantile([.25,.75]); iqr = q3 - q1; s[(s < q1-1.5*iqr) | (s > q3+1.5*iqr)]` |

## EDA checklist
1. Question + unit of analysis 2. shape/dtypes/missing/duplicates 3. clean + log changes 4. distributions + outliers
5. group comparisons + time trends 6. correlations (not causation) 7. leakage/bias check 8. conclusions + caveats

## Faster tools
```python
import duckdb; duckdb.sql("select a, sum(b) from 'f.parquet' group by 1").df()
import polars as pl; pl.scan_parquet("f.parquet").group_by("a").agg(pl.col("b").sum()).collect()
```

## Jupyter
`%timeit expr` `%%time` `%matplotlib inline` `%load_ext autoreload` `%autoreload 2` `!pip list` ; Kernel > Restart and Run All before sharing.

## Pitfalls
`SettingWithCopy` (use `.loc`), merge row explosion (`validate=`), averaging averages, NaN != NaN, float equality, timezone, leakage, iterrows/apply(axis=1) on big data, notebook hidden state.
