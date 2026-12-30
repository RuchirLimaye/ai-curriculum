"""Track B: PyTorch nn.Conv2d verification + Arcade A4 Digit Recognizer."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def torch_conv2d(
    x_np: np.ndarray,
    w_np: np.ndarray,
    b_np: np.ndarray | None = None,
    stride: int = 1,
    padding: int = 0,
) -> np.ndarray:
    x_t = torch.tensor(x_np, dtype=torch.float64)
    w_t = torch.tensor(w_np, dtype=torch.float64)
    b_t = torch.tensor(b_np, dtype=torch.float64) if b_np is not None else None
    return F.conv2d(x_t, w_t, bias=b_t, stride=stride, padding=padding).numpy()


class ArcadeA4DigitCNN(nn.Module):
    """Compact CNN for 8x8 handwritten digits (Arcade A4)."""

    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),  # 8x8 -> 4x4
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(32 * 4 * 4, 10),
        )

    def forward(self, x):
        return self.net(x)


def generate_arcade_a4_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.datasets import load_digits
    from sklearn.model_selection import train_test_split

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "cnn_digits_a4.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    digits = load_digits()
    X = digits.images.astype(np.float32) / 16.0
    y = digits.target.astype(np.int64)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

    X_tr_t = torch.tensor(X_tr).unsqueeze(1)
    y_tr_t = torch.tensor(y_tr)
    X_te_t = torch.tensor(X_te).unsqueeze(1)

    torch.manual_seed(42)
    model = ArcadeA4DigitCNN()
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    loss_fn = nn.CrossEntropyLoss()

    for _ in range(80):
        opt.zero_grad()
        loss = loss_fn(model(X_tr_t), y_tr_t)
        loss.backward()
        opt.step()

    model.eval()
    with torch.no_grad():
        preds = model(X_te_t).argmax(dim=1).numpy()
    acc = float((preds == y_te).mean())

    fig, axes = plt.subplots(2, 5, figsize=(10, 4.4))
    for idx, ax in enumerate(axes.ravel()):
        ax.imshow(X_te[idx], cmap="gray_r")
        ax.set_title(f"Pred: {preds[idx]} (True: {y_te[idx]})", fontsize=9)
        ax.axis("off")
    fig.suptitle(f"Arcade A4: PyTorch Digit Recognizer (Test Acc: {acc:.1%})", fontsize=12)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_arcade_a4_plot()
    print(f"Saved plot to {p}")