# 08 - PyTorch Engineering — Solutions

1. PyTorch accumulates (sums) gradients across `.backward()` calls, causing step sizes to grow uncontrollably.
2. `inference_mode()` additionally disables version counting and view tracking.
