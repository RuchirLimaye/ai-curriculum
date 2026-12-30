# 08 - PyTorch Engineering — Notes

## 1. Problem Statement
Write clean, fast, memory-efficient PyTorch training loops using gradient accumulation, AMP, and proper eval/train modes.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
In PyTorch, `model.train()` vs `model.eval()`, `torch.no_grad()`, and `optimizer.zero_grad(set_to_none=True)` prevent subtle bugs and memory leaks. Gradient accumulation simulates larger batches when VRAM is constrained.

## 4. Formal Definition
Effective batch size $= \text{micro\_batch} \times \text{accum\_steps} \times \text{num\_gpus}$.

## 5. Mathematical Derivation
When accumulating over $K$ micro-batches, divide each micro-batch loss by $K$ so the summed gradient equals the full-batch mean gradient.

### Detailed Mechanics
1. **Training Loop Checklist:** `model.train()` -> `optimizer.zero_grad(set_to_none=True)` -> `with torch.autocast("cuda", dtype=torch.bfloat16):` -> `loss.backward()` -> `clip_grad_norm_` -> `optimizer.step()`.
2. **Eval Loop Checklist:** `model.eval()` + `with torch.inference_mode():` (disables dropout, freezes BatchNorm running stats, and skips autograd graph allocation).

## 6. Worked Examples
Micro-batch 8 with 4 accumulation steps and 2 GPUs gives effective batch size 64.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Used across modern vision backbones, LLMs, and multimodal transformers (implementable directly in PyTorch `nn.Module`).

## 9. Limitations & Failure Modes
Watch for gradient instability, missing `model.eval()`/`torch.no_grad()`, and dtype overflow in FP16.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Goodfellow et al., *Deep Learning*; Vaswani et al. (2017), *Attention Is All You Need*.
