from .fundamentals import train_val_test_split
from .implementation import majority_baseline
if __name__ == "__main__":
    tr, va, te = train_val_test_split(list(range(100)))
    print({"splits": (len(tr), len(va), len(te)), "baseline": majority_baseline([0, 0, 1, 0])})
