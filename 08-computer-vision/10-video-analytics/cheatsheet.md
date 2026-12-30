# 10 - Video Analytics — Cheatsheet

- **Budget:** $1000 / (\text{FPS} \times \text{streams})$ ms/frame
- **Hysteresis:** $k$-of-$n$ window suppresses single-frame false positives
- **Backpressure:** Bounded ring buffer (drop stale frames)
