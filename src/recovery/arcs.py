"""Offline planar I/J arc geometry, independent of printer control."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Arc:
    center: tuple
    radius: float
    angle: float
    sweep: float
    clockwise: bool

    @property
    def length(self):
        return self.radius*self.sweep

    def point(self,t):
        if not 0 <= t <= 1:
            raise ValueError("Fraction outside arc")
        a=self.angle+(-1 if self.clockwise else 1)*self.sweep*t
        return (self.center[0]+self.radius*math.cos(a),self.center[1]+self.radius*math.sin(a))

def from_ij(start,end,i,j,clockwise,tolerance=0.01):
    if not all(math.isfinite(v) for v in (*start,*end,i,j,tolerance)) or tolerance<0:
        raise ValueError("Invalid arc")
    cx,cy=start[0]+i,start[1]+j
    r=math.hypot(i,j)
    if r<=1e-9 or abs(math.hypot(end[0]-cx,end[1]-cy)-r)>tolerance:
        raise ValueError("Inconsistent arc radius")
    a=math.atan2(start[1]-cy,start[0]-cx)
    b=math.atan2(end[1]-cy,end[0]-cx)
    sweep=((a-b) if clockwise else (b-a))%math.tau
    if start==end:
        sweep=math.tau
    elif sweep<=1e-12:
        raise ValueError("Degenerate arc")
    return Arc((cx,cy),r,a,sweep,clockwise)

def project(arc,x,y):
    """Return all equally nearest fractions (center is ambiguous)."""
    if not all(math.isfinite(v) for v in (x,y)):
        raise ValueError("Invalid point")
    dx,dy=x-arc.center[0],y-arc.center[1]
    if math.hypot(dx,dy)<=1e-12:
        raise ValueError("Arc center has no unique projection")
    a=math.atan2(dy,dx)
    offset=((arc.angle-a) if arc.clockwise else (a-arc.angle))%math.tau
    ts=[0.,1.]
    if offset<=arc.sweep:
        ts.append(offset/arc.sweep)
    results=[(t,arc.point(t),math.dist((x,y),arc.point(t))) for t in sorted(set(ts))]
    best=min(v[2] for v in results)
    return [v for v in results if abs(v[2]-best)<=1e-9]
