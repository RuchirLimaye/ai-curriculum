import unittest
from code.fundamentals import check_group_leakage
from code.implementation import class_weights_inverse_freq
class TestDatasetEng(unittest.TestCase):
    def test_leakage_and_weights(self):
        self.assertEqual(check_group_leakage({"v1", "v2"}, {"v2", "v3"}), ["v2"])
        w = class_weights_inverse_freq({"ok": 90, "defect": 10})
        self.assertGreater(w["defect"], w["ok"])

from code.implementation import select_active_learning_batch
class TestActiveLearning(unittest.TestCase):
    def test_entropy_selection(self):
        # [0.5, 0.5] has max entropy; [0.99, 0.01] has low entropy
        picked = select_active_learning_batch([[0.99, 0.01], [0.5, 0.5], [0.7, 0.3]], k=2)
        self.assertEqual(picked, [1, 2])
