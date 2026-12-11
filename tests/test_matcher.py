import unittest
from recovery.parser import analyze
from recovery.matcher import candidates, ambiguous, adjust_within_segment

class MatcherTests(unittest.TestCase):
    def setUp(self):
        self.a=analyze("G90\nM83\nG1 X0 Y0 Z0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2\nG1 X10 E2\nG1 Y0.1\nG1 X0 E2\nG1 Z0.6\nG1 X10 E2")
    def test_projection(self):
        c=candidates(self.a,4,0,0)[0]
        self.assertAlmostEqual(c.fraction,.4)
        self.assertAlmostEqual(c.remaining_e,1.2)
        self.assertAlmostEqual(adjust_within_segment(c,1),.3)
    def test_ambiguity(self):
        self.assertTrue(ambiguous(candidates(self.a,4,.05,0)))
    def test_no_match(self):
        self.assertEqual(candidates(self.a,20,20,0),[])
    def test_z_filter(self):
        self.assertEqual(len(candidates(self.a,4,0,0)),2)
    def test_overlap_boundary(self):
        with self.assertRaises(ValueError):
            adjust_within_segment(candidates(self.a,4,0,0)[0],5)
