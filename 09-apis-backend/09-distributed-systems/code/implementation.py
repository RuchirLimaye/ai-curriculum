class SagaOrchestrator:
    def __init__(self) -> None:
        self.log: list[str] = []

    def run(self, steps: list[tuple[callable, callable]]) -> bool:
        completed = []
        for action, compensate in steps:
            try:
                action()
                completed.append(compensate)
            except Exception:
                for comp in reversed(completed):
                    comp()
                return False
        return True
