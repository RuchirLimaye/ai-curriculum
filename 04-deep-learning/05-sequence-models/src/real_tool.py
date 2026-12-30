"""Track B: PyTorch nn.LSTM verification + BPTT gradient decay plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def torch_lstm_forward(
    x_np: np.ndarray,
    W_ih: np.ndarray,
    W_hh: np.ndarray,
    b_ih: np.ndarray,
    b_hh: np.ndarray,
):
    _, _, D_in = x_np.shape
    H = W_hh.shape[1]
    lstm = nn.LSTM(D_in, H, batch_first=True, dtype=torch.float64)
    with torch.no_grad():
        lstm.weight_ih_l0.copy_(torch.tensor(W_ih, dtype=torch.float64))
        lstm.weight_hh_l0.copy_(torch.tensor(W_hh, dtype=torch.float64))
        lstm.bias_ih_l0.copy_(torch.tensor(b_ih, dtype=torch.float64))
        lstm.bias_hh_l0.copy_(torch.tensor(b_hh, dtype=torch.float64))
    out, (hn, cn) = lstm(torch.tensor(x_np, dtype=torch.float64))
    return out.detach().numpy(), (hn.squeeze(0).detach().numpy(), cn.squeeze(0).detach().numpy())


def generate_bptt_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "bptt_gradients.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lengths = [5, 10, 15, 20, 30, 40, 50]
    rnn_grads, lstm_grads = [], []

    for T in lengths:
        torch.manual_seed(0)
        x = torch.randn(4, T, 8, requires_grad=True)
        rnn = nn.RNN(8, 16, batch_first=True)
        out_r, _ = rnn(x)
        out_r[:, -1, :].sum().backward()
        rnn_grads.append(float(x.grad[:, 0, :].norm().item()))

        x2 = x.detach().clone().requires_grad_(True)
        lstm = nn.LSTM(8, 16, batch_first=True)
        out_l, _ = lstm(x2)
        out_l[:, -1, :].sum().backward()
        lstm_grads.append(float(x2.grad[:, 0, :].norm().item()))

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(lengths, rnn_grads, marker="o", label="Vanilla RNN")
    ax.plot(lengths, lstm_grads, marker="s", label="LSTM (Cell-State Highway)")
    ax.set_yscale("log")
    ax.set_xlabel("Sequence Length T")
    ax.set_ylabel("||d(h_T) / d(x_1)|| (log scale)")
    ax.set_title("BPTT Gradient Flow Over Time: Vanilla RNN vs LSTM")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_bptt_plot()
    print(f"Saved plot to {p}")