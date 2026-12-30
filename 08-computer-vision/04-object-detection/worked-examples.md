# 04 - Object Detection — Worked Examples

## NMS Trace
Boxes `A(0.9), B(0.8), C(0.7)` where `IoU(A,B)=0.82 > 0.5` and `IoU(A,C)=0.0`: keep `A`, suppress `B`, keep `C` -> `[0, 2]`.
