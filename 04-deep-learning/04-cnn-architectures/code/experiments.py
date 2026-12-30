from .fundamentals import conv2d_output_size
from .implementation import conv2d_valid
if __name__ == "__main__":
    print({"out_h": conv2d_output_size(224, 7, 3, 2), "conv": conv2d_valid([[1,2,3],[4,5,6],[7,8,9]], [[1,0],[0,1]])})
