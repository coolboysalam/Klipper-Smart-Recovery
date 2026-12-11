import unittest
from recovery.parser import analyze, nominal_z

class ParserTests(unittest.TestCase):
    def test_linear(self):
        a=analyze("G90\nM82\nG92 E0\nG1 X0 Y0 Z0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2\nG1 X10 E2 F600\nM83\nG1 Y10 E0.5")
        self.assertEqual(a.moves[-2].start,(0,0,.2))
        self.assertEqual(a.moves[-2].extrusion,2)
        self.assertEqual(a.moves[-1].extrusion,.5)
        self.assertEqual(a.heights,{0:.2})
    def test_unknown_arc(self):
        a=analyze("G2 X10 Y10 I5 J0")
        self.assertTrue(a.warnings)
        self.assertFalse(a.moves)
    def test_z(self):
        self.assertAlmostEqual(nominal_z(2,.2,.28),.76)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            analyze("RECOVERY_CHECKPOINT LAYER=0 Z=0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2")
