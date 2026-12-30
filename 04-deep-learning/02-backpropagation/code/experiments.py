from .implementation import check_softmax_ce_grad
if __name__ == "__main__":
    print({"max_grad_err": check_softmax_ce_grad([1.2, -0.5, 0.3], 1)})
