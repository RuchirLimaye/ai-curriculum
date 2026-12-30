import math
from .fundamentals import forward_kinematics_2link
if __name__ == "__main__":
    print({"fk_90deg": [round(v, 4) for v in forward_kinematics_2link(1.0, 1.0, 0.0, math.pi / 2)]})
