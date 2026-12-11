import io
import hashlib
import tempfile
import unittest
from pathlib import Path
from recovery.checkpoint import Checkpoint, Store
from recovery.discovery import active_filename, fingerprint, verify_original
from recovery.moonraker import Moonraker

class Fake:
    def status(self):
        return {"print_stats":{"state":"printing","filename":"part.gcode"}}
    def download(self, name):
        return io.BytesIO(b"G90\n")

class Foundation(unittest.TestCase):
    def test_discovery(self):
        self.assertEqual(active_filename(Fake()), "part.gcode")
        self.assertEqual(fingerprint(Fake(), "part.gcode"), hashlib.sha256(b"G90\n").hexdigest())
    def test_store(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(Path(d)/"state.json")
            for n in (1,2,3):
                s.save(Checkpoint("job","part.gcode",fingerprint(Fake(),"part.gcode"),n,n*.2,"example"))
            self.assertEqual([p.layer for p in s.read()], [3,2])
            self.assertTrue(verify_original(Fake(),s.read()[0]))
            with self.assertRaises(ValueError):
                s.save(Checkpoint("job","part.gcode","a"*64,4,.8,"example"))
    def test_path(self):
        with self.assertRaises(ValueError):
            Moonraker().download("../secret")

if __name__ == "__main__":
    unittest.main()
