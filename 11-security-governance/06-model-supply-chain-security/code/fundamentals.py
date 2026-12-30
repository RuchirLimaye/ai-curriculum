ALLOWED_MODEL_EXTS = {".safetensors", ".onnx", ".gguf"}
def is_safe_model_format(filename: str) -> bool:
    lower = filename.lower()
    return any(lower.endswith(ext) for ext in ALLOWED_MODEL_EXTS)
