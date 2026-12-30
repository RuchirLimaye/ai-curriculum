"""Reference solution."""
import math
def step_robot_sim(path: list[tuple[float, float]], obstacles: list[tuple[float, float, float]], robot_radius: float, cycle_ms: float, period_ms: float) -> dict:
    collision = any(math.hypot(px - ox, py - oy) <= (r + robot_radius) for px, py in path for ox, oy, r in obstacles)
    return {"collision_free": not collision, "deadline_met": cycle_ms <= period_ms}
