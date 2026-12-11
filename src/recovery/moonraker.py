"""Read-only Moonraker HTTP adapter; no motion or print commands."""
import json
from urllib.request import Request, urlopen
from urllib.parse import quote, urlsplit

class Moonraker:
    def __init__(self, base="http://127.0.0.1:7125", api_key=None):
        parsed = urlsplit(base)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.query or parsed.fragment or parsed.username:
            raise ValueError("Invalid Moonraker URL")
        self.base = base.rstrip("/")
        self.headers = {"X-Api-Key": api_key} if api_key else {}

    def _get(self, path):
        return urlopen(Request(self.base + path, headers=self.headers), timeout=10)

    def status(self):
        with self._get("/printer/objects/query?print_stats&virtual_sdcard&gcode_move&toolhead") as response:
            return json.load(response)["result"]["status"]

    def recovery_status(self):
        with self._get("/printer/objects/query?print_stats&virtual_sdcard&save_variables") as response:
            return json.load(response)["result"]["status"]

    def download(self, filename):
        parts = filename.split("/")
        if any(p in ("", ".", "..") or "\\" in p for p in parts):
            raise ValueError("Invalid G-code path")
        return self._get("/server/files/gcodes/" + "/".join(quote(p, safe="") for p in parts))
