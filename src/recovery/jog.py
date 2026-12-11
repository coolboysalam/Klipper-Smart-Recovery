"""Offline jog preview in a verified logical coordinate frame."""
from dataclasses import dataclass
import math
from .safety import validate_z

STEPS=(0.01,0.1,1.0,10.0)

@dataclass(frozen=True)
class JogPreview:
    start: tuple
    target: tuple
    axis: str
    delta: float
    executable: bool = False

def preview_jog(position, axis, direction, step, bounds, z, homed_axes, frame_confirmed=False):
    if axis not in ("X","Y","Z") or direction not in (-1,1) or step not in STEPS:
        raise ValueError("Invalid jog selection")
    if not frame_confirmed or not set("xyz").issubset(set(homed_axes.lower())):
        raise ValueError("Verified frame and all axes required")
    safe=validate_z(z,bounds)
    if not bounds.contains(position):
        raise ValueError("Invalid start position")
    target=list(position)
    target["XYZ".index(axis)]+=direction*step
    if not bounds.contains(target):
        raise ValueError("Jog exceeds machine bounds")
    if axis in ("X","Y") and position[2]<safe:
        raise ValueError("XY jog below clearance plane")
    if axis=="Z" and target[2]<safe:
        raise ValueError("Below-clearance approach requires separate validation")
    return JogPreview(tuple(position),tuple(target),axis,direction*step)
