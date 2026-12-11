"""Prepare a unique job record before printing; no printer commands sent."""
import hashlib
import json
import os
from pathlib import Path
from uuid import uuid4
from dataclasses import asdict
from .identity import Identity
from .parser import analyze

def prepare(client, filename, directory, max_bytes=128*1024*1024):
    if not isinstance(filename,str) or not filename or any(p in ("",".","..") or "\\" in p for p in filename.split("/")):
        raise ValueError("Invalid filename")
    with client.download(filename) as stream:
        data=stream.read(max_bytes+1)
    if len(data)>max_bytes:
        raise ValueError("File exceeds analysis limit")
    analysis=analyze(data.decode("utf-8-sig"))
    if not analysis.heights:
        raise ValueError("No recovery layer events")
    identity=Identity(uuid4().hex,filename,hashlib.sha256(data).hexdigest())
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/(identity.job_id+".json")
    # Exclusive per-job record; no replacement of prior jobs.
    with path.open("x",encoding="utf-8") as f:
        json.dump({"version":1,"identity":asdict(identity),"checkpoint_bound":False},f)
        f.flush()
        os.fsync(f.fileno())
    fd=os.open(directory,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
    return identity,path

def review_start(identity):
    """Advisory token only; a trusted start integration must deliver it."""
    return {"job_id":identity.job_id,"filename":identity.filename,
            "sha256":identity.sha256,"executable":False}
