from .fundamentals import q_learning_update
from .implementation import ppo_clipped_surrogate
if __name__ == "__main__":
    print({"q_upd": q_learning_update(0.0, 1.0, 2.0, 0.5, 0.9), "ppo": ppo_clipped_surrogate(1.5, 2.0, 0.2)})
