# Arcade A10: Busbar Counter Capstone (PACE Workflow)

> **Chapter:** Computer Vision · **XP:** 200 · **Time:** ~4 hours  
> **Prerequisites:** `08-computer-vision/01`, `02`, `04`  
> **Sources:** `_sources/own-notes/learnings/Index.txt` §14 (*Busbar counting*).

---

## 1. 🎯 The Hook: Counting Copper Busbars on the Factory Floor

On a solar-panel or switchgear assembly line, operators must verify that every tray contains the exact number of parallel metallic **busbars** (e.g., 5 vs. 6 vs. 12). Manual counting causes eye strain and missed defects; a lightweight vision pipeline counts them in **<5 ms per frame**.

We structure this capstone using **PACE** (**P**lan, **A**nalyze, **C**onstruct, **E**xecute).

---

## 2. 🧭 PACE Breakdown

### P — Plan
- **The $A \to B$ Mapping:** Overhead tray grayscale/RGB image ($A$) $\to$ integer busbar count $\hat{N}$ ($B$).
- **Success Metrics:** Exact Count Accuracy $\ge 98\%$ and Mean Absolute Error ($\text{MAE} = \frac{1}{M}\sum |\hat{N}_i - N_i|) \le 0.05$ at $<10\text{ ms}$ latency.
- **Constraints:** Must handle uneven lighting, specular glare on copper, and slight camera rotation.

### A — Analyze
- **Signal Structure:** Busbars are bright, parallel, high-contrast metallic strips separated by dark gaps.
- **Failure Risks:**
  - *Salt-and-pepper / sensor noise* creating false 1-pixel peaks.
  - *Low contrast / glare* merging two adjacent bars if threshold is static.
  - *Group leakage* if multiple frames of the same tray appear in both Train and Test.

### C — Construct (Classical Baseline First!)
Before training a heavy YOLO detector, build a **zero-training classical baseline**:
1. **Vertical Projection Profile:** Average pixel intensities along the bar axis to collapse 2D `(H, W)` into a 1D signal `profile[x]` (suppressing random 2D noise by $\sqrt{H}$!).
2. **Adaptive Threshold:** $\tau = \mu_{\text{profile}} + k \cdot \sigma_{\text{profile}}$ (or Otsu/percentile midpoint) to binarize `profile > tau`.
3. **Run-Length Filtering:** Count contiguous `True` runs whose width $\ge w_{\min}$ pixels (rejecting 1–2 pixel noise spikes).

### E — Execute
- Evaluate on a synthetic test suite (`evaluate_counter`) across varying bar counts ($N \in [1, 15]$) and Gaussian noise.
- Upgrade path when real factory data arrives: fine-tune a lightweight detector (YOLOv8n / RT-DETR) if bars are heavily skewed, occluded, or overlapping—and benchmark against this classical baseline!

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `generate_synthetic_busbars(num_bars, height, width, noise_std, seed)`: Generates realistic synthetic busbar images with background gradient + Gaussian sensor noise.
- `count_busbars_baseline(image, min_bar_width=3)`: 1D projection + adaptive threshold + minimum-width run-length counter.
- `evaluate_counter(counts_list, noise_std=8.0)`: Computes exact-match accuracy and MAE across a benchmark batch.

---

## 4. 💥 Break It!

1. **Remove `min_bar_width` Filtering:** Set `min_bar_width=1` with `noise_std=15.0`. Why does the predicted count explode?
2. **Static Threshold `128`:** Dim the synthetic image by `-60` brightness. Why does a hardcoded threshold fail while adaptive thresholding survives?
3. **Extreme Skew (45° Rotation):** Rotate the bars 45°—why does vertical projection smear adjacent bars together, motivating a CNN/YOLO upgrade?
