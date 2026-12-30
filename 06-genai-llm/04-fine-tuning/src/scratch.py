"""Scratch LoRA linear layer and parameter math."""
import numpy as np


def lora_param_counts(d_in: int, d_out: int, rank: int) -> dict:
    """Compare full fine-tuning vs. LoRA trainable parameter counts."""
    full = d_in * d_out
    lora = rank * (d_in + d_out)
    return {
        "full_params": full,
        "lora_params": lora,
        "compression_ratio": full / lora,
    }


class LoRALinear:
    """NumPy Linear layer y = x @ W0.T + (alpha / r) * (x @ A.T @ B.T) with frozen W0."""

    def __init__(self, W0: np.ndarray, rank: int = 4, alpha: float = 8.0, seed: int = 42):
        self.W0 = np.asarray(W0, dtype=float).copy()
        d_out, d_in = self.W0.shape
        if rank <= 0 or rank > min(d_in, d_out):
            raise ValueError("rank must be in [1, min(d_in, d_out)]")
        self.rank = rank
        self.alpha = float(alpha)
        self.scale = self.alpha / self.rank

        rng = np.random.default_rng(seed)
        self.A = rng.normal(0.0, 0.02, size=(rank, d_in))
        self.B = np.zeros((d_out, rank), dtype=float)

    def trainable_param_count(self) -> int:
        return int(self.A.size + self.B.size)

    def forward(self, x: np.ndarray) -> np.ndarray:
        """Forward pass for x of shape (batch, d_in)."""
        base = x @ self.W0.T
        lora = (x @ self.A.T) @ self.B.T
        return base + self.scale * lora

    def step(self, x: np.ndarray, grad_out: np.ndarray, lr: float = 0.01) -> None:
        """Compute gradients w.r.t. A and B (keeping W0 frozen) and apply SGD step."""
        # grad_out: (N, d_out), x: (N, d_in)
        h = x @ self.A.T  # (N, r)
        grad_B = self.scale * (grad_out.T @ h)  # (d_out, r)
        grad_h = self.scale * (grad_out @ self.B)  # (N, r)
        grad_A = grad_h.T @ x  # (r, d_in)

        self.B -= lr * grad_B
        self.A -= lr * grad_A

    def merge_weights(self) -> np.ndarray:
        """Return merged weight matrix W_merged = W0 + (alpha / r) * (B @ A)."""
        return self.W0 + self.scale * (self.B @ self.A)
