def kalman_1d_step(pos: float, vel: float, var: float, meas: float, q: float = 0.1, r: float = 1.0, dt: float = 1.0) -> tuple[float, float, float]:
    pred_pos = pos + vel * dt
    pred_var = var + q
    k = pred_var / (pred_var + r)
    upd_pos = pred_pos + k * (meas - pred_pos)
    upd_var = (1.0 - k) * pred_var
    return upd_pos, (upd_pos - pos) / dt, upd_var
