# 03 - Optimization & Training — Worked Examples

## LayerNorm vs RMSNorm
For $x=[1,2,3]$: $\mu=2, \sigma^2=2/3$, LayerNorm gives $[-1.225, 0, 1.225]$ (zero mean, unit var). RMSNorm divides by $\sqrt{(1+4+9)/3} = 2.160$.
