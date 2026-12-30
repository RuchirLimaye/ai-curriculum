# 08 - PyTorch Engineering — Cheatsheet

- **Effective batch:** `micro_batch * accum_steps * num_gpus`
- **Eval:** `model.eval()` + `torch.inference_mode()`
- **Speed:** `pin_memory=True`, `num_workers>0`, `bfloat16` autocast, `torch.compile()`
