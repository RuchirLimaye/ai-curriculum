import math
def integrate_odometry(x: float, y: float, theta: float, v: float, omega: float, dt: float) -> tuple[float, float, float]:
    return (x + v * math.cos(theta) * dt, y + v * math.sin(theta) * dt, theta + omega * dt)
