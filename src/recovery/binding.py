"""Offline validation of an explicitly shared job token and layer checkpoint."""
import math
import re
from .identity import verified_bytes
from .parser import analyze

def validate_binding(client, identity, state):
    if not re.fullmatch(r"[0-9a-f]{32}",identity.job_id):
        raise ValueError("Invalid shared job token")
    if state.get("version")!=2 or state.get("status")!="active" or state.get("job_id")!=identity.job_id:
        raise ValueError("Checkpoint does not belong to active job")
    data=verified_bytes(client,identity)
    heights=analyze(data.decode("utf-8-sig")).heights
    def check(pair):
        if not isinstance(pair,(list,tuple)) or len(pair)!=2:
            raise ValueError("Missing checkpoint")
        n,z=pair
        if type(n) is not int or n not in heights or type(z) not in (int,float) or not math.isfinite(z) or abs(z-heights[n])>0.00001:
            raise ValueError("Checkpoint differs from original layer")
        return (n,z)
    current=check(state.get("current"))
    previous=state.get("previous",[])
    if previous:
        previous=check(previous)
        if previous[0]>=current[0]:
            raise ValueError("Invalid checkpoint order")
    return {"job_id":identity.job_id,"filename":identity.filename,"sha256":identity.sha256,
            "current":current,"previous":previous,"checkpoint_bound":True,"executable":False}
