"""Offline control proposals only. No transport, G-code dispatch or authorization."""
from dataclasses import dataclass
import math
from .safety import validate_z
from .jog import preview_jog

@dataclass(frozen=True)
class Proposal:
    action: str
    details: dict
    executable: bool = False

def home_xy(position,bounds,z,axes,*,homing_path_confirmed=False):
    safe=validate_z(z,bounds)
    if axes not in ("X","Y","XY") or not bounds.contains(position) or position[2]<safe or not homing_path_confirmed:
        raise ValueError("Unverified XY homing clearance or path")
    return Proposal("home_xy",{"axes":axes,"position":tuple(position),"safe_z":safe})

def manual_z(z,bounds):
    validate_z(z,bounds)
    return Proposal("manual_z",{"mode":z.mode,"nominal_z":z.nominal_z,"actual_z":z.actual_z,"safe_z":z.safe_z})

def jog(position,axis,direction,step,bounds,z,homed_axes,frame_confirmed=False):
    p=preview_jog(position,axis,direction,step,bounds,z,homed_axes,frame_confirmed)
    return Proposal("jog",{"start":p.start,"target":p.target})

def dry_run(points,bounds,z):
    safe=validate_z(z,bounds)
    points=tuple(tuple(p) for p in points)
    if not points or any(not bounds.contains(p) or p[2]<safe for p in points):
        raise ValueError("Dry run outside clearance envelope")
    return Proposal("dry_run",{"points":points,"extrusion":0})

def purge(amount,actual_temp,min_temp,max_amount,*,location_confirmed=False):
    if not all(math.isfinite(v) for v in (amount,actual_temp,min_temp,max_amount)) or not 0<amount<=max_amount or min_temp<=0 or actual_temp<min_temp or not location_confirmed:
        raise ValueError("Purge conditions not confirmed")
    return Proposal("purge",{"amount":amount,"actual_temp":actual_temp})
