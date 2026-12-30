from .fundamentals import is_collision_2d
def check_path_collision_free(path: list[tuple[float, float]], obstacles: list[tuple[float, float, float]], robot_radius: float = 0.0) -> bool:
    return not any(is_collision_2d(p, obstacles, robot_radius) for p in path)
