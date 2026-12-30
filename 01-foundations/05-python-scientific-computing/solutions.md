# 07 - Python Data Stack: Solutions

Runnable reference code for Parts B and C: [solutions_code.py](solutions_code.py) (`python solutions_code.py`; every claim is asserted).

## Part A
1. Contiguous typed memory and C loops (SIMD, BLAS) versus per-element Python object handling and interpreter overhead; vectorised ops are typically 10-100x faster.
2. Broadcasting aligns shapes from the right; dimensions must match or be 1. `(5,3)+(3,)` -> `(5,3)`; `(5,1)+(1,4)` -> `(5,4)`; `(5,3)+(5,)` -> **error** (3 vs 5); fix with `a + b[:, None]` for a `(5,1)` shape.
3. Basic slicing returns views; boolean and fancy indexing return copies.
4. `axis=0` collapses rows -> one value per column; `axis=1` collapses columns -> one value per row.
5. `loc` selects by label (inclusive slices); `iloc` by integer position (exclusive end).
6. `transform` returns a result aligned to the original rows (same length); `.mean()` returns one row per group.
7. Duplicate keys on both sides create a Cartesian product per key. `validate="many_to_one"` raises if the right table has duplicate keys; `indicator=True` shows unmatched rows.
8. They run Python-level code for each row (slow). Vectorise with column operations, `np.where`, `groupby`, `merge`.
9. Mean misleads with skew/outliers (incomes, order values); median ignores magnitude/shape of the tail and can hide subgroups. Report both and the distribution.
10. Correlation is association; causation needs experiments or causal assumptions. Example: ice-cream sales and drownings correlate because of temperature (confounder).
11. The probability of observing data at least as extreme as yours if the null hypothesis were true. It is not the probability the null is true, not the effect size, and not a measure of importance.
12. Columnar, compressed, typed, supports column pruning and predicate pushdown, smaller and much faster to read.
13. Using information in training that is unavailable at prediction time or leaks the label: scaling/imputing on the full dataset before splitting; features computed from future data; duplicate records across train and test; target-derived features.
14. Assigning to a slice that may be a copy (`df[mask]["x"] = 1`) may not modify the original. Use `df.loc[mask, "x"] = 1` or `df.assign(...)`.
15. $10^6 \times 1536 \times 4 = 6.144 \times 10^9$ bytes ≈ 6.1 GB.

## Part B and C
See the code. Key ideas:
- B2: normalise rows then dot product; B3: `(n,1,d) - (1,n,d)` broadcasting builds all pairwise differences (memory `n*n*d`; for large `n` use `scipy.spatial.distance.cdist` or the expansion `||a||^2 + ||b||^2 - 2ab`).
- B9: `exp(1000)` overflows; subtracting the row max keeps values <= 0 and leaves the softmax unchanged because it divides out.
- B10: `argpartition` is O(n) vs O(n log n) for a full sort.
- C3: order 7 has price 400 vs 10-40 for others: flagged by the IQR rule. In practice **ask the data owner**; capping/imputing is a documented decision, not a default.
- C7: after cleaning, 2 rows have no tier (`dee` is not in `customers`; one row has no customer). A left join keeps them with NaN.
- C11: a rolling window of 3 needs three observations, so the first two results are NaN (`min_periods` can change this).

## Part D (guidance)
1. Example questions: revenue trend; best categories; customer concentration; effect of discounts; return rates by channel.
2. For each, a groupby/pivot + chart + one sentence ("Top 10% of customers produce X% of revenue").
3. Examples: 2% duplicate order IDs, price typos x10, mixed date formats, missing regions.
4. Bootstrap: resample with replacement, compute the statistic 2000 times, take the 2.5 and 97.5 percentiles (see `analysis.bootstrap_ci`). The median CI is typically wider/narrower depending on skew; compare.
5. `scipy.stats.ttest_ind(a, b, equal_var=False)`; report `mean(a) - mean(b)` with a bootstrap CI; mention practical significance, not only the p-value.

## Part E (guidance)
Common problems: truncated y-axis exaggerating differences; dual axes implying correlation; 3D perspective distorting areas; cherry-picked time windows; missing units/sources. Redraw with a zero-based bar chart, labelled axes and a source note.

## Part F
1. `[0 3 6 9]`
2. `2.0` (NaN skipped by default)
3. `df["c"].nunique()`
4. `pd.read_csv(path, usecols=["a", "b", "c"])`
5. `pd.to_datetime(s, errors="coerce")`
