# Lab 01 — GPU Computing: Roofline Bottleneck Analysis

## Objectives
1. Compute arithmetic intensity $I = \text{FLOPs}/\text{Bytes}$ for batch-1 LLM decode vs large-batch prefill.
2. Plot/tabulate attainable TFLOPS on an H100 (`989 TFLOPS`, `3.35 TB/s`) using `roofline_tflops`.

## Steps
1. Run `python3 -m unittest discover -s tests`.
2. Run `python3 -m code.experiments` and confirm batch-1 decode ($I=1$) is capped at `3.35 TFLOPS` ($<0.4\%$ of peak compute).
