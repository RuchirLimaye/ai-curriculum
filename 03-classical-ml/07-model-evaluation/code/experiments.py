from .fundamentals import brier_score
from .implementation import roc_auc_pairwise
if __name__ == "__main__":
    print({"auc": roc_auc_pairwise([0,0,1,1], [0.1,0.2,0.8,0.9]), "brier": brier_score([1,0], [0.9,0.1])})
