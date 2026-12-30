# 06 - Optimization — Solutions

## Part A
1. AdamW decouples weight decay from the adaptive second-moment denominator, giving uniform regularization across all parameters.
2. Early in training, Adam's $v_t$ estimate has high variance from few samples; warmup keeps early steps small until $m_t, v_t$ stabilize.
3. $|1 - \eta L| > 1$, so iterates oscillate with exponentially growing amplitude (divergence).

## Part B
1. $f'(x)=4x$. $x_1 = 4 - 0.25(16) = 0$ (exact minimum in 1 step because $\eta = 1/L = 1/4$!). $x_2 = 0$.
2. Progress $= 0.5 \implies 0.5(0.1)(1 + \cos(\pi/2)) = 0.05$.
