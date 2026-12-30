# 01 - Information Retrieval — Notes

## 1. Problem Statement
Retrieve relevant documents from large corpora with high recall and precision using sparse (BM25), dense (ANN), and reranking methods.

## 2. Prerequisites
[05-data-engineering/05-document-processing](../../05-data-engineering/05-document-processing/notes.md)

## 3. Intuitive Explanation
Inverted indexes map terms to posting lists for sub-millisecond sparse lookup. BM25 improves TF-IDF with term-frequency saturation and document-length normalization. Cross-encoders rerank top-$K$ candidates jointly.

## 4. Formal Definition
- **BM25:** $\text{score}(D, Q) = \sum_{t \in Q} \text{IDF}(t) \cdot \frac{f(t, D)(k_1 + 1)}{f(t, D) + k_1(1 - b + b \cdot |D|/\text{avgdl})}$.
- **MRR:** $\frac{1}{|Q|}\sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i}$.
- **nDCG@k:** $\text{DCG}@k / \text{IDCG}@k$ where $\text{DCG}@k = \sum_{i=1}^k \frac{2^{\text{rel}_i}-1}{\log_2(i+1)}$.

## 5. Mathematical Derivation
As term frequency $f(t, D) \to \infty$, $\frac{f(k_1+1)}{f + k_1(\dots)} \to k_1 + 1$, bounding the impact of keyword stuffing.

### Detailed Mechanics
1. **Inverted Index:** Maps each term $t$ to a posting list `[(doc_id, tf), ...]`, evaluating queries in time proportional to posting-list length rather than corpus size.
2. **Late Interaction (ColBERT):** Stores token-level embeddings and computes MaxSim—bridging bi-encoder speed and cross-encoder accuracy.

## 6. Worked Examples
For a corpus of $N=3$ docs, `idf("rag") = log((3 - 1 + 0.5)/(1 + 0.5) + 1) = log(2.667) = 0.9808`.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Hybrid search in RAG, e-commerce search, code search, two-stage retrieval + cross-encoder reranking.

## 9. Limitations & Failure Modes
Lexical BM25 misses synonyms ("car" vs "automobile"); dense embeddings miss exact part numbers/acronyms.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Robertson & Zaragoza (2009), *The Probabilistic Relevance Framework: BM25 and Beyond*; Manning et al., *Introduction to Information Retrieval*.
