import re
SECRET_RE = re.compile(r"(sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16})")
def contains_secret(text: str) -> bool:
    return bool(SECRET_RE.search(text))
