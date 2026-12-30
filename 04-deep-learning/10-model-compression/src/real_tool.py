"""Track B: PyTorch Linear INT8 quantization comparison + dequantization error plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def quantized_linear_comparison(x_np: np.ndarray, weight_np: np.ndarray, num_bits: int = 8):
    from src.scratch import quantize_symmetric, dequantize_int8_symmetric

    lin = nn.Linear(weight_np.shape[1], weight_np.shape[0], bias=False, dtype=torch.float64)
    with torch.no_grad():
        lin.weight.copy_(torch.tensor(weight_np, dtype=torch.float64))
    y_fp = lin(torch.tensor(x_np, dtype=torch.float64)).detach().numpy()

    q, scale = quantize_symmetric(weight_np, num_bits=num_bits)
    w_hat = dequantize_int8_symmetric(q, scale)
    with torch.no_grad():
        lin.weight.copy_(torch.tensor(w_hat, dtype=torch.float64))
    y_q = lin(torch.tensor(x_np, dtype=torch.float64)).detach().numpy()

    mse = float(np.mean((y_fp - y_q) ** 2))
    return y_fp, y_q, mse


def generate_quantization_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.scratch import quantize_symmetric, dequantize_int8_symmetric, quantization_snr_db

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "quantization_error.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(42)
    w = rng.normal(0.0, 0.5, size=(128, 128))

    q8, s8 = quantize_symmetric(w, num_bits=8)
    w8 = dequantize_int8_symmetric(q8, s8)
    err8 = (w - w8).ravel()

    q4, s4 = quantize_symmetric(w, num_bits=4)
    w4 = dequantize_int8_symmetric(q4, s4)
    err4 = (w - w4).ravel()

    bits = [2, 3, 4, 6, 8]
    snrs = []
    for b in bits:
        qb, sb = quantize_symmetric(w, num_bits=b)
        wb = dequantize_int8_symmetric(qb, sb)
        snrs.append(quantization_snr_db(w, wb))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].hist(err4, bins=40, alpha=0.6, label="INT4 Error", density=True)
    axes[0].hist(err8, bins=40, alpha=0.75, label="INT8 Error", density=True)
    axes[0].set_xlabel("Dequantization Error (w - w_hat)")
    axes[0].set_ylabel("Density")
    axes[0].set_title("INT8 vs INT4 Dequantization Error Distribution")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(bits, snrs, marker="o", linewidth=2, color="tab:blue")
    axes[1].set_xlabel("Bit Width (bits)")
    axes[1].set_ylabel("Signal-to-Noise Ratio (dB)")
    axes[1].set_title("Quantization SNR (~6 dB gain per bit)")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_quantization_plot()
    print(f"Saved plot to {p}")