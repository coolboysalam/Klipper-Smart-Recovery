import unittest
from recovery.safety import Bounds,ZRecovery
from recovery.control_preview import home_xy,manual_z,jog,dry_run,purge
from recovery.restore_preview import restore
from recovery.execution_gate import Session

class ControlTests(unittest.TestCase):
    def setUp(self):
        self.b=Bounds((0,0,0),(250,250,250))
        self.z=ZRecovery("retained",4,4,10,5,5,True,True)
    def test_home(self):
        self.assertFalse(home_xy((20,20,10),self.b,self.z,"XY",homing_path_confirmed=True).executable)
        with self.assertRaises(ValueError): home_xy((20,20,4),self.b,self.z,"XY",homing_path_confirmed=True)
    def test_z_jog(self):
        self.assertEqual(manual_z(self.z,self.b).details["actual_z"],4)
        self.assertEqual(jog((20,20,10),"X",1,1,self.b,self.z,"xyz",True).details["target"],(21,20,10))
    def test_dry_purge(self):
        self.assertFalse(dry_run([(20,20,10)],self.b,self.z).executable)
        with self.assertRaises(ValueError): purge(2,20,170,5,location_confirmed=True)
    def test_restore_stop(self):
        p=restore({"fan_pwm":100},{"fan_pwm":(0,255)})
        s=Session()
        s.add(p)
        s.emergency_stop()
        with self.assertRaises(RuntimeError): s.add(p)
        with self.assertRaises(RuntimeError): s.resume()
