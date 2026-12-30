import math
def bm25_idf(n_docs: int, doc_freq: int) -> float:
    if n_docs <= 0 or doc_freq < 0 or doc_freq > n_docs:
        raise ValueError("Invalid document frequencies")
    return math.log((n_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1.0)
