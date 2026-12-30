# 02 - Backpropagation — Solutions

1. $L = -z_y + \log\sum_j e^{z_j} \implies \frac{\partial L}{\partial z_k} = -\mathbb{1}[k=y] + \frac{e^{z_k}}{\sum_j e^{z_j}} = p_k - \mathbb{1}[k=y]$.
