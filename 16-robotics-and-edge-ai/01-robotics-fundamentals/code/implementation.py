import math
def se2_transform(x: float, y: float, theta: float) -> list[list[float]]:
    c, s = math.cos(theta), math.sin(theta)
    return [[c, -s, x], [s, c, y], [0.0, 0.0, 1.0]]
