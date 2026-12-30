from .fundamentals import backoff_cap
from .implementation import SagaOrchestrator
if __name__ == "__main__":
    print({"cap_at_3": backoff_cap(3), "saga_ok": SagaOrchestrator().run([(lambda: None, lambda: None)])})
