from .fundamentals import box_iou, focal_loss
from .implementation import nms
if __name__ == "__main__":
    print({"iou": round(box_iou((0,0,10,10),(5,0,15,10)), 4), "nms_keep": nms([(0,0,10,10),(1,0,11,10),(50,50,60,60)], [0.9,0.8,0.7])})
