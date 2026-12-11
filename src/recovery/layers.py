"""Nominal layer geometry from explicit slicer events, not physical Z."""
from dataclasses import dataclass
import math
from .parser import nominal_z

@dataclass(frozen=True)
class Layer:
    index: int
    z: float
    thickness: float | None

def layer_table(analysis):
    result=[]
    previous=None
    for n,z in sorted(analysis.heights.items()):
        if type(n) is not int or n<0 or not math.isfinite(z) or z<=0:
            raise ValueError("Invalid layer height")
        if previous is not None and z<=previous.z:
            raise ValueError("Non-increasing nominal Z; unsupported print layout")
        thickness=z if n==0 and previous is None else (z-previous.z if previous is not None and n==previous.index+1 else None)
        previous=Layer(n,z,thickness)
        result.append(previous)
    return result

def resolve(analysis,index,first=None,regular=None,manual=False):
    if type(index) is not int or index<0:
        raise ValueError("Invalid layer index")
    rows=layer_table(analysis)
    for row in rows:
        if row.index==index:
            return {"z":row.z,"thickness":row.thickness,"source":"gcode_event","physical_verified":False}
    if rows or not manual or first is None or regular is None:
        raise ValueError("Layer missing; cannot infer variable height")
    return {"z":nominal_z(index,first,regular),"thickness":first if index==0 else regular,"source":"manual_fixed_height","physical_verified":False}
