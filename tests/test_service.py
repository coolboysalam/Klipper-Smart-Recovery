import unittest
import tempfile
import io
import hashlib
from pathlib import Path
from recovery.service import websocket_url
from recovery.identity import Identity
from recovery.event_store import save_identity
from recovery.recovery_lookup import inspect_original

class Client:
    def download(self,name): return io.BytesIO(b"G90")

class ServiceTests(unittest.TestCase):
    def test_url(self):
        self.assertEqual(websocket_url("https://localhost:7125"),"wss://localhost:7125/websocket")
        with self.assertRaises(ValueError): websocket_url("http://user@localhost")
    def test_lookup(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"identity.json"
            save_identity(p,Identity("job","a.gcode",hashlib.sha256(b"G90").hexdigest()))
            self.assertFalse(inspect_original(Client(),p)["executable"])
            save_identity(p,Identity("job","a.gcode","0"*64))
            with self.assertRaises(ValueError): inspect_original(Client(),p)
