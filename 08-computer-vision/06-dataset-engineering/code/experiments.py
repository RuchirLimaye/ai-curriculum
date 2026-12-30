from .fundamentals import check_group_leakage
from .implementation import class_weights_inverse_freq
if __name__ == "__main__":
    print({"leak": check_group_leakage({"v1","v2"}, {"v2","v3"}), "weights": class_weights_inverse_freq({"ok":90, "defect":10})})
