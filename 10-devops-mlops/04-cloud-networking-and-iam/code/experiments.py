from .fundamentals import cidr_total_ips
from .implementation import evaluate_iam
if __name__ == "__main__":
    print({"ips_24": cidr_total_ips(24), "allowed": evaluate_iam({"s3:GetObject"}, set(), "s3:GetObject")})
