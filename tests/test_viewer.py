import unittest
from recovery.parser import analyze
from recovery.viewer import layer_view

class ViewerTests(unittest.TestCase):
    def setUp(self):
        self.a=analyze("G90\nM83\nG1 X0 Y0 Z0.2\nRECOVERY_CHECKPOINT LAYER=0 Z=0.2\nG1 X10 E2\nG1 Y5")
    def test_split(self):
        v=layer_view(self.a,0,(4,0),5,.4)
        self.assertEqual(v["segments"][0]["end"],(4,0))
        self.assertEqual(v["segments"][1]["phase"],"after")
        self.assertEqual(v["segments"][2]["kind"],"travel")
        self.assertEqual(v["matches"][0]["line"],5)
    def test_unknown(self):
        self.assertEqual(layer_view(self.a,0)["segments"][0]["phase"],"unknown")
    def test_invalid(self):
        with self.assertRaises(ValueError): layer_view(self.a,0,selected_line=6,fraction=.5)
