"""Atomic advisory identity record; not a layer checkpoint binding."""
from dataclasses import asdict
import json
import os
from pathlib import Path
import tempfile

def save_identity(path, identity):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".identity-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"version":1,"identity":asdict(identity),"checkpoint_bound":False}, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp,path)
        dfd=os.open(path.parent,os.O_RDONLY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    finally:
        if os.path.exists(temp): os.unlink(temp)
