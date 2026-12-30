from .implementation import mlp_forward
if __name__ == "__main__":
    layers = [([[1.0, 1.0], [1.0, 1.0]], [-0.5, -1.0]), ([[1.0], [-2.0]], [0.0])]
    print({str(pt): mlp_forward(list(pt), layers)[0] for pt in [(0,0), (0,1), (1,0), (1,1)]})
