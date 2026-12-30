# 07 - Information Theory — Solutions

## Part A
1. $H(p, q) = H(p) + D_{\text{KL}}(p\|q)$, and $H(p)$ does not depend on model parameters $q$.
2. Forward KL is mode-covering (avoids missing any mode of $p$); reverse KL is mode-seeking (avoids placing mass where $p$ is zero).

## Part B
1. $H(p) = -0.5(-1) - 0.25(-2) - 0.25(-2) = 0.5 + 0.5 + 0.5 = 1.5$ bits.
2. Parent $H = \ln 2 \approx 0.6931$, children $H = 0 \implies \text{IG} = 0.6931$ nats ($1.0$ bit).
