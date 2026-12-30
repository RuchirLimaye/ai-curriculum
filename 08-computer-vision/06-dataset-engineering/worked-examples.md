# 06 - Dataset Engineering — Worked Examples

## Group Leakage & Inverse-Frequency Weights
Overlap `{"v1","v2"} & {"v2","v3"} = ["v2"]` -> leakage! Inverse weights for `{ok: 90, defect: 10}` give `ok: 0.556, defect: 5.0` ($9\times$ weight on rare defect).
