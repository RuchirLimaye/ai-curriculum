from .implementation import best_stump_split
if __name__ == "__main__":
    print({"best_thresh_and_gain": best_stump_split([1.0, 2.0, 5.0, 6.0], [0, 0, 1, 1])})
