import unittest
import io
import hashlib
from recovery.identity import Identity
from recovery.binding import validate_binding

DATA=b"RECOVERY_CHECKPOINT LAYER=0 Z=0.2\nRECOVERY_CHECKPOINT LAYER=1 Z=0.4\n"
class Client:
    def download(self,name): return io.BytesIO(DATA)
class BindingTests(unittest.TestCase):
    def setUp(self):
        self.i=Identity("a"*32,"a.gcode",hashlib.sha256(DATA).hexdigest())
        self.s=dict(version=2,status="active",job_id="a"*32,current=[1,.4],previous=[0,.2])
    def test_match(self):
        r=validate_binding(Client(),self.i,self.s)
        self.assertTrue(r["checkpoint_bound"])
        self.assertFalse(r["executable"])
    def test_wrong_job(self):
        self.s["job_id"]="b"*32
        with self.assertRaises(ValueError): validate_binding(Client(),self.i,self.s)
    def test_wrong_height(self):
        self.s["current"]=[1,.5]
        with self.assertRaises(ValueError): validate_binding(Client(),self.i,self.s)
    def test_complete(self):
        self.s["status"]="complete"
        with self.assertRaises(ValueError): validate_binding(Client(),self.i,self.s)
