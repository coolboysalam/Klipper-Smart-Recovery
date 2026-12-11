"""Bind a recovery candidate to an independently recorded original file hash."""
from dataclasses import dataclass
import hashlib
import hmac
import re

@dataclass(frozen=True)
class Identity:
    job_id: str
    filename: str
    sha256: str

def verified_bytes(client, identity, max_bytes=128*1024*1024):
    if not identity.job_id or not identity.filename or not re.fullmatch(r"[0-9a-f]{64}", identity.sha256):
        raise ValueError("Invalid recorded identity")
    with client.download(identity.filename) as stream:
        data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError("File exceeds analysis limit")
    if not hmac.compare_digest(hashlib.sha256(data).hexdigest(), identity.sha256):
        raise ValueError("Original file changed")
    return data
