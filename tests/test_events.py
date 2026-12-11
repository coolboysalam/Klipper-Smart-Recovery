import io
import unittest
from recovery.events import EventTracker

class Client:
    def download(self, name):
        return io.BytesIO(b"G90")

class EventsTests(unittest.TestCase):
    def setUp(self):
        self.saved=[]
        self.t=EventTracker(Client(),self.saved.append)
    def test_start(self):
        self.t.update({"state":"standby","filename":""})
        self.t.notification({"method":"notify_status_update","params":[{"print_stats":{"state":"printing","filename":"a.gcode"}},1]})
        self.assertEqual(len(self.saved),1)
        self.t.update({"state":"paused"})
        self.t.update({"state":"printing"})
        self.assertEqual(len(self.saved),1)
    def test_attach_active(self):
        self.t.update({"state":"printing","filename":"a.gcode"})
        self.assertFalse(self.saved)
    def test_disconnect(self):
        self.t.update({"state":"standby"})
        self.t.disconnect()
        self.t.update({"state":"printing","filename":"a.gcode"})
        self.assertFalse(self.saved)
