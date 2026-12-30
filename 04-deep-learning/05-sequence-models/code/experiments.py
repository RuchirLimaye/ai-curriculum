from .implementation import rnn_forward_1d
if __name__ == "__main__":
    print({"hs": rnn_forward_1d([1.0, 0.0, 0.0, 0.0], 0.5, 0.5)})
