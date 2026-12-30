from .fundamentals import is_public_ip
if __name__ == "__main__":
    print({"metadata_ip": is_public_ip("169.254.169.254"), "public_dns": is_public_ip("8.8.8.8")})
