"""Conservative Moonraker status event reducer; no polling or motion."""
from dataclasses import dataclass
from uuid import uuid4
from .identity import Identity
from .discovery import fingerprint

@dataclass
class EventTracker:
    client: object
    store: object
    state: str | None = None
    filename: str | None = None
    armed: bool = False

    def disconnect(self):
        self.state = self.filename = None
        self.armed = False

    def update(self, stats):
        old = self.state
        self.state = stats.get("state", self.state)
        self.filename = stats.get("filename", self.filename)
        if self.state in ("standby", "complete", "cancelled", "error"):
            self.armed = True
            return None
        if self.state != "printing" or old not in ("standby", "complete", "cancelled", "error") or not self.armed:
            return None
        self.armed = False
        if not self.filename:
            return None
        identity = Identity(str(uuid4()), self.filename, fingerprint(self.client, self.filename))
        self.store(identity)
        return identity

    def notification(self, message):
        if message.get("method") != "notify_status_update":
            return None
        params = message.get("params", [])
        if not params or not isinstance(params[0], dict):
            return None
        stats = params[0].get("print_stats")
        return self.update(stats) if isinstance(stats, dict) else None
