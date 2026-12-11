"""Advisory commanded extrusion debt; not physical filament position."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class ExtrusionState:
    debt: float | None
    net: float | None

def before_move(analysis,line):
    debt=0.0
    net=0.0
    # Unknown macros may retract or reset the extruder.
    if any(n<line for n,_ in analysis.warnings):
        return ExtrusionState(None,None)
    for m in analysis.moves:
        if m.line>=line: break
        e=m.extrusion
        if e is None or not math.isfinite(e):
            return ExtrusionState(None,None)
        net+=e
        debt=max(0.0,debt-e)
    return ExtrusionState(debt,net)

def remaining(extrusion,fraction):
    if not all(math.isfinite(v) for v in (extrusion,fraction)) or extrusion<0 or not 0<=fraction<=1:
        raise ValueError("Invalid extrusion or fraction")
    return extrusion*(1-fraction)
