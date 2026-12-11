"""Conservative read-only polling tracker. Layer observations are advisory."""
import hashlib
import logging
import math
import re
import time
import uuid
from datetime import datetime, timezone
from .checkpoint import Checkpoint

LOG = logging.getLogger(__name__)
MARKERS = {b";LAYER_CHANGE", b"; CHANGE_LAYER", b";CHANGE_LAYER"}
Z_MARKER = re.compile(rb"^;\s*(?:Z|Z_HEIGHT)\s*:\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*$")

def index_file(client, filename):
    """Index explicit slicer layer markers, not motion Z (which may be Z-hop)."""
    digest = hashlib.sha256()
    heights = {}
    layer = 0
    with client.download(filename) as stream:
        for raw in stream:
            digest.update(raw)
            line = raw.strip()
            if line in MARKERS:
                layer += 1
            elif layer:
                match = Z_MARKER.fullmatch(line)
                if match:
                    z = float(match.group(1))
                    if not math.isfinite(z) or z < 0:
                        raise ValueError("Invalid nominal layer Z")
                    if layer in heights and heights[layer] != z:
                        raise ValueError("Conflicting layer Z markers")
                    heights[layer] = z
    if not layer or len(heights) != layer:
        raise ValueError("Missing or unsupported layer markers")
    return digest.hexdigest(), heights

class Tracker:
    """One process, one writer. Never attach blindly to an existing print."""
    def __init__(self, client, store):
        self.client, self.store = client, store
        self.armed = False
        self.job = None
        self.last_layer = 0

    def poll(self):
        stats = self.client.status()["print_stats"]
        state = stats.get("state")
        if state in ("standby", "complete", "cancelled", "error"):
            self.armed = True
            self.job = None
            self.last_layer = 0
            return None
        if state not in ("printing", "paused"):
            return None
        filename = stats.get("filename")
        layer = (stats.get("info") or {}).get("current_layer")
        if not filename or type(layer) is not int or layer < 1:
            return None
        if self.job is None:
            if not self.armed or state != "printing":
                return None
            digest, heights = index_file(self.client, filename)
            # Recheck after potentially slow download.
            fresh = self.client.status()["print_stats"]
            if fresh.get("state") != "printing" or fresh.get("filename") != filename:
                self.armed = False
                return None
            layer = (fresh.get("info") or {}).get("current_layer")
            if type(layer) is not int or layer < 1:
                return None
            total = (fresh.get("info") or {}).get("total_layer")
            if type(total) is not int or total != len(heights):
                raise ValueError("Slicer layer count does not match Klipper")
            self.job = (uuid.uuid4().hex, filename, digest, heights)
            self.armed = False
        job_id, path, digest, heights = self.job
        if filename != path or layer < self.last_layer:
            self.job = None
            self.armed = False
            raise ValueError("Print identity or layer changed unexpectedly")
        if layer == self.last_layer:
            return None
        if layer not in heights:
            raise ValueError("Layer missing from G-code index")
        cp = Checkpoint(job_id, path, digest, layer, heights[layer],
                        datetime.now(timezone.utc).isoformat())
        self.store.save(cp)
        self.last_layer = layer
        return cp

    def run(self, interval=0.5):
        if not math.isfinite(interval) or interval < 0.1:
            raise ValueError("Polling interval must be >= 0.1 s")
        while True:
            try:
                cp = self.poll()
                if cp:
                    LOG.info("Observed layer %s", cp.layer)
            except Exception:
                # A disconnect can hide a new job. Require a fresh idle observation.
                self.job = None
                self.armed = False
                LOG.exception("Tracking suspended until idle is observed")
            time.sleep(interval)
