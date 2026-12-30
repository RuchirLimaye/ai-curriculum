"""Boss Fight starter: PyTorch CausalSelfAttention module."""
import torch.nn as nn


class CausalSelfAttention(nn.Module):
    def __init__(self, d_model: int, num_heads: int):
        super().__init__()
        raise NotImplementedError("Initialize QKV and output projections here!")

    def forward(self, x):
        raise NotImplementedError("Implement multi-head causal self-attention here!")
