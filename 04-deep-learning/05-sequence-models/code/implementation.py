from .fundamentals import rnn_step_1d
def rnn_forward_1d(xs: list[float], w_xh: float, w_hh: float) -> list[float]:
    h = 0.0
    hs = []
    for x in xs:
        h = rnn_step_1d(x, h, w_xh, w_hh)
        hs.append(h)
    return hs
