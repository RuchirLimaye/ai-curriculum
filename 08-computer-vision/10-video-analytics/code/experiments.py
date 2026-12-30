from .fundamentals import frame_budget_ms
from .implementation import temporal_hysteresis
if __name__ == "__main__":
    print({"budget_ms": frame_budget_ms(25.0, 4), "alert": temporal_hysteresis([False, True, True, False, True], 5, 3)})
