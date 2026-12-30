from .implementation import BM25Index
if __name__ == "__main__":
    idx = BM25Index([["cat", "sat"], ["rag", "bm25", "retrieval"], ["dog", "ran"]])
    print({"bm25_scores": [round(s, 4) for s in idx.score(["bm25", "retrieval"])]})
