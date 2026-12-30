# Lesson: C for AI Engineers (Quests C1–C5 + Boss)

## Why C Matters for AI

When you call `torch.matmul(a, b)` or `np.dot(x, y)`, Python is only the steering wheel. The engine is C, C++, or CUDA operating directly on flat, contiguous arrays of numbers in memory.

---

## Quest C1 — Hello, Compile, Types, `printf`

In Python, an `int` is a heap-allocated object (~28+ bytes with reference count and type pointer). In C, `int32_t` is 4 raw bytes and `float` is 4 IEEE-754 bytes.

```c
#include <stdio.h>
#include <stdint.h>

int main(void) {
    float lr = 0.001f;
    int32_t epochs = 10;
    printf("lr=%.4f, epochs=%d, sizeof(float)=%zu\n", lr, epochs, sizeof(float));
    return 0;
}
```

**AI tie-in:** A 7B-parameter model in `float32` needs `7e9 * 4` bytes (~28 GB). In `int8`, it needs ~7 GB.

---

## Quest C2 — Control Flow, Functions, Arrays

Write a tight `for` loop for a dot product over contiguous `float` arrays:

```c
float tiny_dot(const float* a, const float* b, int n) {
    float acc = 0.0f;
    for (int i = 0; i < n; ++i) {
        acc += a[i] * b[i];
    }
    return acc;
}
```

**AI tie-in:** With `-O2`, `gcc` auto-vectorizes this loop using SIMD registers (SSE/AVX), doing 4–8 multiply-adds per CPU cycle.

---

## Quest C3 — Pointers & Memory (Row-Major Layout & Strides)

A 2-D matrix `M` of shape `(rows, cols)` is stored in memory as a 1-D array of length `rows * cols`. In **row-major** order (C, NumPy, PyTorch default), element `(r, c)` lives at:

```text
offset = r * stride[0] + c * stride[1]
```

where `stride[0] = cols` and `stride[1] = 1`.

**AI tie-in:** Transposing a tensor in PyTorch (`x.T`) only swaps `shape` and `strides` without copying memory—which is why subsequent `.view()` calls require `.contiguous()` first.

---

## Quest C4 — `malloc` / `free` and `Tensor` Structs

A minimal tensor is just a data pointer plus metadata:

```c
typedef struct {
    float* data;
    int shape[4];
    int strides[4];
    int ndim;
} TinyTensor;
```

Always pair every `malloc`/`calloc` with `free` so training loops never leak memory.

---

## Quest C5 — Makefiles & Calling C from Python (`ctypes`)

Compile `src/tiny_tensor.c` as a shared library:

```bash
gcc -O2 -Wall -Wextra -fPIC -shared src/tiny_tensor.c -lm -o build/libtiny_tensor.so
```

Load and call it from Python with `ctypes`:

```python
import ctypes

lib = ctypes.CDLL("./build/libtiny_tensor.so")
lib.tiny_dot.argtypes = [
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_int,
]
lib.tiny_dot.restype = ctypes.c_float
```

---

## Boss Fight — `tiny-tensor`

Implement and test [`src/tiny_tensor.c`](src/tiny_tensor.c) with:

1. `tiny_tensor_create` / `tiny_tensor_free` (with row-major stride calculation)
2. `tiny_dot`
3. `tiny_matmul` (`C = A @ B` for `(m, k) @ (k, n)`)
4. `tiny_relu` (in-place `max(0, x)`)
5. `tiny_softmax` (numerically stable via `max(x)` subtraction)

Verify all functions from Python via `tests/test_c_quest.py` (which bridges directly to `04-deep-learning/10-model-compression` for int8 quantization).
