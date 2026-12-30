def qos_compatible(pub_reliability: str, sub_reliability: str) -> bool:
    if pub_reliability not in ("RELIABLE", "BEST_EFFORT") or sub_reliability not in ("RELIABLE", "BEST_EFFORT"):
        raise ValueError("Invalid QoS reliability")
    if sub_reliability == "RELIABLE" and pub_reliability == "BEST_EFFORT":
        return False
    return True
