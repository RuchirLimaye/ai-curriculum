# 06 - Datasets and Data Quality: Cheatsheet

## Quality dimensions -> checks
| Dimension | Check |
|---|---|
| validity | schema, enums, regex, ranges |
| completeness | null rate per field |
| uniqueness | duplicate ids / texts, near-dup rate |
| consistency | canonical labels, units, casing |
| accuracy | audited sample error rate |
| freshness | max timestamp age |
| coverage | counts per slice vs production |
| label quality | kappa, audit, confident-learning flags |

## Splits
| Data | Split |
|---|---|
| i.i.d. | random (seeded) |
| imbalanced | stratified |
| several rows per entity | grouped (GroupKFold / hash(group)) |
| time-dependent | temporal (past -> future) |
| growing dataset | `int(sha256(group)[:8], 16) % 100 < 80 -> train` |
Dedupe within and **across** splits. Save split ids.

## Agreement
$\kappa=\frac{p_o-p_e}{1-p_e}$ ; <0.4 poor, 0.4-0.6 moderate, 0.6-0.8 substantial, >0.8 strong. `sklearn.metrics.cohen_kappa_score(a, b)`.

## Dedup
exact: sha256(normalised text) | near: 5-gram shingles + Jaccard >= 0.8 | scale: MinHash (k=128) + LSH (b bands x r rows), candidate prob $1-(1-s^r)^b$ | paraphrase: embedding cosine.

## Drift
PSI $=\sum (a-e)\ln(a/e)$: <0.1 stable, 0.1-0.25 moderate, >0.25 major. KS test (numeric), chi-square (categorical).

## Formats
```jsonl
{"messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}]}          # SFT
{"prompt":"...","chosen":"...","rejected":"..."}                                              # DPO
{"id":"q1","question":"...","reference_answer":"...","relevant_doc_ids":["d7"],"tags":["table"]}   # RAG eval
```

## Validation code
```python
class Row(BaseModel): id: str; text: str = Field(min_length=1); label: Literal["a","b"]   # pydantic
errors = []; for i, line in enumerate(f, 1): try: Row.model_validate_json(line) except ValidationError as e: errors.append((i, e.errors()))
pandera: schema.validate(df, lazy=True)    great_expectations: expect_column_values_to_not_be_null(...)
```

## Eval set recipe
50-200 real questions -> label relevant docs + reference answers -> slices (unanswerable, multi-hop, tables, languages, adversarial) -> expert review -> freeze v1 -> add production failures in v2, v3...

## Synthetic data controls
human review sample, critic filter, dedupe vs real data, diversity metrics, `synthetic: true` flag, never auto-add to test sets.

## Versioning
DVC (`dvc add data/`, `dvc push`, `dvc repro`) | lakeFS branches | Delta/Iceberg time travel | HF Hub dataset repos | manifest of file hashes. Every result records the dataset version.

## Dataset card sections
purpose, sources, period, schema & labels, annotation & agreement, sizes & splits, distributions, cleaning & dedup, limitations & biases, PII, licence, maintainers, changelog.

## Red flags
eval score jumps suddenly (leakage?), duplicates with conflicting labels, test set used for tuning, unknown licence, PII in training data, no saved split ids, synthetic data in test set.
