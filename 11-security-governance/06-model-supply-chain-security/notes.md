# 06 - Model Supply Chain Security — Notes

## 1. Problem Statement
Defend against malicious model artifacts (pickle RCE), data poisoning, model extraction, and adversarial inputs.

## 2. Prerequisites
[10-devops-mlops/06-mlops-and-llmops](../../10-devops-mlops/06-mlops-and-llmops/notes.md)

## 3. Intuitive Explanation
Python `pickle` / `.pt` files can execute arbitrary code on `torch.load()`. Always prefer `safetensors`, verify SHA-256 checksums, maintain an SBOM, and rate-limit APIs to mitigate model extraction.

## 4. Formal Definition
- **Artifact integrity:** Verify `sha256(downloaded_weights) == expected_digest` before loading.

## 5. Mathematical Derivation
Safe format policy: allow `.safetensors`, `.onnx`; reject `.pkl`, `.bin` from untrusted sources.

### Detailed Mechanics
1. **Why Pickle Is Unsafe:** Python `pickle.loads()` executes arbitrary `__reduce__` opcodes during deserialization. Use `safetensors` (pure tensor data + JSON header) and verify SHA-256 checksums.

## 6. Worked Examples
Checking model extension and SHA-256 digest before loading.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Model registry signing, SBOM generation (CycloneDX/SPDX), `weights_only=True` / `safetensors`.

## 9. Limitations & Failure Modes
Unverified community checkpoints can embed backdoor triggers or arbitrary pickle payloads.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
OWASP Top 10 for LLM Applications; Hugging Face Safetensors Security.
