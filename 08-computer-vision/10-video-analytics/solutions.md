# 10 - Video Analytics — Solutions

1. When inference falls behind 30 FPS, the queue grows without bound, causing OOM and stale alerts.
2. Waiting for $k$ hits delays the alert by $(k-1)/\text{FPS}$ seconds while eliminating transient 1-frame noise.
