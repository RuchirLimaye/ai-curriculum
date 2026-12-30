from pathlib import Path
def safe_join(base_dir: str, user_rel: str) -> Path:
    base = Path(base_dir).resolve()
    target = (base / user_rel).resolve()
    if not target.is_relative_to(base):
        raise ValueError("Path traversal detected")
    return target
