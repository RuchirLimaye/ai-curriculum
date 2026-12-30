from collections import Counter
from .fundamentals import bm25_idf

class BM25Index:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.n = len(docs)
        self.avgdl = (sum(len(d) for d in docs) / self.n) if self.n else 0.0
        self.tf = [Counter(d) for d in docs]
        self.df = Counter(term for d in docs for term in set(d))

    def score(self, query: list[str]) -> list[float]:
        if self.n == 0 or self.avgdl == 0.0:
            return [0.0] * self.n
        scores = [0.0] * self.n
        for term in query:
            if term not in self.df:
                continue
            idf = bm25_idf(self.n, self.df[term])
            for idx, d in enumerate(self.docs):
                f = self.tf[idx][term]
                if f == 0:
                    continue
                denom = f + self.k1 * (1.0 - self.b + self.b * (len(d) / self.avgdl))
                if denom > 0.0:
                    scores[idx] += idf * (f * (self.k1 + 1.0)) / denom
        return scores
