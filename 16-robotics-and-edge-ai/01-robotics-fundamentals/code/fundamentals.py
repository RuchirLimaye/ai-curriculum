import math
def forward_kinematics_2link(l1: float, l2: float, theta1: float, theta2: float) -> tuple[float, float]:
    if l1 <= 0 or l2 <= 0:
        raise ValueError("Link lengths must be positive")
    x = l1 * math.cos(theta1) + l2 * math.cos(theta1 + theta2)
    y = l1 * math.sin(theta1) + l2 * math.sin(theta1 + theta2)
    return x, y
