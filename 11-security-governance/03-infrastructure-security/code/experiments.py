from .fundamentals import contains_secret
from .implementation import validate_k8s_security_context
if __name__ == "__main__":
    print({"has_secret": contains_secret("sk-1234567890abcdef"), "issues": validate_k8s_security_context({"runAsNonRoot": True, "allowPrivilegeEscalation": False})})
