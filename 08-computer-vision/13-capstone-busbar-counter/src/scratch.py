"""Scratch Busbar Counter capstone: synthetic generator + classical baseline + evaluator."""
import numpy as np


def generate_synthetic_busbars(
    num_bars: int,
    height: int = 80,
    width: int = 240,
    noise_std: float = 8.0,
    seed: int = 42,
) -> np.ndarray:
    """Generate a synthetic grayscale image containing `num_bars` vertical bright busbars."""
    rng = np.random.default_rng(seed)
    img = np.full((height, width), 40.0, dtype=float)
    if num_bars > 0:
        margin = 12
        usable = width - 2 * margin
        step = usable / num_bars
        bar_w = max(4, int(step * 0.45))
        for k in range(num_bars):
            center = int(margin + (k + 0.5) * step)
            x1 = max(0, center - bar_w // 2)
            x2 = min(width, x1 + bar_w)
            img[8 : height - 8, x1:x2] = 200.0
    if noise_std > 0:
        img = img + rng.normal(0.0, noise_std, size=img.shape)
    return np.clip(img, 0.0, 255.0)


def count_busbars_baseline(image: np.ndarray, min_bar_width: int = 3) -> int:
    """Count vertical busbars via 1D vertical projection, adaptive midpoint threshold, and run-length filter."""
    img = np.asarray(image, dtype=float)
    if img.ndim == 3:
        img = img.mean(axis=-1)
    # Collapse along height (ignore top/bottom 10% border)
    h = img.shape[0]
    roi = img[max(0, h // 10) : min(h, h - h // 10), :]
    profile = roi.mean(axis=0)

    low, high = float(np.percentile(profile, 15)), float(np.percentile(profile, 90))
    if high - low < 20.0:
        return 0
    thresh = 0.5 * (low + high)
    active = profile > thresh

    count = 0
    run = 0
    for val in active:
        if val:
            run += 1
        else:
            if run >= min_bar_width:
                count += 1
            run = 0
    if run >= min_bar_width:
        count += 1
    return count


def evaluate_counter(counts: list[int], noise_std: float = 8.0) -> dict:
    """Evaluate baseline counter on synthetic busbar images."""
    errors = []
    exact = 0
    for idx, true_n in enumerate(counts):
        img = generate_synthetic_busbars(true_n, noise_std=noise_std, seed=100 + idx)
        pred_n = count_busbars_baseline(img)
        err = abs(pred_n - true_n)
        errors.append(err)
        if err == 0:
            exact += 1
    return {
        "total": len(counts),
        "exact_accuracy": exact / len(counts) if counts else 0.0,
        "mae": float(np.mean(errors)) if errors else 0.0,
    }
