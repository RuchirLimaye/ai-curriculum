# C for AI Engineers (Optional Side-Quest)

NumPy, PyTorch, `llama.cpp`, ONNX Runtime, and CUDA are C/C++ underneath. Understanding pointers, contiguous memory, and structs explains why `.contiguous()` exists, why vectorization is fast, and how quantization packs weights into fewer bytes.

> **Read-alongside reference:** *The Ultimate C Handbook* and *C CheatSheet* in `_sources/courses/c/` (for personal study only).

## Contents

- [`lesson.md`](lesson.md) — 5 progressive quests (C1–C5) + Boss Fight (`tiny-tensor`)
- [`src/tiny_tensor.c`](src/tiny_tensor.c) — C99 implementation of `TinyTensor`, `tiny_dot`, `tiny_matmul`, `tiny_relu`, and `tiny_softmax`
- [`Makefile`](Makefile) — Builds `build/libtiny_tensor.so` and runs tests
- [`tests/test_c_quest.py`](tests/test_c_quest.py) — Compiles with `gcc` via `ctypes` if available, or skips gracefully when `gcc` is not installed

## Quickstart

```bash
cd 01-foundations/07-c-for-ai-engineers
make          # builds build/libtiny_tensor.so (requires gcc)
make test     # runs unittest suite
```

Or run the test suite from the repository root:

```bash
python3 -m unittest discover -s 01-foundations/07-c-for-ai-engineers/tests -v
```
