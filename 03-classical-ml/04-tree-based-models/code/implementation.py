from .fundamentals import gini_impurity
def best_stump_split(xs: list[float], ys: list[int]) -> tuple[float, float]:
    best_gain, best_thresh = -1.0, 0.0
    parent_g = gini_impurity(ys)
    n = len(xs)
    for thresh in sorted(set(xs)):
        left = [y for x, y in zip(xs, ys) if x <= thresh]
        right = [y for x, y in zip(xs, ys) if x > thresh]
        if not left or not right:
            continue
        gain = parent_g - (len(left)/n)*gini_impurity(left) - (len(right)/n)*gini_impurity(right)
        if gain > best_gain:
            best_gain, best_thresh = gain, thresh
    return best_thresh, best_gain
