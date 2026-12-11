import hashlib
import tempfile
import unittest
from pathlib import Path
from recovery.identity import Identity
from recovery.plan import build_plan
from recovery.manifest import export_plan

class PlanTests(unittest.TestCase):
    def setUp(self):
        self.data=b"G90\nM83\nG1 X0 Y0 Z0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2\nG1 X10 E2\n"
        self.identity=Identity("job","part.gcode",hashlib.sha256(self.data).hexdigest())
    def test_overlap(self):
        p=build_plan(self.data,self.identity,0,4,0,5,1)
        self.assertAlmostEqual(p.resume_xy[0],3)
        self.assertAlmostEqual(p.remaining_e,1.4)
        self.assertFalse(p.executable)
    def test_changed(self):
        with self.assertRaises(ValueError):
            build_plan(self.data+b";changed",self.identity,0,4,0,5)
    def test_invalid_selection(self):
        with self.assertRaises(ValueError):
            build_plan(self.data,self.identity,0,4,0,99)
    def test_export(self):
        p=build_plan(self.data,self.identity,0,4,0,5)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"part.recovery.json"
            export_plan(p,path)
            with self.assertRaises(FileExistsError): export_plan(p,path)
            with self.assertRaises(ValueError): export_plan(p,Path(d)/"part.gcode")
