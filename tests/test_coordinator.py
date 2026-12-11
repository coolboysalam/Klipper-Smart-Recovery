import io
import tempfile
import unittest
from recovery.coordinator import prepare
from recovery.bound_lookup import lookup

class Client:
    def download(self,name):
        return io.BytesIO(b"RECOVERY_CHECKPOINT LAYER=0 Z=0.2\n")

class CoordinatorTests(unittest.TestCase):
    def test_repeat_and_lookup(self):
        with tempfile.TemporaryDirectory() as d:
            a,p=prepare(Client(),"a.gcode",d)
            b,q=prepare(Client(),"a.gcode",d)
            self.assertNotEqual(a.job_id,b.job_id)
            self.assertEqual(a.sha256,b.sha256)
            self.assertTrue(p.exists() and q.exists())
            r=lookup(Client(),d,dict(version=2,status="active",job_id=a.job_id,current=[0,.2],previous=[]))
            self.assertEqual(r["job_id"],a.job_id)
            self.assertFalse(r["executable"])
    def test_invalid_path(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): prepare(Client(),"../a.gcode",d)
    def test_missing_token(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                lookup(Client(),d,dict(job_id="a"*32))
