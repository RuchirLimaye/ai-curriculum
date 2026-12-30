# 12 - Edge AI & DeepStream — Solutions

1. If one camera stalls or drops FPS, `batched-push-timeout` ensures the muxer still pushes partial batches instead of hanging all streams.
2. PCIe/CPU memory bandwidth saturates rapidly across multiple 1080p streams.
