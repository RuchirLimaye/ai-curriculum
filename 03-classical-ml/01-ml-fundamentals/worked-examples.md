# 01 - ML Fundamentals — Worked Examples

## Majority-Class Trap
A fraud dataset has 990 legitimate (`0`) and 10 fraud (`1`) rows. `majority_baseline` predicts `0` everywhere and achieves **99.0% accuracy**—yet **0% recall** on fraud. Always inspect class balance and choose task-aligned metrics (PR-AUC, macro-F1).
