"""Offline recovery safety checks. Does not authorize physical motion."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Bounds:
    minimum: tuple
    maximum: tuple

    def __post_init__(self):
        if len(self.minimum)!=3 or len(self.maximum)!=3 or not all(math.isfinite(v) for v in (*self.minimum,*self.maximum)) or any(a>=b for a,b in zip(self.minimum,self.maximum)):
            raise ValueError("Invalid machine bounds")

    def contains(self, point):
        return len(point)==3 and all(math.isfinite(v) and a<=v<=b for v,a,b in zip(point,self.minimum,self.maximum))

@dataclass(frozen=True)
class ZRecovery:
    mode: str
    nominal_z: float
    actual_z: float
    safe_z: float
    obstacle_top: float
    clearance: float
    reference_confirmed: bool = False
    mechanism_confirmed: bool = False

def validate_z(z,bounds):
    if z.mode not in ("retained","lost"):
        raise ValueError("Invalid Z recovery mode")
    if not all(math.isfinite(v) for v in (z.nominal_z,z.actual_z,z.safe_z,z.obstacle_top,z.clearance)):
        raise ValueError("Invalid Z values")
    if z.clearance<=0:
        raise ValueError("Positive clearance required")
    if not all(bounds.minimum[2]<=v<=bounds.maximum[2] for v in (z.nominal_z,z.actual_z,z.safe_z,z.obstacle_top)):
        raise ValueError("Z outside bounds")
    if z.safe_z < max(z.actual_z,z.nominal_z,z.obstacle_top+z.clearance):
        raise ValueError("Insufficient clearance")
    if not z.reference_confirmed or not z.mechanism_confirmed:
        raise ValueError("Physical reference and mechanism require confirmation")
    return z.safe_z

def suggested_z(mode, nominal_z):
    if mode=="retained" and math.isfinite(nominal_z):
        return nominal_z
    if mode=="lost":
        return None
    raise ValueError("Invalid Z recovery mode or height")
