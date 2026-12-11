import unittest
import tempfile
import io
from recovery.coordinator import prepare
from recovery.automatic import discover

class Client:
    def __init__(self):
        self.state={}
        self.print_state="standby"
    def download(self,name):
        return io.BytesIO(b"RECOVERY_CHECKPOINT LAYER=0 Z=0.2\n")
    def recovery_status(self):
        return {"print_stats":{"state":self.print_state},"virtual_sdcard":{"is_active":False},"save_variables":{"variables":{"ksr_state":self.state}}}

class AutomaticTests(unittest.TestCase):
    def test_discover(self):
        with tempfile.TemporaryDirectory() as d:
            c=Client()
            i,_=prepare(c,"part.gcode",d)
            c.state=dict(version=2,status="active",job_id=i.job_id,current=[0,.2],previous=[])
            r=discover(c,d)
            self.assertEqual(r["filename"],"part.gcode")
            self.assertFalse(r["executable"])
            c.print_state="printing"
            with self.assertRaises(ValueError): discover(c,d)
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): discover(Client(),d)
