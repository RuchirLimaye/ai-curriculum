from .fundamentals import dice_from_counts
from .implementation import average_precision_11pt
if __name__ == "__main__":
    print({"dice": dice_from_counts(4,1,1), "ap11": average_precision_11pt([1.0, 0.8, 0.6], [0.2, 0.6, 1.0])})
