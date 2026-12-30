import math
def rnn_step_1d(x: float, h_prev: float, w_xh: float, w_hh: float, b: float = 0.0) -> float:
    return math.tanh(w_xh * x + w_hh * h_prev + b)
