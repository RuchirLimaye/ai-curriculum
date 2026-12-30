def backproject_rgbd(u: float, v: float, depth_m: float, fx: float, fy: float, cx: float, cy: float) -> tuple[float, float, float]:
    if depth_m <= 0:
        raise ValueError("Depth must be positive")
    return ((u - cx) * depth_m / fx, (v - cy) * depth_m / fy, depth_m)
