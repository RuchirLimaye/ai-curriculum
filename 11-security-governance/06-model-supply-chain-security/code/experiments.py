import hashlib
from .fundamentals import is_safe_model_format
from .implementation import verify_sha256
if __name__ == "__main__":
    d = hashlib.sha256(b"weights").hexdigest()
    print({"pkl_safe": is_safe_model_format("m.pkl"), "sha_ok": verify_sha256(b"weights", d)})
