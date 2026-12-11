"""Review explicit settings against operator-supplied machine limits."""
import math
from .control_preview import Proposal

def restore(settings,limits):
    keys=("nozzle_target","bed_target","fan_pwm","speed_percent","flow_percent","pressure_advance","feed")
    values={}
    missing=[]
    for key in keys:
        if key not in settings:
            missing.append(key)
            continue
        v=settings[key]
        if key not in limits or type(v) not in (int,float) or not math.isfinite(v):
            raise ValueError("Unverified setting: "+key)
        lo,hi=limits[key]
        if not all(math.isfinite(x) for x in (lo,hi)) or lo>hi or not lo<=v<=hi:
            raise ValueError("Setting outside limits: "+key)
        values[key]=v
    return Proposal("restore",{"values":values,"missing":missing,"runtime_verified":False})
