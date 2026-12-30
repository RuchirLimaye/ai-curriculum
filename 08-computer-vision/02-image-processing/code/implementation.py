def apply_homography(H: list[list[float]], x: float, y: float) -> tuple[float, float]:
    u = H[0][0] * x + H[0][1] * y + H[0][2]
    v = H[1][0] * x + H[1][1] * y + H[1][2]
    w = H[2][0] * x + H[2][1] * y + H[2][2]
    if abs(w) < 1e-12:
        raise ValueError("Point at infinity under homography")
    return u / w, v / w
