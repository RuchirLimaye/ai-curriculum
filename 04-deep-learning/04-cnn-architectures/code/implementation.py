def conv2d_valid(img: list[list[float]], kernel: list[list[float]]) -> list[list[float]]:
    H, W = len(img), len(img[0])
    kH, kW = len(kernel), len(kernel[0])
    outH, outW = H - kH + 1, W - kW + 1
    if outH <= 0 or outW <= 0:
        raise ValueError("Kernel larger than image")
    return [[sum(img[i+ki][j+kj] * kernel[ki][kj] for ki in range(kH) for kj in range(kW)) for j in range(outW)] for i in range(outH)]
