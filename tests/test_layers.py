import unittest
from recovery.parser import analyze
from recovery.layers import resolve,layer_table

class LayerTests(unittest.TestCase):
    def test_adaptive(self):
        a=analyze("RECOVERY_CHECKPOINT LAYER=0 Z=0.2\nRECOVERY_CHECKPOINT LAYER=1 Z=0.48\nRECOVERY_CHECKPOINT LAYER=2 Z=0.6")
        self.assertAlmostEqual(resolve(a,2)["thickness"],.12)
        self.assertEqual(resolve(a,2)["z"],.6)
        with self.assertRaises(ValueError): resolve(a,3,.2,.2,True)
    def test_gap(self):
        a=analyze("RECOVERY_CHECKPOINT LAYER=0 Z=0.2\nRECOVERY_CHECKPOINT LAYER=2 Z=0.6")
        self.assertIsNone(layer_table(a)[1].thickness)
    def test_manual(self):
        a=analyze("")
        self.assertAlmostEqual(resolve(a,2,.2,.28,True)["z"],.76)
        with self.assertRaises(ValueError): resolve(a,2)
    def test_nonmonotonic(self):
        a=analyze("RECOVERY_CHECKPOINT LAYER=0 Z=0.2\nRECOVERY_CHECKPOINT LAYER=1 Z=0.1")
        with self.assertRaises(ValueError): layer_table(a)
