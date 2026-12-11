import unittest
import math
from recovery.parser import analyze
from recovery.matcher import candidates
from recovery.viewer import layer_view

class ArcParserTests(unittest.TestCase):
    def test_quarter(self):
        a=analyze("G90\nG17\nM83\nG1 X10 Y0 Z0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2\nG3 X0 Y10 I-10 J0 E2")
        m=a.moves[-1]
        self.assertAlmostEqual(m.arc.length,5*math.pi)
        self.assertEqual(m.extrusion,2)
        self.assertEqual(candidates(a,5,5,0),[])
        self.assertAlmostEqual(candidates(a,7.0710678,7.0710678,0)[0].fraction,.5)
        self.assertEqual(layer_view(a,0)["skipped"],1)
    def test_helix_rejected(self):
        a=analyze("G90\nG17\nG1 X10 Y0 Z0.2\nG3 X0 Y10 Z0.4 I-10 J0")
        self.assertTrue(a.warnings)
        self.assertEqual(len(a.moves),1)
