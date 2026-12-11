import unittest
from unittest.mock import patch
from recovery.api import review

class ApiTests(unittest.TestCase):
    @patch("recovery.api.discover")
    def test_discovery(self,discover):
        discover.return_value={"executable":False}
        self.assertEqual(review(None,None,"/api/discover",{}),{"executable":False})
    @patch("recovery.api.discover")
    @patch("recovery.api.verified_bytes")
    def test_reject_other_layer(self,verified,discover):
        discover.return_value=dict(job_id="a",filename="a.gcode",sha256="a"*64,current=[0,.2],previous=[])
        verified.return_value=b""
        with self.assertRaises(ValueError):
            review(None,None,"/api/matches",{"layer":["9"]})
