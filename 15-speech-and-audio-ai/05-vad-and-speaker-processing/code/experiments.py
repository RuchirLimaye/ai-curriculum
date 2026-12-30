from .fundamentals import energy_vad
from .implementation import cosine_verify
if __name__ == "__main__":
    print({"vad": energy_vad([[0.001, -0.001], [0.2, -0.2]]), "verify": cosine_verify([1.0, 0.0], [0.9, 0.1])})
