"""Export a separate, non-executable JSON review artifact."""
import json
from pathlib import Path
import os

def export_plan(plan, destination):
    path=Path(destination)
    if not path.name.endswith(".recovery.json"):
        raise ValueError("Use .recovery.json extension")
    if plan.executable:
        raise ValueError("Executable plans are not supported")
    payload=json.dumps(plan.manifest(),ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    # Exclusive creation: never overwrite an existing file.
    with path.open("x",encoding="utf-8") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    return path
