"""Scratch implementations for Quest 05: Dice, mIoU, and 1D Kalman Filter."""
import numpy as np


def dice_score(pred_mask: np.ndarray, gt_mask: np.ndarray) -> float:
    """Compute binary Dice coefficient: 2 * |P intersect G| / (|P| + |G|)."""
    pred = np.asarray(pred_mask, dtype=bool)
    gt = np.asarray(gt_mask, dtype=bool)
    intersection = int(np.sum(pred & gt))
    total = int(np.sum(pred)) + int(np.sum(gt))
    if total == 0:
        return 1.0
    return (2.0 * intersection) / total


def mean_iou(pred_mask: np.ndarray, gt_mask: np.ndarray, num_classes: int) -> float:
    """Compute mean Intersection over Union (mIoU) across classes present in pred or gt."""
    pred = np.asarray(pred_mask, dtype=np.int64)
    gt = np.asarray(gt_mask, dtype=np.int64)
    ious: list[float] = []
    for cls_id in range(num_classes):
        pred_c = pred == cls_id
        gt_c = gt == cls_id
        union = int(np.sum(pred_c | gt_c))
        if union == 0:
            continue
        inter = int(np.sum(pred_c & gt_c))
        ious.append(inter / union)
    return float(np.mean(ious)) if ious else 1.0


def kalman_1d_predict_update(
    state: np.ndarray,
    cov: np.ndarray,
    measurement: float,
    dt: float = 1.0,
    process_noise: float = 0.1,
    meas_noise: float = 0.5,
) -> tuple[np.ndarray, np.ndarray]:
    """Run one 1D constant-velocity Kalman filter predict + update step.

    Args:
        state: 1D array [position, velocity] of shape (2,).
        cov: Covariance matrix of shape (2, 2).
        measurement: Observed scalar position z_k.
        dt: Time step between frames.
        process_noise: Isotropic process noise variance scalar.
        meas_noise: Scalar measurement noise variance R.

    Returns:
        Tuple of (updated_state, updated_cov).
    """
    x = np.asarray(state, dtype=float).reshape(2, 1)
    P = np.asarray(cov, dtype=float).reshape(2, 2)

    F = np.array([[1.0, dt], [0.0, 1.0]], dtype=float)
    H = np.array([[1.0, 0.0]], dtype=float)
    Q = process_noise * np.eye(2, dtype=float)
    R = np.array([[meas_noise]], dtype=float)

    # Predict
    x_pred = F @ x
    P_pred = F @ P @ F.T + Q

    # Update
    y = np.array([[float(measurement)]], dtype=float) - H @ x_pred
    S = H @ P_pred @ H.T + R
    K = P_pred @ H.T @ np.linalg.inv(S)

    x_upd = x_pred + K @ y
    I = np.eye(2, dtype=float)
    P_upd = (I - K @ H) @ P_pred
    return x_upd.ravel(), P_upd
