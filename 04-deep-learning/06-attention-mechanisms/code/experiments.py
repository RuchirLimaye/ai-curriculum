from .implementation import scaled_dot_product_attention
if __name__ == "__main__":
    Q = [[1.0, 0.0], [0.0, 1.0]]
    print({"causal": scaled_dot_product_attention(Q, Q, [[10.0, 0.0], [0.0, 20.0]], causal=True)})
