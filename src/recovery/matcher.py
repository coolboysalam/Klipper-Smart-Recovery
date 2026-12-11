"""Offline XY projection onto candidate linear extrusion moves."""
from dataclasses import dataclass
import math
from .arcs import project
from .extruder import remaining

@dataclass(frozen=True)
class Candidate:
    line: int
    layer: int
    x: float
    y: float
    distance: float
    fraction: float
    length: float
    remaining_e: float
    end: tuple

def candidates(analysis, x, y, layer, radius=0.5, z_tolerance=0.02):
    if type(layer) is not int or layer < 0 or not all(math.isfinite(v) for v in (x,y,radius,z_tolerance)) or radius < 0 or z_tolerance < 0:
        raise ValueError("Invalid search parameters")
    if layer not in analysis.heights:
        raise ValueError("Unknown layer")
    z=analysis.heights[layer]
    out=[]
    for m in analysis.moves:
        if m.layer != layer or m.extrusion is None or not math.isfinite(m.extrusion) or m.extrusion <= 0:
            continue
        if any(v is None or not math.isfinite(v) for v in (*m.start,*m.end)):
            continue
        ax,ay,az=m.start
        bx,by,bz=m.end
        if max(abs(az-z),abs(bz-z)) > z_tolerance:
            continue
        if m.arc is not None:
            # At the center every arc point is equally distant: refuse selection.
            if math.dist((x,y),m.arc.center)<=1e-12:
                if m.arc.radius<=radius:
                    raise ValueError("Ambiguous arc center")
                continue
            for t,(px,py),distance in project(m.arc,x,y):
                if distance<=radius:
                    out.append(Candidate(m.line,layer,px,py,distance,t,m.arc.length,remaining(m.extrusion,t),m.end))
            continue
        dx,dy=bx-ax,by-ay
        length=math.hypot(dx,dy)
        if length <= 1e-9:
            continue
        t=max(0.,min(1.,((x-ax)*dx+(y-ay)*dy)/(length*length)))
        px,py=ax+t*dx,ay+t*dy
        distance=math.hypot(x-px,y-py)
        if distance <= radius:
            out.append(Candidate(m.line,layer,px,py,distance,t,length,remaining(m.extrusion,t),m.end))
    return sorted(out,key=lambda c:(c.distance,c.line))

def ambiguous(matches, tolerance=0.05):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Invalid ambiguity tolerance")
    return len(matches)>1 and matches[1].distance-matches[0].distance <= tolerance

def adjust_within_segment(candidate, overlap_mm):
    """Positive overlap moves backward; negative skips ahead. Never crosses a segment."""
    if not math.isfinite(overlap_mm):
        raise ValueError("Invalid overlap")
    t=candidate.fraction-overlap_mm/candidate.length
    if not 0 <= t <= 1:
        raise ValueError("Overlap crosses segment boundary")
    return t
