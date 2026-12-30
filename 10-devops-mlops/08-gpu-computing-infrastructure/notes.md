# 08 - GPU Computing Infrastructure — Notes

## 1. Problem Statement
Understand GPU execution, memory hierarchy, arithmetic intensity, and profiling to eliminate inference and training bottlenecks.

## 2. Prerequisites
[06-genai-llm/03-llm-serving](../../06-genai-llm/03-llm-serving/notes.md)

## 3. Intuitive Explanation
CPUs optimize low-latency single-thread control; GPUs pack thousands of ALUs for massive SIMT parallelism. Memory-bound ops (LLM decode) are limited by HBM bandwidth (TB/s); compute-bound ops (prefill, large matmuls) are limited by Tensor Core TFLOPS.

## 4. Formal Definition
- **Arithmetic Intensity:** $I = \text{FLOPs} / \text{Bytes\_Transferred}$.
- **Roofline:** $\text{Attainable Perf} = \min(\text{Peak FLOPS},\ I \times \text{Memory Bandwidth})$.

## 5. Mathematical Derivation
For an $N\times N$ matmul, $\text{FLOPs} = 2N^3$ and bytes $\approx 3 \cdot 2N^2$ (FP16), so $I = N/3$ FLOP/byte—large $N$ is compute-bound, while batch-1 decode ($N=1$) has $I \approx 1$ and is memory-bandwidth-bound.

### Detailed Mechanics
1. **CUDA Hierarchy:** Grid -> Thread Blocks -> Warps (32 threads executing in SIMT lockstep) -> Threads. Shared memory is fast on-chip SRAM shared per block; HBM is large off-chip VRAM.
2. **Occupancy & Tensor Cores:** Tensor Cores accelerate $16\times 16$ FP16/BF16 matrix multiply-accumulate; align hidden dims to multiples of 8/16.

## 6. Worked Examples
H100 SXM (~989 FP16 TFLOPS, ~3.35 TB/s HBM3): ridge point $= 989\times 10^{12} / 3.35\times 10^{12} \approx 295$ FLOPs/byte.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
CUDA streams & async H2D transfers, pinned memory, Tensor Core FP16/BF16 alignment (multiples of 8/16), Nsight Systems profiling.

## 9. Limitations & Failure Modes
Frequent CPU-GPU synchronization (`tensor.item()`) stalls the CUDA stream and destroys GPU utilization.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
NVIDIA CUDA C++ Programming Guide; Horace He, *Making Deep Learning Go Brrrr From First Principles*.
