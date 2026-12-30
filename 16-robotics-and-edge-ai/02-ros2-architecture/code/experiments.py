from .fundamentals import qos_compatible
from .implementation import LifecycleNode
if __name__ == "__main__":
    n = LifecycleNode(); n.configure(); n.activate()
    print({"be_to_rel_ok": qos_compatible("BEST_EFFORT", "RELIABLE"), "node_state": n.state})
