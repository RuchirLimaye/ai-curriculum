# 03 - Multivariable Calculus — Worked Examples

## Example 1: Linear Layer VJP Dimensions & Values
Let $X = [[1, 2]]$ ($1\times 2$), $W = [[0.5], [1.5]]$ ($2\times 1$), and upstream gradient $dY = [[2.0]]$ ($1\times 1$).
1. $dX = dY \cdot W^\top = [[2.0]] \cdot [[0.5, 1.5]] = [[1.0, 3.0]]$.
2. $dW = X^\top \cdot dY = [[1],[2]] \cdot [[2.0]] = [[2.0], [4.0]]$.
3. $db = [2.0]$.
Notice shapes match $X, W, b$ exactly!
