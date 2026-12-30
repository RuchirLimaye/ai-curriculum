# 09 - Distributed Model Training — Notes

## 1. Problem Statement
Scale training across multiple GPUs/nodes when models or datasets exceed single-GPU memory and compute.

## 2. Prerequisites
[08-pytorch-engineering](../08-pytorch-engineering/README.md), [10-devops-mlops/08-gpu-computing-infrastructure](../../10-devops-mlops/08-gpu-computing-infrastructure/README.md)

## 3. Intuitive Explanation
DDP replicates the model and averages gradients via Ring-AllReduce. ZeRO/FSDP shard optimizer states (ZeRO-1), gradients (ZeRO-2), and parameters (ZeRO-3) across GPUs. Tensor Parallelism splits matmuls intra-layer; Pipeline Parallelism splits layers across stages.

## 4. Formal Definition
- **Ring-AllReduce volume:** $2\frac{N-1}{N}\Psi$ bytes per step for $\Psi$-byte gradients across $N$ GPUs.
- **ZeRO-3 memory per GPU:** $(2\Psi + 2\Psi + 12\Psi)/N = 16\Psi/N$ bytes (mixed-precision AdamW).

## 5. Mathematical Derivation
For a 7B model ($\Psi = 7\times 10^9$ params) in AdamW mixed precision: weights ($14\text{ GB}$) + grads ($14\text{ GB}$) + FP32 Adam states ($84\text{ GB}$) $= 112\text{ GB}$ on 1 GPU, or $14\text{ GB/GPU}$ across 8 GPUs under ZeRO-3.

## 6. Worked Examples
8 GPUs with 7B params: ZeRO-3 drops optimizer+weight+grad state from 112 GB to 14 GB/GPU.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Multi-GPU pretraining, FSDP fine-tuning of 7B–70B LLMs, Megatron-LM 3D parallelism.

## 9. Limitations & Failure Modes
Pipeline bubbles waste $(P-1)/(M+P-1)$ time when micro-batches $M$ are too small; TP requires NVLink.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Rajbhandari et al. (2020), *ZeRO*; Shoeybi et al. (2019), *Megatron-LM*; PyTorch FSDP Docs.
