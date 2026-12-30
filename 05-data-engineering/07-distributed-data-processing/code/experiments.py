from .implementation import detect_skew
if __name__ == "__main__":
    print({"skew_check": detect_skew(["hot"]*20 + ["a","b","c","d"], 4)})
