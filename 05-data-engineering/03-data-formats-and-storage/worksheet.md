# 03 - Data Formats and Storage: Worksheet

Setup: `pip install pyarrow duckdb pandas`. Reference code: `solutions_code.py`.

## Part A: Concepts
1. Row vs columnar storage: which suits OLTP and which analytics, and why?
2. Why do columnar formats compress better?
3. List three problems with CSV for large datasets.
4. Why is JSONL preferred over a single JSON array for datasets and logs?
5. Explain row groups, column chunks, pages and the footer in Parquet.
6. What is predicate pushdown and what makes it effective?
7. What is column pruning (projection pushdown)?
8. Dictionary encoding: when does it help?
9. What is Apache Arrow and why does "zero-copy" matter?
10. When would you use DuckDB instead of Postgres? Instead of pandas?
11. What is hive-style partitioning? How do you pick partition columns?
12. What is the small-files problem and how do you fix it?
13. Why keep a raw (bronze) zone immutable?
14. What do table formats (Delta/Iceberg) add on top of Parquet?
15. Why can you not append to an S3 object, and how do pipelines work around it?
16. What is a presigned URL and why is it useful for document uploads?
17. Why should you never load pickles from untrusted sources? What do you use for model weights?
18. Snappy vs Zstd vs Gzip.
19. Name three S3 cost traps.
20. How would you store 50 million 768-d embeddings for offline evaluation? Estimate the size in float32 and float16.

## Part B: Hands-on
1. Create a 1,000,000-row DataFrame (`id`, `ts`, `user_id`, `event` from 5 values, `amount`) with NumPy; save as CSV, JSONL, Parquet (snappy) and Parquet (zstd). Compare file sizes and read times.
2. Read only `event` and `amount` from the Parquet file; compare time with reading all columns.
3. Inspect the Parquet metadata: number of row groups, compression, and min/max of `amount` in the first row group.
4. Write the data sorted by `user_id` with 10 row groups; filter `user_id = 42` with pyarrow and explain why it is faster than on unsorted data.
5. Write a hive-partitioned dataset by `day` with pyarrow; read back one day with a filter; list the directory tree.
6. With DuckDB, compute revenue per event per day directly from the partitioned dataset.
7. With DuckDB, convert the CSV to Parquet using `COPY`.
8. Show that `"01234"` loses its leading zero when read from CSV without a dtype, but not from Parquet.
9. Save 10,000 normalised 384-d float32 embeddings to `.npy` and to Parquet (list column); reload both and verify they are equal.
10. Create a JSONL file of chat examples (`{"messages": [...]}`); validate each line is valid JSON with the expected keys; count tokens approximately (`len(text)/4`).

## Part C: Debug these
1. A daily job writes `lake/events/day=.../part-0.parquet`; rerunning a day doubles the counts. Why and how to fix?
2. A query on `read_parquet('lake/**/*.parquet')` filtering `day = '2025-03-14'` reads every file. Why?
3. After partitioning by `user_id`, the lake has 3 million files and queries are slow. Fix?
4. Timestamps read from Parquet are shifted by 5:30 hours. What happened?
5. `pd.read_csv` on a 20 GB file runs out of memory. Give three alternatives.
6. A colleague shares training data as `data.pkl`. What are the risks and the alternative?

## Part D: Design
Design the storage layout for a RAG platform: uploaded documents, parsed text, chunks, embeddings, evaluation sets, LLM call logs. For each: format, location, partitioning, retention, who can access, how it is versioned.

## Part E: Quick quiz
1. Default compression of `pandas.to_parquet` (pyarrow engine)?
2. DuckDB function to read newline-delimited JSON?
3. What does `hive_partitioning=true` do?
4. Which format is used for safe model weights?
5. 1 million rows x 768 float32: size?
