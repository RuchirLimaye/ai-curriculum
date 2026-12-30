from .fundamentals import backproject_rgbd
from .implementation import integrate_odometry
if __name__ == "__main__":
    print({"pt_3d": backproject_rgbd(420, 240, 2.0, 500, 500, 320, 240), "odom": integrate_odometry(0, 0, 0, 1.0, 0.0, 0.5)})
