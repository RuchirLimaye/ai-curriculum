from .fundamentals import redact_pii
from .implementation import is_expired
if __name__ == "__main__":
    print({"redacted": redact_pii("contact alice@example.com"), "expired": is_expired(100, 500, 300)})
