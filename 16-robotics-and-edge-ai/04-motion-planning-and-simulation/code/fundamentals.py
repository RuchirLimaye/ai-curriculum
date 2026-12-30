import math
def is_collision_2d(pt: tuple[float, float], obstacles: list[tuple[float, float, float]], robot_radius: float = 0.0) -> bool:
    for ox, oy, r in obstacles:
        if math.hypot(pt[0] - ox, pt[1] - oy) <= (r + robot_radius):
            return True
    return False
