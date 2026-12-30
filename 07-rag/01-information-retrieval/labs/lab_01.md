# Lab 01 — Information Retrieval: BM25 Inverted Index & Saturation Experiment

## Objectives
1. Build a `BM25Index` over a multi-document corpus with duplicate and empty-document edge cases.
2. Verify that repeating a query keyword 10x in a long document saturates via $k_1$ rather than scaling score $10\times$.

## Steps
1. Run `python3 -m unittest discover -s tests`.
2. Run `python3 -m code.experiments` and inspect BM25 scores across the 3-document corpus.
