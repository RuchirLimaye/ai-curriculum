"""Projections and Power Iteration."""
from __future__ import annotations
import math
from .fundamentals import Vector, Matrix, dot, l2_norm

def project(v: Vector, onto: Vector) -> Vector:
    denom = dot(onto, onto)
    if denom == 0.0:
        raise ValueError("Cannot project onto zero vector")
    scale = dot(v, onto) / denom
    return [scale * x for x in onto]

def power_iteration(A: Matrix, num_iters: int = 100, tol: float = 1e-10) -> tuple[float, Vector]:
    n = len(A)
    if n == 0 or len(A[0]) != n:
        raise ValueError("Power iteration requires a non-empty square matrix")
    v = [1.0 / math.sqrt(n)] * n
    eigenvalue = 0.0
    for _ in range(num_iters):
        Av = [dot(row, v) for row in A]
        norm = l2_norm(Av)
        if norm == 0.0:
            return 0.0, v
        v_next = [x / norm for x in Av]
        new_eig = dot(v_next, [dot(row, v_next) for row in A])
        if abs(new_eig - eigenvalue) < tol:
            return new_eig, v_next
        eigenvalue, v = new_eig, v_next
    return eigenvalue, v

def is_positive_definite_2x2(A: Matrix) -> bool:
    if len(A) != 2 or len(A[0]) != 2 or len(A[1]) != 2:
        raise ValueError("Expected 2x2 matrix")
    if abs(A[0][1] - A[1][0]) > 1e-9:
        return False
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    return A[0][0] > 0 and det > 0
