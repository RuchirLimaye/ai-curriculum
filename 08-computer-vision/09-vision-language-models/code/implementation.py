def col_pali_maxsim(query_vecs: list[list[float]], doc_vecs: list[list[float]]) -> float:
    if not query_vecs or not doc_vecs:
        return 0.0
    total = 0.0
    for q in query_vecs:
        total += max(sum(a * b for a, b in zip(q, d)) for d in doc_vecs)
    return total
