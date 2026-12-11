"""Read persisted advisory identity; never authorize resume."""
import json
import re
from pathlib import Path
from .identity import Identity, verified_bytes

def load_identity(path):
    with Path(path).open(encoding="utf-8") as f:
        record=json.load(f)
    if record.get("version")!=1 or record.get("checkpoint_bound") is not False:
        raise ValueError("Unsupported identity record")
    identity=Identity(**record["identity"])
    if not all(isinstance(v,str) and v for v in (identity.job_id,identity.filename,identity.sha256)) or not re.fullmatch("[0-9a-f]{64}",identity.sha256):
        raise ValueError("Invalid identity")
    return identity

def inspect_original(client,path):
    identity=load_identity(path)
    data=verified_bytes(client,identity)
    return {"identity":identity,"size":len(data),"checkpoint_bound":False,"executable":False}
