from .fundamentals import fit_standardizer
from .implementation import transform_standardizer
if __name__ == "__main__":
    mu, std = fit_standardizer([0.0, 2.0])
    print({"mu": mu, "std": std, "test_transformed": transform_standardizer([4.0], mu, std)})
