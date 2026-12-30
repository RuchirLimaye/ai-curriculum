from .fundamentals import ctc_greedy_decode
from .implementation import word_error_rate
if __name__ == "__main__":
    print({"ctc": "".join(ctc_greedy_decode(["c", "c", "<blk>", "a", "t", "t"])), "wer": round(word_error_rate(["the", "cat", "sat"], ["a", "cat"]), 4)})
