# 06 - Datasets and Data Quality: Solutions

Parts B and C are asserted in [solutions_code.py](solutions_code.py) (`python solutions_code.py`, needs pydantic and scikit-learn).

## Part A
1. It is the regression gate for every prompt, model, retrieval or code change; production feedback can be sparse/late, and without a stable eval you cannot tell improvement from regression.
2. Validity (schema/ranges), completeness (null rate), uniqueness (duplicate keys/text), consistency (canonical labels/units), accuracy (audited sample), timeliness (max timestamp age), representativeness (slice counts), label quality (agreement).
3. You get a complete reject report, can fix many issues in one iteration, and can measure reject rates by type; failing on the first invalid row hides the rest of the quality picture.
4. Label ambiguity, annotation error, or two semantically different examples collapsed by over-aggressive normalisation. Inspect/adjudicate; do not silently keep whichever came first.
5. MinHash is a compact signature whose expected fraction of matching hash positions equals Jaccard similarity. LSH bands the signature so similar docs are likely to share a bucket (candidate pairs); exact Jaccard then verifies them.
6. A duplicate in train and test lets the model memorise the content and be evaluated on something it has already seen, inflating scores.
7. Random: i.i.d. samples. Stratified: preserve rare class proportions. Grouped: all samples from a user/patient/document stay together. Temporal: train on past, test on future (production/forecasting).
8. The same entity always maps to the same split when data grows; old metrics remain comparable and new rows do not reshuffle the existing set. Hash a stable group id with a version salt.
9. Kappa measures agreement beyond chance (adjusted by expected agreement from each annotator's label prevalence). Raw percent agreement can look high just because one class dominates.
10. Label definitions, positive/negative examples, edge cases, decision tree, "unsure" policy, and consistent format; test on a pilot and adjudicate disagreements.
11. Only after comparing against expert labels on a representative, held-out sample, measuring error and slice-level biases; use human review for uncertain/high-impact cases.
12. Training: class weights, careful resampling, augmentation, collect more minority examples, tune threshold. Evaluation: stratify or report per-slice metrics; don't artificially balance the test set unless reporting a separate balanced metric.
13. Stable id, question, reference answer or rubric, relevant doc/chunk ids, tags/slices (language, difficulty, unanswerable, multi-hop/table), source and version.
14. Dev eval is repeatedly used to tune prompts/models and can be overfit; held-out test is used rarely for an unbiased final comparison.
15. Valid message roles/order, no empty content, within token limit, consistent formatting/style, PII/secrets removed, deduplicated, no eval overlap, diverse coverage, licensing/source recorded.
16. Risks: hallucinated facts, low diversity, inherited biases, overfitting to generator style, eval contamination, licence terms, model collapse. Controls: expert review, critic model, dedupe, diversity checks, mark synthetic, exclude from held-out test without review.
17. Dataset version/hash and split IDs, code/git SHA, preprocessing/label rules, model and hyperparameters, random seeds, environment/dependency versions, evaluation set version.
18. Purpose/intended use, sources and time period, schema/labels, collection and annotation, agreement/QA, sizes and splits, distributions, cleaning/dedup, limitations/biases, PII/privacy, licence, maintainers, version/changelog.
19. Licence/terms permit the intended use and commercial training; privacy legal basis/consent, data minimisation and retention; PII and sensitive categories; rights to delete; source restrictions; tenant isolation; applicable GDPR/DPDP/HIPAA rules.
20. Population Stability Index compares expected/reference vs actual proportions across bins: $\sum(a-e)\ln(a/e)$. Rule of thumb: <0.1 stable, 0.1-0.25 moderate, >0.25 major shift (monitor and investigate, not an automatic proof of failure).

## Part B
1. Observed agreement $p_o=(40+35)/100=0.75$. Annotator A says yes 55%, B 50%, so $p_e=0.55\cdot0.50+0.45\cdot0.50=0.50$. $\kappa=(0.75-0.50)/(1-0.50)=0.50$ (moderate).
2. $P=1-(1-s^5)^{20}$: at $s=0.8$, 0.9996 (~100%); $s=0.5$, 0.470; $s=0.3$, 0.0475.
3. $0.1715$: moderate shift by the common rule of thumb (0.1-0.25); investigate why English fell 20 points and Hindi rose 15 points, especially if this is a real production mix.
4. 3-gram sets: A = {the cat sat, cat sat on, sat on the, on the mat}; B = {the cat sat, cat sat on, sat on a, on a mat}; intersection 2, union 6, Jaccard $=2/6=0.333$.
5. Standard error $\sqrt{0.82(1-0.82)/400}=0.0192$; 95% margin $1.96\cdot0.0192=0.0376$. Interval approximately **78.2% to 85.8%** (normal approximation; Wilson interval is better near 0/1).

## Part C notes
- C1: `validate_jsonl` returns valid rows and `(line_number, error)` for each invalid JSON/schema row.
- C2: the code canonicalises whitespace/case, hashes the text, groups by hash and flags groups with multiple labels.
- C3: the reference implements the affine-permutation MinHash family modulo a large prime; with 256 hashes, estimate is within 0.08 of exact Jaccard on the sample. Production: use `datasketch.MinHash` + `MinHashLSH`.
- C4: deterministic hash of `(salt, group_id)` -> bucket; group never spans splits. This is not exact **stratification**; use `StratifiedGroupKFold` for CV or optimise a group assignment against target class proportions for one holdout.
- C5: compute observed agreement and chance agreement from each label marginal; matches scikit-learn.
- C6: add a small epsilon for zero-count categories to avoid `log(0)`; interpret alongside counts and confidence intervals.
- C7: checks roles and order (system first, user starts, roles alternate, assistant ends), non-empty content, length limit.

## Part D
- Item schema: `id, question, reference_answer, rubric, relevant_doc_ids, country, language, policy_version, category, difficulty, unanswerable, source, author, created_at`.
- Sources: real anonymised support queries and search logs; SME-written cases for rare/high-risk questions; synthetic question generation from each policy section, then expert review.
- Slices: all 5 countries x 3 languages, policy topics (leave, payroll, benefits, conduct), unanswerable/out-of-scope, multi-hop, tables, effective-date/version questions, prompt-injection attempts.
- Size: start with ~200-500, ensure minimum examples per critical slice (e.g. 20), expand as failures arrive. Keep frozen `dev-v1` and `test-v1`; new data goes in `v2` after review.
- Labelling: two HR SMEs for a pilot and hard questions, rubric-based answer correctness + citation relevance, measure kappa, adjudicate. Use an LLM judge only after calibration against the SMEs.
- Versioning: JSONL/Parquet in a DVC/HF Hub repo, stable ids, dataset card, hash and split file. Do not mix quarterly policy versions; questions cite the applicable version.
- Leakage: do not use test questions as prompts/examples or in the indexed eval corpus; dedupe paraphrases across splits; keep a held-out test set; evaluate on the relevant policy snapshot.
- Production flywheel: sample thumbs-down/escalations, remove PII, SME label root cause, add to next dev set; test split frozen.

## Part E
1. $\kappa=(p_o-p_e)/(1-p_e)$.
2. Temporal split (train earlier months, validate on a later period, test on the most recent period); group by customer if repeated customers could leak.
3. `cleanlab`.
4. DVC (also lakeFS, Delta/Iceberg, HF Hub).
5. PSI > 0.25.
