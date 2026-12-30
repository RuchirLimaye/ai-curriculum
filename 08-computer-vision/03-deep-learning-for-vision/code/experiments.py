from .fundamentals import receptive_field
if __name__ == "__main__":
    print({"rf_2x3x3": receptive_field([(3,1),(3,1)]), "rf_strided": receptive_field([(3,2),(3,1)])})
