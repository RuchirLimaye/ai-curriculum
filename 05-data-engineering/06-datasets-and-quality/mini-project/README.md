# DMP6 - dsquality: A Dataset Validation, Deduplication and Split Pipeline

**Module:** 02-data / 06 Datasets and quality | **Needs:** Python 3.10+, `pydantic scikit-learn pytest` (`pip install -r requirements.txt`)

## Goal
Create trustworthy, versioned data for fine-tuning and evaluation. The pipeline validates JSONL against typed schemas, reports rejects, detects exact duplicates and conflicting labels, assigns deterministic **group-aware** splits, verifies no group crosses train/test, checks dev-eval overlap, writes `train/validation/test.jsonl`, and generates quality stats plus a manifest.

## Files
| File | Purpose |
|---|---|
| `dsquality.py` | Example/eval schemas, JSONL validation, exact and near duplicate detection, stable group splits, split isolation, quality report, slice distributions, PSI |
| `pipeline.py` | validate -> dedupe -> group split -> leakage check -> atomic processed dataset, reject file, manifest, quality report |
| `make_raw.py` | generates a raw file with exact duplicates, invalid JSON, empty text and invalid labels |
| `raw.jsonl` | generated raw examples (run `make_raw.py`) |
| `eval_v1.csv` | small illustrative HR-policy RAG eval set; fictional, not policy advice |
| `sources.jsonl` | fictional source manifest |
| `dataset-card.md` | purpose, composition, limitations, privacy and changelog |
| `tests/test_dsquality.py` | 10 tests |
| `../../solutions_code.py` | worksheet reference implementation for metrics/splitting/validation |

## Run
```bash
cd mini-project
pip install -r requirements.txt
python make_raw.py
python pipeline.py --raw raw.jsonl --out processed --eval eval_v1.csv
pytest
```
The pipeline reports validation rejects and exact duplicates, then writes:
```
processed/
  train.jsonl
  validation.jsonl
  test.jsonl
  rejects.jsonl
  manifest.json
  quality.json
  eval_overlap.txt    # only if eval overlap is found
```
The checked-in eval fixture does not overlap the generated training text, so the example exits 0. If overlap is found the pipeline writes the report and exits non-zero. `pipeline.py` writes to a staging directory and swaps it into place only after all outputs are complete.

## How it works

```mermaid
flowchart LR
    RAW[raw.jsonl] --> V[validate each line with Pydantic]
    V -->|invalid| REJ[rejects.jsonl + line/reason]
    V -->|valid| D[normalise + SHA-256 exact dedup]
    D -->|conflicting labels| REVIEW[duplicate report for adjudication]
    D --> S[hash group id + salt -> stable train/validation/test]
    S --> G{same group in >1 split?}
    G -->|yes| STOP[fail: leakage]
    G -->|no| E[check exact train/eval overlap]
    E --> W[write staging split files + manifest + quality]
    W --> SWAP[atomic output directory swap]
```

### Validation and reject handling
`Example` uses Pydantic fields: non-empty `id`, `text`, `label`, `group`; optional split must be one of train/validation/test. `validate_jsonl` handles each line independently; malformed JSON or schema errors become `{line, error}` records. Duplicate ids are also errors. The valid rows remain in memory; for larger corpora, stream them to Parquet in batches.

### Exact and near deduplication
- Exact: lowercase, collapse whitespace, remove punctuation, SHA-256; keep the first and record duplicate id + whether the label conflicts. **Conflicting labels need adjudication**, never silently choose one.
- Near: word n-gram shingles + Jaccard. This pairwise implementation is $O(n^2)$ and for education only; use MinHash+LSH (`datasketch`) at scale. False positives are possible: review candidates before dropping.

### Deterministic group split
`split_for_group(group, salt)` hashes a stable entity id. All rows from one document/user/session share a split; adding rows later does not reshuffle earlier assignments. Change the salt only for an intentional new dataset version. The 80/10/10 ratios are approximate because groups have different sizes and hashing is not stratified; `StratifiedGroupKFold` or a group-aware optimiser is needed for exact class balance.

### Leakage checks and reporting
`validate_split_isolation` asserts no group spans splits. The pipeline compares normalised eval questions against train text (basic exact overlap check; a production system should include near-duplicate overlap). `quality.json` includes row count, label/split distributions, group count, text lengths, empty text, duplicate ids and synthetic count. `manifest.json` binds outputs to the source file's SHA-256 and records counts. A real manifest should additionally record code SHA, package versions, cleaning rules and split salt.

### Synthetic HR example
The fixture is clearly fictional and only demonstrates schema/slices. It is intentionally not suitable for real HR policy use or model benchmarking. The dataset card explains limits and intended use.

## Tasks
Core:
1. Run the pipeline, inspect every output; deliberately add a malformed line and verify the reject report.
2. Add a second row with the same normalised text but a conflicting label; confirm the conflict is reported and decide an adjudication policy.
3. Add a time-based split for rows with `created_at`; train on earlier dates and test on later dates.
4. Extend `quality_report` with per-country/language label counts and minimum-slice warnings.

Extensions (pick 2):
- MinHash LSH via `datasketch` for scalable near-duplicate candidates.
- Compute Cohen's kappa from `annotator_a` / `annotator_b` columns; warn below 0.6.
- Near-duplicate contamination detection between train and eval using TF-IDF or embeddings.
- Emit a Markdown dataset card from the manifest and schema automatically.
- Create a DVC pipeline tracking raw, cleaned splits and manifest; try a new version and compare.
- Add image dataset validation: decode every file, dimensions/channels, corrupt-image reject list, class counts.
- Add a PII scan and a licensed-source column; fail if source/licence is absent.

## Acceptance checklist
- [ ] 10 tests pass and each new rule has a test
- [ ] No group crosses splits; split assignment is stable across reruns
- [ ] Every invalid row/reject is accounted for; nothing is silently dropped
- [ ] Manifest has a source hash, counts, split and label distributions
- [ ] Dataset card states intended use, licence, privacy, known limitations

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: dsquality` | Run from `mini-project`; `pytest.ini` adds the current directory to the import path |
| Group split is not exactly 80/10/10 | Expected: groups, not rows, are assigned atomically; inspect group sizes and label distribution |
| Eval overlap despite different wording | Current check is exact normalised text only; add near-duplicate check for production |
| Pipeline output has changed | Check source SHA and split salt; versions are intentionally immutable |
| Pydantic error on a row | Inspect `rejects.jsonl`; fix source or schema deliberately; do not silently coerce labels |
