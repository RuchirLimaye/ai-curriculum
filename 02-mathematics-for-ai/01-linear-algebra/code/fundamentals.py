"""Pure-Python linear algebra fundamentals."""
from __future__ import annotations
import math
from typing import List

Vector = List[float]
Matrix = List[List[float]]

def _ensure_finite_vec(a: Vector) -> None:
    if any(not math.isfinite(x) for x in a):
        raise ValueError("Vector contains NaN or Inf")

def dot(a: Vector, b: Vector) -> float:
    if len(a) != len(b):
        raise ValueError(f"Dimension mismatch: {len(a)} != {len(b)}")
    _ensure_finite_vec(a); _ensure_finite_vec(b)
    return sum(x * y for x, y in zip(a, b))

def l2_norm(a: Vector) -> float:
    _ensure_finite_vec(a)
    return math.sqrt(sum(x * x for x in a))

def cosine_similarity(a: Vector, b: Vector) -> float:
    na, nb = l2_norm(a), l2_norm(b)
    if na == 0.0 or nb == 0.0:
        raise ValueError("Cosine similarity undefined for zero vector")
    return dot(a, b) / (na * nb)

def matmul(A: Matrix, B: Matrix) -> Matrix:
    if not A or not B or not A[0] or not B[0]:
        raise ValueError("Empty matrix")
    if any(len(r) != len(A[0]) for r in A) or any(len(r) != len(B[0]) for r in B):
        raise ValueError("Non-rectangular matrix")
    if len(A[0]) != len(B):
        raise ValueError("Incompatible matrix shapes for multiplication")
    m, k, n = len(A), len(B), len(B[0])
    return [[sum(A[i][p] * B[p][j] for p in range(k)) for j in range(n)] for i in range(m)]

def transpose(A: Matrix) -> Matrix:
    if not A:
        return []
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]
