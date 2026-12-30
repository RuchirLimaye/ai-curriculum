from .fundamentals import kfold_indices
from .implementation import cross_validate_mean
if __name__ == "__main__":
    print({"folds": len(kfold_indices(10, 5)), "cv_mse": cross_validate_mean([1.0, 2.0, 3.0, 4.0, 5.0, 6.0], 3)})
