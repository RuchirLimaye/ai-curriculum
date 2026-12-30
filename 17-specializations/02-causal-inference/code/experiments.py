from .fundamentals import ate_ipw
if __name__ == "__main__":
    print({"ipw_ate": ate_ipw([1, 0], [10.0, 4.0], [0.5, 0.5])})
