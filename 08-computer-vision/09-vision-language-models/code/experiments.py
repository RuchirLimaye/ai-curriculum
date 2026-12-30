from .fundamentals import num_patch_tokens
from .implementation import col_pali_maxsim
if __name__ == "__main__":
    print({"tokens_336": num_patch_tokens(336, 336, 14), "maxsim": col_pali_maxsim([[1.0, 0.0]], [[0.0, 1.0], [0.8, 0.0]])})
