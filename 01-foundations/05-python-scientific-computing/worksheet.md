# 07 - Python Data Stack: Worksheet

Environment: `pip install numpy pandas matplotlib seaborn scipy`. Use a notebook or `# %%` cells. Reference code for Parts B, C and D is in `solutions_code.py` (run it to see all asserts pass).

## Part A: Concepts
1. Why is a NumPy array faster than a Python list for math?
2. What is broadcasting? What is the result shape of `(5,3) + (3,)`, `(5,1) + (1,4)`, `(5,3) + (5,)` (error?)?
3. View vs copy: which of slicing, boolean indexing, fancy indexing return views?
4. `axis=0` vs `axis=1` for `sum` on a `(rows, cols)` array.
5. Difference between `loc` and `iloc`.
6. What does `groupby().transform("mean")` return compared with `.mean()`?
7. Why can `merge` silently multiply rows? How does `validate=` help?
8. Why should you avoid `df.iterrows()` and `apply(axis=1)` on big tables?
9. Mean vs median: when is each misleading?
10. What is the difference between correlation and causation? Give an example of a confounder.
11. What is a p-value (and what it is not)?
12. Why is Parquet usually better than CSV for analytics?
13. What is data leakage? Give two examples.
14. What is the SettingWithCopy problem and the safe pattern?
15. 1 million embeddings of dimension 1536 as float32: how much memory?

## Part B: NumPy tasks
1. Create a `(6, 4)` array of random normal numbers (seed 0). Standardise each **column** to mean 0 and std 1 using broadcasting; verify with `np.allclose`.
2. Given `X` of shape `(n, d)` and a query vector `q` of shape `(d,)`, compute cosine similarity of `q` to every row without loops, and return the indices of the top-3.
3. Build a distance matrix between all rows of `X` (`(n, d)`) using broadcasting: `D[i, j] = ||x_i - x_j||`. Verify it is symmetric with zero diagonal.
4. Compare the time of summing squares with a Python loop vs `np.sum(a * a)` for `10**6` elements (`%timeit`).
5. Replace all negative values in an array with 0 in three ways: boolean mask, `np.where`, `np.clip`.
6. Given an array of daily temperatures, compute a 7-day moving average with `np.convolve` (or `cumsum` trick).
7. Create a 8x8 checkerboard of 0/1 without loops. Show that slicing gives a view by modifying the slice.
8. Given integer class labels `y` and number of classes `k`, create the one-hot matrix without loops.
9. Implement softmax for rows of a matrix in a numerically stable way (subtract the row max). Explain why.
10. Find the top-k values of a large vector efficiently with `np.argpartition` (do not sort everything).

## Part C: pandas tasks
Use this small dataset:
```python
import pandas as pd, numpy as np
sales = pd.DataFrame({
    "order_id": [1, 2, 3, 4, 5, 6, 7, 8, 8],
    "date": ["2025-01-03", "2025-01-15", "2025-02-02", "2025-02-20", "2025-03-05", "2025-03-07", "2025-03-30", "2025-04-01", "2025-04-01"],
    "customer": ["ann", "bob", "ann", "cy", "bob", "ann", "dee", None, None],
    "region": ["N", "S", "N", "E", " s", "N", "E", "S", "S"],
    "units": [2, 1, 5, np.nan, 3, 1, 4, 2, 2],
    "price": [10.0, 25.0, 10.0, 40.0, 25.0, 10.0, 400.0, 25.0, 25.0],
})
customers = pd.DataFrame({"customer": ["ann", "bob", "cy", "eve"], "tier": ["gold", "silver", "silver", "gold"]})
```
1. Inspect: shape, dtypes, missing per column, duplicate rows.
2. Clean: drop exact duplicates, parse `date`, strip/upper-case `region`, drop rows with missing `units`, cast `units` to int.
3. Flag the outlier price (hint: IQR or compare to product median); describe what you would do and do it.
4. Add `revenue = units * price` and a `month` column (Period).
5. Total revenue per month, and per region; sort descending.
6. Revenue share per region as a percentage (use `transform` or division).
7. Left-join `customers` to `sales`; count orders without a tier; explain why and what `validate="many_to_one"` checks.
8. Pivot table: rows = month, columns = region, values = revenue, with totals.
9. For each customer, compute order count, total revenue, first and last order date (named aggregation).
10. Rank customers by revenue within each tier using `groupby().rank()`.
11. Create a 3-month rolling sum of monthly revenue (note what happens at the start).
12. Create a boolean column `big_order` (revenue above the 75th percentile) and cross-tab it with region.

## Part D: EDA mini exercise
Using the MP7 generated dataset (or any CSV you like):
1. Write down 5 questions a manager could ask.
2. Answer each with a table or chart and one sentence of insight.
3. Find one data-quality issue you would raise with the data owner.
4. Compute a bootstrap 95% CI for the mean order value and for the median; compare widths.
5. Test whether average order value differs between `online` and `store` (Welch t-test) and report the effect size as a difference in means with CI.

## Part E: Visual critique
Find a chart on the Internet that misleads (truncated axis, dual axes, 3D pie). List what is wrong and redraw it honestly with Matplotlib using the same numbers (invent plausible ones if needed).

## Part F: Quick quiz
1. `np.arange(10)[::3]` ->?
2. `pd.Series([1, np.nan, 3]).mean()` ->?
3. Which method counts distinct values in a column?
4. How do you read only 3 columns of a huge CSV?
5. How do you convert strings to datetimes while turning failures into `NaT`?
