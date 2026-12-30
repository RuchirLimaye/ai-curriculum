# 06 - Datasets and Data Quality: Worksheet

Reference code: `solutions_code.py` (numpy, scikit-learn).

## Part A: Concepts
1. Why is the evaluation set the most valuable dataset for an LLM application?
2. Name six data quality dimensions with one check each.
3. Why collect all validation errors instead of stopping at the first?
4. What does a duplicate with conflicting labels tell you?
5. Explain MinHash and LSH in your own words.
6. Why must deduplication be done across splits?
7. Random vs stratified vs grouped vs temporal split: give a use case for each.
8. Why use hash-based split assignment for growing datasets?
9. What is Cohen's kappa and why not just percent agreement?
10. What makes good annotation guidelines?
11. When can you trust LLM pre-labels?
12. How do you handle class imbalance in training and in evaluation?
13. What should a RAG eval item contain?
14. Why keep separate dev and test eval sets?
15. List five checks for an SFT dataset.
16. Risks of synthetic data and three controls.
17. What must be recorded to reproduce a model's results?
18. What goes in a dataset card?
19. What licensing and privacy questions must you answer before training on a dataset?
20. What is PSI and how do you interpret it?

## Part B: Calculations
1. Two annotators label 100 items as yes/no. Both yes: 40, both no: 35, A yes/B no: 15, A no/B yes: 10. Compute percent agreement and Cohen's kappa.
2. MinHash LSH with b = 20 bands of r = 5 rows: probability that pairs with Jaccard 0.8, 0.5 and 0.3 become candidates.
3. Reference distribution of query languages: en 70%, hi 20%, other 10%. This week: en 50%, hi 35%, other 15%. Compute PSI. Is it a significant shift?
4. Jaccard similarity of 3-gram word shingles for "the cat sat on the mat" vs "the cat sat on a mat".
5. A test set of 400 items gives 82% accuracy. Approximate 95% confidence interval?

## Part C: Coding
1. Validate a JSONL file of `{id, text, label, group}` rows with pydantic; output valid rows and a list of `(line, error)`.
2. Find exact duplicates (normalised text) and duplicates with conflicting labels.
3. Implement MinHash signatures (with `k` random hash functions) and estimate Jaccard; compare with exact Jaccard.
4. Implement a group-aware stratified split by hashing group ids, then check no group appears in two splits.
5. Compute Cohen's kappa from two label lists and compare with `sklearn.metrics.cohen_kappa_score`.
6. Compute PSI between two categorical distributions.
7. Write a function that checks an SFT JSONL record (roles, order, non-empty content, max length).

## Part D: Debug these
1. A sentiment model scores 97% on test but 75% in production.
2. Annotators' kappa is 0.35.
3. After adding 10k synthetic examples, test accuracy rises sharply but user satisfaction does not.
4. A teammate re-split the data randomly for a new experiment and compares the result with last month's model.
5. A RAG eval reports 95% recall@5 but users complain answers are missing information.

## Part E: Design
Design the evaluation dataset for an internal HR policy assistant (5 countries, 3 languages, policies updated quarterly): item schema, sources of questions, slices, size, labelling process, versioning, how new production failures enter the set, and how you avoid leakage.

## Part F: Quick quiz
1. Formula for kappa?
2. Which split for a churn model with monthly snapshots?
3. Library for confident learning?
4. Tool that versions data with Git pointers?
5. What PSI value suggests a large shift?
