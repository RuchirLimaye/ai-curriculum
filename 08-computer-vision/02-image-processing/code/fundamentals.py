def project_pinhole(X: float, Y: float, Z: float, fx: float, fy: float, cx: float, cy: float) -> tuple[float, float]:
    if Z <= 0:
        raise ValueError("Point must be in front of camera (Z > 0)")
    return (fx * (X / Z) + cx, fy * (Y / Z) + cy)
