from .implementation import top_k_recommend
if __name__ == "__main__":
    print({"top2": top_k_recommend([0.8, 0.6], [[0.0, 1.0], [1.0, 0.0], [0.8, 0.6]], 2)})
