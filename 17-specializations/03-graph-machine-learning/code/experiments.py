from .implementation import gcn_aggregate
if __name__ == "__main__":
    print({"gcn_agg": gcn_aggregate([[0, 1], [1, 0]], [[1.0, 0.0], [0.0, 2.0]])})
