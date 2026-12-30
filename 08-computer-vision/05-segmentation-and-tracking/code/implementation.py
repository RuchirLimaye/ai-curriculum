def greedy_match(cost_matrix: list[list[float]], max_cost: float = 0.7) -> list[tuple[int, int]]:
    pairs = []
    for i, row in enumerate(cost_matrix):
        for j, c in enumerate(row):
            if c <= max_cost:
                pairs.append((c, i, j))
    pairs.sort()
    used_r, used_c, matches = set(), set(), []
    for _, i, j in pairs:
        if i not in used_r and j not in used_c:
            used_r.add(i); used_c.add(j)
            matches.append((i, j))
    return matches
