"""Generate commented review text only, never executable G-code."""
import hashlib
import math
from .parser import analyze

def generate(data,plan):
    if hashlib.sha256(data).hexdigest()!=plan.original_sha256:
        raise ValueError("Original changed")
    a=analyze(data.decode("utf-8-sig"))
    moves=[m for m in a.moves if m.line==plan.source_line and m.layer==plan.layer]
    if len(moves)!=1 or not 0<=plan.fraction<=1:
        raise ValueError("Invalid source selection")
    m=moves[0]
    if m.extrusion is None or m.extrusion<=0:
        raise ValueError("No known positive extrusion")
    xy=m.arc.point(plan.fraction) if m.arc else tuple(u+(v-u)*plan.fraction for u,v in zip(m.start[:2],m.end[:2]))
    if math.dist(xy,plan.resume_xy)>1e-6 or abs(m.extrusion*(1-plan.fraction)-plan.remaining_e)>1e-6:
        raise ValueError("Plan geometry mismatch")
    lines=["; REVIEW ONLY - NOT A PRINT FILE",f"; Original source line: {m.line}",f"; Resume XY: {xy}",f"; Remaining commanded E: {plan.remaining_e:.8f}"]
    if m.arc:
        lines.append(f"; Arc center: {m.arc.center}; clockwise: {m.arc.clockwise}")
    lines.append("; Original suffix follows as comments only")
    lines.extend("; "+line for line in data.decode("utf-8-sig").splitlines()[m.line:])
    return "\n".join(lines)+"\n"
