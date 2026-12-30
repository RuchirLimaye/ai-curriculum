from .implementation import fit_linear_gd
if __name__ == "__main__":
    xs, ys = [0.0, 1.0, 2.0, 3.0], [1.0, 3.0, 5.0, 7.0]
    print({"ols": fit_linear_gd(xs, ys, l2=0.0), "ridge": fit_linear_gd(xs, ys, l2=0.5)})
