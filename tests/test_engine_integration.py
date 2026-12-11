import unittest
import hashlib
from recovery.parser import analyze
from recovery.extruder import before_move,remaining
from recovery.modal import snapshot
from recovery.plan import build_plan
from recovery.identity import Identity
from recovery.lineage import Origin,advance

class EngineTests(unittest.TestCase):
    def test_retraction(self):
        text="G90\nM83\nG1 X0 Y0 Z0.2\nG1 E-1\nG1 E0.4\nG1 X10 E2"
        a=analyze(text)
        self.assertAlmostEqual(before_move(a,6).debt,.6)
        self.assertFalse(snapshot(text,a,6)["runtime_verified"])
    def test_arc_plan(self):
        data=b"G90\nG17\nM83\nG1 X10 Y0 Z0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2\nG3 X0 Y10 I-10 J0 E2"
        i=Identity("job","a.gcode",hashlib.sha256(data).hexdigest())
        p=build_plan(data,i,0,7.0710678,7.0710678,6)
        self.assertAlmostEqual(p.fraction,.5)
        self.assertAlmostEqual(p.remaining_e,1)
        self.assertFalse(p.executable)
    def test_lineage(self):
        o=Origin("job","a"*64,10,.4)
        self.assertAlmostEqual(advance(o,.5).fraction,.7)
        with self.assertRaises(ValueError): advance(o,2)
    def test_remaining(self):
        self.assertEqual(remaining(2,1),0)
        with self.assertRaises(ValueError): remaining(2,-1)
