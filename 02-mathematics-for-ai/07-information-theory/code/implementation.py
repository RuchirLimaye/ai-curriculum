"""Information gain for binary classification splits."""
from __future__ import annotations
from typing import Sequence
from .fundamentals import entropy

def binary_entropy(pos_prob: float) -> float:
    if not (0.0 <= pos_prob <= 1.0):
        raise ValueError("Probability must be in [0, 1]")
    return entropy([pos_prob, 1.0 - pos_prob])

def information_gain(parent_labels: Sequence[int], left_labels: Sequence[int], right_labels: Sequence[int]) -> float:
    n = len(parent_labels)
    if n == 0 or len(left_labels) + len(right_labels) != n:
        raise ValueError("Invalid split sizes")
    def h(lbls):
        return binary_entropy(sum(lbls) / len(lbls)) if lbls else 0.0
    return h(parent_labels) - (len(left_labels)/n)*h(left_labels) - (len(right_labels)/n)*h(right_labels)
