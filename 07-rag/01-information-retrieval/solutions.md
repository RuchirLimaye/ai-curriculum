# 01 - Information Retrieval — Solutions

1. BM25 excels at exact IDs, acronyms, and rare proper nouns where dense embeddings blur.
2. Bi-encoders embed query and doc separately (fast ANN); cross-encoders concatenate `[CLS] q [SEP] d` for full cross-attention (accurate, slow, used for top-K reranking).
