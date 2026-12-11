"""Atomic checkpoint persistence for a single writer."""
import json
import os
import tempfile
from pathlib import Path
from dataclasses import dataclass, asdict
import math

@dataclass(frozen=True)
class Checkpoint:
    print_id: str
    file_path: str
    file_sha256: str
    layer: int
    nominal_z: float
    recorded_at: str
    def __post_init__(self):
        if not self.print_id or not self.file_path or self.layer < 1 or not math.isfinite(self.nominal_z):
            raise ValueError("Invalid checkpoint")
        if len(self.file_sha256) != 64 or any(c not in "0123456789abcdef" for c in self.file_sha256):
            raise ValueError("Invalid SHA-256")

class Store:
    def __init__(self, path):
        self.path = Path(path)
    def read(self):
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if data["schema_version"] != 1:
            raise ValueError("Unsupported checkpoint schema")
        return [Checkpoint(**item) for item in data["checkpoints"]]
    def save(self, checkpoint):
        previous = self.read()
        if previous and previous[0].print_id == checkpoint.print_id:
            if (previous[0].file_path, previous[0].file_sha256) != (checkpoint.file_path, checkpoint.file_sha256):
                raise ValueError("Print identity mismatch")
            if checkpoint.layer < previous[0].layer:
                raise ValueError("Layer regression")
            previous = [p for p in previous if p.layer != checkpoint.layer]
        else:
            previous = []
        data = {"schema_version": 1, "checkpoints": [asdict(p) for p in [checkpoint, *previous][:2]]}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
            dfd = os.open(self.path.parent, os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
