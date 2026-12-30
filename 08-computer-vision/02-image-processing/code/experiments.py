from .fundamentals import project_pinhole
from .implementation import apply_homography
if __name__ == "__main__":
    print({"uv": project_pinhole(1.0, 0.5, 2.0, 500, 500, 320, 240), "homog": apply_homography([[1,0,10],[0,1,20],[0,0,1]], 5, 7)})
