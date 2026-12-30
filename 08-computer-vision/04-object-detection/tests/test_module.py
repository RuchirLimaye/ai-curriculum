import unittest
from code.fundamentals import box_iou, focal_loss
from code.implementation import nms

class TestObjDet(unittest.TestCase):
    def test_iou_boundaries_and_nms(self):
        self.assertAlmostEqual(box_iou((0,0,10,10), (0,0,10,10)), 1.0)
        self.assertAlmostEqual(box_iou((0,0,10,10), (20,20,30,30)), 0.0)
        self.assertAlmostEqual(box_iou((0,0,0,0), (0,0,0,0)), 0.0)
        self.assertAlmostEqual(box_iou((0,0,10,10), (5,0,15,10)), 1/3, places=5)
        self.assertLess(focal_loss(0.99), focal_loss(0.1))
        self.assertEqual(nms([(0,0,10,10), (0,0,10,10), (50,50,60,60)], [0.9, 0.8, 0.7], 0.5), [0, 2])
        self.assertEqual(nms([], [], 0.5), [])
