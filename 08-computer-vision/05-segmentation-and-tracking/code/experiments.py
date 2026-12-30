from .fundamentals import kalman_1d_step
from .implementation import greedy_match
if __name__ == "__main__":
    print({"kalman": kalman_1d_step(10.0, 2.0, 1.0, 12.4), "match": greedy_match([[0.1, 0.9], [0.8, 0.2]])})
