# Dataset Card: HR Policy Assistant Example Evaluation Set

**Version:** eval-v1 | **Status:** illustrative teaching fixture; not real HR advice | **Last updated:** 2026-12-01

## Purpose and intended use
A tiny example of a versioned golden evaluation set for a RAG assistant answering employee HR-policy questions. Used in the DMP6 code to demonstrate schema validation, slice analysis, leakage checks and report generation. **Not suitable for model benchmarking or real employment decisions.**

## Composition
- `eval_v1.csv`: 8 fictional questions across India/UK, English, leave/security topics, difficulty levels, answerable/unanswerable/adversarial cases.
- `sources.jsonl`: 2 fictional source records with URI, country, policy version, parser version and ACL group.
- Values and policy answers are synthetic examples only.

## Collection and annotation
Handwritten illustrative entries plus one `synthetic-reviewed` row and one `redteam` row. In a real project, SMEs define a rubric, double-label a pilot, measure agreement (Cohen's kappa), adjudicate disagreements, and approve additions.

## Schema
Each eval row has: stable `id`, `question`, `reference_answer`, `relevant_doc_ids`, country, language, category, difficulty, `unanswerable`, source.

## Splits
The fixture is a single illustrative evaluation slice. A real benchmark must separate a development set (iterated on) from a frozen, held-out test set; group near-duplicate questions and source versions to avoid leakage.

## Limitations and risks
Tiny and unrepresentative; only English; only two fictional countries/sources; labels are not expert-validated; no actual employee data. Do not use this fixture to infer legal policy or compare models.

## Privacy and licensing
Contains no personal data. Created for this educational workspace. Replace with appropriately licensed, anonymised and approved data for real use.

## Changelog
- v1: initial 8-row teaching fixture.
