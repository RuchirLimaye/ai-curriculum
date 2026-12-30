# 01 - NN Fundamentals — Worked Examples

## Solving XOR with a 2-Unit ReLU MLP
$h_1 = \text{ReLU}(x_1 + x_2 - 0.5)$, $h_2 = \text{ReLU}(x_1 + x_2 - 1.0)$, $y = h_1 - 2h_2$:
- `(0,0)` -> $h_1=0, h_2=0 \implies y=0$
- `(1,0)` -> $h_1=0.5, h_2=0 \implies y=+0.5$
- `(1,1)` -> $h_1=1.5, h_2=1.0 \implies y=-0.5$
