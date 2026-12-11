"""Read-only conversion of Moonraker status to a position snapshot."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class PositionSnapshot:
    logical_xyz: tuple
    homed_axes: str
    print_state: str

def snapshot(status):
    raw=status["gcode_move"]["gcode_position"]
    if len(raw)<3 or not all(math.isfinite(v) for v in raw[:3]):
        raise ValueError("Invalid logical position")
    axes=status["toolhead"]["homed_axes"]
    if not isinstance(axes,str) or set(axes)-set("xyz"):
        raise ValueError("Invalid homed axes")
    return PositionSnapshot(tuple(raw[:3]),axes,status["print_stats"]["state"])
