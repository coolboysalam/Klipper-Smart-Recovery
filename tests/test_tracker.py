import io
import tempfile
import unittest
from pathlib import Path
from recovery.checkpoint import Store
from recovery.tracker import Tracker, index_file

class Fake:
    state = "standby"
    layer = 1
    data = b"; CHANGE_LAYER\n; Z_HEIGHT: 0.2\nG1 Z0.6\n; CHANGE_LAYER\n; Z_HEIGHT: 0.48\n; CHANGE_LAYER\n; Z_HEIGHT: 0.76\n"
    def status(self):
        return {"print_stats":{"state":self.state,"filename":"part.gcode","info":{"current_layer":self.layer,"total_layer":3}}}
    def download(self, name):
        return io.BytesIO(self.data)

class TrackerTests(unittest.TestCase):
    def test_index(self):
        _, heights = index_file(Fake(), "part.gcode")
        self.assertEqual(heights, {1:.2,2:.48,3:.76})
    def test_tracking(self):
        with tempfile.TemporaryDirectory() as d:
            f = Fake()
            store = Store(Path(d)/"state.json")
            t = Tracker(f, store)
            t.poll()
            f.state = "printing"
            self.assertEqual(t.poll().layer, 1)
            self.assertIsNone(t.poll())
            f.layer = 2
            t.poll()
            f.layer = 3
            t.poll()
            self.assertEqual([c.layer for c in store.read()], [3,2])
            self.assertIsNone(Tracker(f,store).poll())
            self.assertEqual(store.read()[0].layer,3)
    def test_missing_markers(self):
        f = Fake()
        f.data = b"G1 Z1\n"
        with self.assertRaises(ValueError):
            index_file(f,"part.gcode")
    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            f = Fake()
            f.data = b";LAYER_CHANGE\n;Z:0.2\n"
            t = Tracker(f, Store(Path(d)/"state.json"))
            t.poll()
            f.state = "printing"
            with self.assertRaises(ValueError):
                t.poll()
