from .fundamentals import kfold_indices
def cross_validate_mean(xs: list[float], k: int) -> float:
    folds = kfold_indices(len(xs), k)
    errs = []
    for tr, va in folds:
        pred = sum(xs[i] for i in tr) / len(tr)
        errs.append(sum((xs[i] - pred) ** 2 for i in va) / len(va))
    return sum(errs) / len(errs)
