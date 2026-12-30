# 08 - GPU Computing — Solutions

1. Reading model weights from HBM once serves $B$ tokens instead of 1, multiplying arithmetic intensity by $B$.
2. PCIe bandwidth (~32–64 GB/s) is $50\times$ slower than HBM (~3 TB/s).
