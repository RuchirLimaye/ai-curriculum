# 06 - Datasets and Data Quality: Notes

Goal: build datasets you can trust for training, fine-tuning and evaluating ML/LLM/RAG systems: well-defined, validated, deduplicated, leak-free, labelled consistently, versioned, documented and legally usable.

## Contents
1. Datasets in AI engineering
2. Data quality dimensions
3. Schemas, contracts and validation
4. Cleaning and normalisation at dataset level
5. Deduplication and contamination
6. Splitting without leakage
7. Labelling and annotation
8. Class imbalance and sampling
9. Evaluation datasets for LLM and RAG systems
10. Fine-tuning datasets (SFT, preference)
11. Synthetic data
12. Versioning and reproducibility
13. Documentation: dataset cards and datasheets
14. Licensing, privacy and ethics
15. Monitoring data in production

---

## 1. Datasets in AI engineering

| Dataset | Content | Used for |
|---|---|---|
| Training / fine-tuning | inputs + targets (labels, responses) | SFT, classifiers, detectors |
| Preference | prompt + chosen + rejected responses | DPO / RLHF |
| **Golden evaluation set** | inputs + expected outputs or rubrics | regression tests, model/prompt selection |
| RAG evaluation set | question + relevant doc/chunk ids + reference answer | retrieval recall@k, faithfulness, correctness |
| Embedding/reranker training | query + positive + hard negatives | fine-tuning retrieval models |
| Vision datasets | images + boxes/masks/labels | detection, segmentation |
| Production logs | inputs, outputs, feedback | monitoring, mining new eval/training cases |

"Data-centric AI": improving data (coverage, label quality, deduplication) often beats changing models. For LLM apps, the **eval set is the most valuable asset** you own: it decides every change.

## 2. Data quality dimensions

| Dimension | Question | Example check |
|---|---|---|
| Validity | values have the right type/format/range? | schema validation, regex, enums |
| Completeness | required fields present? | null rates per field |
| Uniqueness | no duplicates? | key uniqueness, near-dup rate |
| Consistency | same thing represented the same way? | label spelling, units, casing |
| Accuracy | values match reality? | spot checks, cross-source comparison |
| Timeliness / freshness | recent enough? | max(updated_at) age |
| Representativeness / coverage | covers the real distribution and edge cases? | slice counts vs production traffic |
| Label quality | labels correct and consistent? | inter-annotator agreement, audit sample |
| Integrity / lineage | do we know where each row came from? | source ids, version, transform log |

## 3. Schemas, contracts and validation

- Define the schema explicitly (pydantic model / JSON Schema / Pandera DataFrameModel / Great Expectations suite) and validate **every** record at ingestion; collect errors with row numbers instead of failing on the first.
- Record-level checks (types, required fields, enums, lengths, regex), dataset-level checks (uniqueness, class balance, null rates, distribution bounds), cross-dataset checks (no overlap between train and eval).
```python
from pydantic import BaseModel, Field, field_validator
class Example(BaseModel):
    id: str
    text: str = Field(min_length=1, max_length=20_000)
    label: Literal["positive", "negative", "neutral"]
    source: str
    group: str            # e.g. user/document id used for grouped splits
```
```python
import pandera.pandas as pa
schema = pa.DataFrameSchema({"label": pa.Column(str, pa.Check.isin(LABELS)), "text": pa.Column(str, pa.Check.str_length(1, 20000))},
                            unique=["id"])
schema.validate(df, lazy=True)      # lazy -> report all failures
```
- A **data contract** is an agreement with the producer: schema, semantics, SLAs, and change process. Breaking changes are versioned.

## 4. Cleaning and normalisation at dataset level

- Text: Unicode normalisation, whitespace, encoding fixes, strip HTML, language filter, length bounds, remove boilerplate/templated rows.
- Labels: canonicalise spellings (`Positive`, `pos`, `POS` -> `positive`), map deprecated labels, remove impossible combinations.
- Remove or fix: empty rows, corrupted files (images that fail to decode), extreme outliers caused by errors (not real rare cases!).
- Keep a **cleaning report**: counts of rows changed/dropped by rule; never silently drop.

## 5. Deduplication and contamination

- **Exact duplicates**: hash of normalised text (+ label). Duplicates with **conflicting labels** reveal label noise: resolve or drop.
- **Near duplicates**: shingles + Jaccard; at scale **MinHash** (approximate Jaccard with k hash functions) + **LSH** banding (candidate pairs share at least one band). Embedding similarity catches paraphrases.
```mermaid
flowchart LR
    T[text] --> S[word n-gram shingles]
    S --> M[MinHash signature<br/>k minimum hash values]
    M --> B[split into b bands of r rows]
    B --> H[hash each band to buckets]
    H --> C[candidate pairs share a bucket]
    C --> V[verify with exact Jaccard]
```
Probability that two docs with Jaccard $s$ become candidates: $1-(1-s^r)^b$ (an S-curve; choose $b, r$ for your threshold).
- **Contamination / leakage between splits**: the same or nearly the same example in train and test inflates scores. Always dedupe **across** splits, not just within.
- **Benchmark contamination**: public eval sets may be in a model's pre-training data; prefer private, freshly written eval sets.

## 6. Splitting without leakage

| Split type | When | How |
|---|---|---|
| Random | i.i.d. examples | shuffle with a seed |
| Stratified | imbalanced classes | keep class proportions per split |
| **Grouped** | multiple rows per user/document/patient/session | all rows of a group in one split (GroupKFold) |
| **Temporal** | data changes over time, forecasting, production-like evaluation | train on past, test on future |
| Deterministic hash | datasets that grow over time | `split = hash(group_id) % 100 < 80 -> train`: stable assignment as data is added |
- Typical: 80/10/10 train/val/test; the test set is touched only for final reporting.
- Leakage sources: same entity in several splits, near-duplicates, features computed with future information, preprocessing fitted on all data, label information in inputs (IDs, file paths, timestamps), eval questions copied into RAG documents intentionally.
- Save split assignments (ids per split) as artefacts; never re-split randomly between experiments.

## 7. Labelling and annotation

```mermaid
flowchart LR
    G[Guidelines with examples<br/>and edge cases] --> P[Pilot: 2-3 annotators<br/>label same 100 items]
    P --> A[Measure agreement<br/>Cohen/Fleiss kappa]
    A -->|low| G
    A -->|ok| L[Scale labelling]
    L --> Q[QA: gold questions,<br/>overlap sample, audits]
    Q --> R[Adjudicate disagreements]
    R --> D[Versioned labelled dataset]
```
- **Guidelines** decide label quality: definitions, positive/negative examples, edge cases, "unsure" option.
- **Inter-annotator agreement**: Cohen's kappa (2 annotators), Fleiss' kappa (many), Krippendorff's alpha. $\kappa=\frac{p_o-p_e}{1-p_e}$, where $p_o$ is observed agreement and $p_e$ agreement expected by chance. Roughly: < 0.4 poor, 0.4-0.6 moderate, 0.6-0.8 substantial, > 0.8 strong.
- Tools: Label Studio, Argilla (LLM data, feedback), CVAT (vision), Prodigy, Labelbox, Scale.
- **LLM-assisted labelling**: pre-label with an LLM, humans correct; measure LLM-human agreement before trusting it; watch for systematic biases.
- **Active learning**: label the examples the model is least sure about.
- **Label noise detection**: train a model, inspect high-loss/confidently-wrong examples (confident learning, `cleanlab`).

## 8. Class imbalance and sampling

- Report the class distribution per split; use metrics robust to imbalance (PR-AUC, F1, per-class recall).
- Techniques: class weights, oversampling minority (careful: duplicates across splits!), undersampling majority, data augmentation, collecting more minority data, threshold tuning.
- **Eval sets should be stratified by important slices** (language, document type, customer segment, difficulty) so you can report per-slice performance.

## 9. Evaluation datasets for LLM and RAG systems

| Item | Content |
|---|---|
| `id` | stable identifier |
| `question` / input | realistic user phrasing (from logs when possible) |
| `reference_answer` or rubric | what a correct answer must contain |
| `relevant_doc_ids` / chunk ids | for retrieval metrics (recall@k, MRR) |
| `category` / slice tags | topic, difficulty, language, "unanswerable", "multi-hop", "table" |
| `metadata` | author, created_at, source, version |
Guidelines:
- Start with 50-200 high-quality items; grow with production failures (the "data flywheel").
- Cover: common questions, edge cases, unanswerable questions (the system must say "I don't know"), adversarial/prompt-injection attempts, multi-hop, numeric/table questions, multilingual.
- Keep a **frozen** version for comparisons; add new items in new versions.
- Separate dev eval (used while iterating) from held-out test eval (used rarely) to avoid overfitting prompts to the eval.
- Review with domain experts; measure judge-vs-human agreement when using LLM-as-judge.

## 10. Fine-tuning datasets (SFT, preference)

- **SFT (chat) format** (JSONL):
```json
{"messages": [{"role": "system", "content": "You are a support assistant."},
              {"role": "user", "content": "How do I reset my password?"},
              {"role": "assistant", "content": "Go to Settings > Security > Reset password..."}]}
```
- **Preference (DPO) format**: `{"prompt": ..., "chosen": ..., "rejected": ...}`.
- Quality > quantity: a few thousand excellent, diverse, consistent examples often beat 100k noisy ones.
- Checks: valid roles and order, assistant turns present, no empty content, token lengths within the context window, no PII/secrets, consistent style and format, no eval-set overlap, balanced task coverage.
- Keep a held-out validation split; measure on task evals and general-capability evals (catastrophic forgetting).

## 11. Synthetic data

- Uses: bootstrapping eval sets (generate questions from documents), augmenting rare classes, creating instruction data, paraphrases, hard negatives for retrievers.
- Methods: LLM generation from seed examples or documents (question generation for RAG), templated generation, back-translation, data augmentation (images: flips, crops, colour; text: paraphrase).
- Risks: low diversity, hallucinated "facts", inheriting model biases, too-easy items, licence terms of the generating model, model collapse when training on own outputs.
- Controls: human review of a sample, filtering with a critic model, dedupe against real data, diversity metrics (unique n-grams, embedding spread), mark `synthetic: true` in metadata, never mix synthetic items into the test set without review.

## 12. Versioning and reproducibility

| Tool | Approach |
|---|---|
| **DVC** | Git tracks small `.dvc` pointer files; data in remote storage (S3/GCS); pipelines (`dvc.yaml`) with cached stages |
| **lakeFS** | Git-like branches/commits over object storage |
| Delta/Iceberg | table versions and time travel |
| Hugging Face Hub (`datasets`) | versioned dataset repos with dataset cards |
| Manifest + content hashes | lightweight: list of files/rows with sha256 + overall dataset hash (mini-project) |
Rules: a dataset version is immutable; every model/eval result records the dataset version (hash); store split assignments; keep transformation code versioned with the data.

## 13. Documentation: dataset cards and datasheets

A **dataset card** ("Datasheets for Datasets", Hugging Face cards) records: purpose and intended use, sources and collection process, time period, schema and label definitions, annotation process and agreement, size and splits, class/slice distributions, cleaning and dedup steps, known limitations and biases, PII handling, licence and terms, maintainers and version history. Generate the statistical parts automatically (mini-project).

## 14. Licensing, privacy and ethics

- Know the **licence** of every source (CC-BY, CC-BY-NC, proprietary, website terms); some forbid commercial use or model training. Record licence per source in metadata.
- **Personal data**: legal basis/consent (GDPR, India DPDP Act), data minimisation, purpose limitation, retention limits, right to erasure (you must be able to find and remove a person's data from datasets and indexes).
- Remove/mask PII and secrets before sharing or training; restrict access to sensitive datasets; log access.
- **Bias and representativeness**: check slices (language, region, demographic proxies where lawful), document known gaps.
- Do not train on customer data without agreement; separate tenants' data.

## 15. Monitoring data in production

- Input drift: feature/embedding distributions, text length, language mix, topics (cluster new queries), new categories.
- Label/outcome drift: user feedback rates, escalation rates, accuracy on periodically labelled samples.
- Data pipeline health: volume, null rates, schema changes, freshness.
- Tools: Evidently, WhyLabs, Arize, NannyML, custom dashboards; statistical tests (PSI, KS test, chi-square).
- Population Stability Index: $\text{PSI}=\sum_i (a_i-e_i)\ln\frac{a_i}{e_i}$ over bins ($e$ expected/reference, $a$ actual proportions). Rule of thumb: < 0.1 stable, 0.1-0.25 moderate shift, > 0.25 large shift.
- Feed monitored failures back into eval and training sets (flywheel).


---

## Data-Centric AI, Label Noise & Active Learning
- **Label Noise & Inter-Annotator Agreement (IAA):** Measure agreement with Cohen's $\kappa$ (2 raters) or Fleiss' $\kappa$ ($>2$ raters). Use confident learning (high-loss / out-of-fold disagreement) to audit mislabeled examples before tuning model architecture.
- **Active Learning Loop:** Train baseline model -> score unlabeled pool -> query top-$K$ uncertain samples via **Least Confidence** ($1 - \max_c p_c$), **Margin Sampling** ($p_{(1)} - p_{(2)}$), or **Predictive Entropy** ($-\sum p_c \log p_c$) -> human-in-the-loop (HITL) labeling -> retrain.
