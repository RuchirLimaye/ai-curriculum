# 09 - Distributed Model Training — Cheatsheet

- **Ring-AllReduce volume:** $2\frac{N-1}{N}\Psi$ bytes per step for $\Psi$-byte gradients across $N$ GPUs.
- **ZeRO-3 memory per GPU:** $(2\Psi + 2\Psi + 12\Psi)/N = 16\Psi/N$ bytes (mixed-precision AdamW).
