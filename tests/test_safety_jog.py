import unittest
from recovery.safety import Bounds,ZRecovery,validate_z,suggested_z
from recovery.jog import preview_jog
from recovery.position import snapshot

class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.b=Bounds((0,0,0),(250,250,250))
        self.z=ZRecovery("retained",4.68,4.68,15,5,2,True,True)
    def test_z(self):
        self.assertEqual(validate_z(self.z,self.b),15)
        self.assertIsNone(suggested_z("lost",4.68))
    def test_jog(self):
        p=preview_jog((100,60,15),"X",1,.01,self.b,self.z,"xyz",True)
        self.assertAlmostEqual(p.target[0],100.01)
        self.assertFalse(p.executable)
    def test_low(self):
        with self.assertRaises(ValueError):
            preview_jog((100,60,5),"X",1,1,self.b,self.z,"xyz",True)
    def test_bounds(self):
        with self.assertRaises(ValueError):
            preview_jog((250,60,15),"X",1,1,self.b,self.z,"xyz",True)
    def test_unhomed(self):
        with self.assertRaises(ValueError):
            preview_jog((100,60,15),"X",1,1,self.b,self.z,"z",True)
    def test_snapshot(self):
        s=snapshot({"gcode_move":{"gcode_position":[1,2,3,0]},"toolhead":{"homed_axes":"xy"},"print_stats":{"state":"standby"}})
        self.assertEqual(s.logical_xyz,(1,2,3))
