import unittest
import math
from recovery.arcs import from_ij,project
from recovery.state import before_line

class ArcStateTests(unittest.TestCase):
    def test_ccw(self):
        a=from_ij((1,0),(0,1),-1,0,False)
        self.assertAlmostEqual(a.length,math.pi/2)
        self.assertAlmostEqual(project(a,1,1)[0][0],.5)
    def test_cw(self):
        a=from_ij((1,0),(0,-1),-1,0,True)
        self.assertAlmostEqual(project(a,1,-1)[0][0],.5)
    def test_full(self):
        a=from_ij((1,0),(1,0),-1,0,False)
        self.assertAlmostEqual(a.sweep,math.tau)
        self.assertEqual(len(project(a,1,0)),2)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            from_ij((1,0),(0,2),-1,0,False)
    def test_state(self):
        s=before_line("M104 S220\nM140 S60\nM106 S128\nM221 S95\nSET_PRESSURE_ADVANCE ADVANCE=0.035\nM104 S0",6)
        self.assertEqual(s.values["nozzle_target"],220)
        self.assertEqual(s.values["flow_percent"],95)
        self.assertAlmostEqual(s.values["pressure_advance"],.035)
