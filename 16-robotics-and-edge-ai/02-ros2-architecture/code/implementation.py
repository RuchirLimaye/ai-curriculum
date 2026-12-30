class LifecycleNode:
    def __init__(self) -> None:
        self.state = "unconfigured"
    def configure(self) -> None:
        if self.state != "unconfigured": raise RuntimeError("Invalid transition")
        self.state = "inactive"
    def activate(self) -> None:
        if self.state != "inactive": raise RuntimeError("Invalid transition")
        self.state = "active"
