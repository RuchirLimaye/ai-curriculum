from .fundamentals import sinusoidal_pe
from .implementation import transformer_block_params
if __name__ == "__main__":
    print({"pe_pos1": sinusoidal_pe(1, 4), "params_768": transformer_block_params(768)})
