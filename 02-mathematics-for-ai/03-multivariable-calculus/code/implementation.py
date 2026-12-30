"""Vector-Jacobian Product (VJP) for linear layer Y = XW + b."""
from __future__ import annotations
from typing import List

Matrix = List[List[float]]

def linear_vjp(X: Matrix, W: Matrix, dY: Matrix) -> tuple[Matrix, Matrix, list[float]]:
    N, d_in = len(X), len(X[0])
    d_out = len(W[0])
    dX = [[sum(dY[i][j] * W[k][j] for j in range(d_out)) for k in range(d_in)] for i in range(N)]
    dW = [[sum(X[i][k] * dY[i][j] for i in range(N)) for j in range(d_out)] for k in range(d_in)]
    db = [sum(dY[i][j] for i in range(N)) for j in range(d_out)]
    return dX, dW, db
