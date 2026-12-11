"""Non-executable recovery manifest. No printer commands or upload."""
from dataclasses import dataclass, asdict
import hashlib
import hmac
import math
from .parser import analyze
from .matcher import candidates, adjust_within_segment
from .state import before_line
from .extruder import remaining as remaining_extrusion
from .modal import snapshot

@dataclass(frozen=True)
class RecoveryPlan:
    job_id: str
    original_path: str
    original_sha256: str
    layer: int
    source_line: int
    nominal_z: float
    resume_xy: tuple
    segment_end: tuple
    fraction: float
    remaining_e: float
    overlap_mm: float
    explicit_settings: dict
    blockers: tuple
    executable: bool = False

    def manifest(self):
        return asdict(self)

def build_plan(data, identity, layer, x, y, selected_line, overlap_mm=0.0):
    if not identity.job_id or not identity.filename:
        raise ValueError("Missing job identity")
    digest=hashlib.sha256(data).hexdigest()
    if not hmac.compare_digest(digest,identity.sha256):
        raise ValueError("Original file changed")
    if type(selected_line) is not int or selected_line<1:
        raise ValueError("Explicit candidate line required")
    text=data.decode("utf-8-sig",errors="strict")
    analysis=analyze(text)
    matches=candidates(analysis,x,y,layer)
    selected=[c for c in matches if c.line==selected_line]
    if len(selected)!=1:
        raise ValueError("Selected candidate not uniquely available")
    c=selected[0]
    m=next(m for m in analysis.moves if m.line==c.line)
    t=adjust_within_segment(c,overlap_mm)
    xy=m.arc.point(t) if m.arc is not None else tuple(a+(b-a)*t for a,b in zip(m.start[:2],m.end[:2]))
    remaining=remaining_extrusion(m.extrusion,t)
    if not all(math.isfinite(v) for v in (*xy,remaining)):
        raise ValueError("Invalid computed geometry")
    state=before_line(text,c.line)
    blockers=["PHYSICAL_Z_UNVERIFIED","COORDINATE_FRAME_UNVERIFIED",
              "MODAL_STATE_NOT_FULLY_RECONSTRUCTED","JOB_BINDING_NOT_AUTOMATED",
              "SAFE_APPROACH_NOT_VALIDATED","EXECUTABLE_GENERATOR_DISABLED"]
    if analysis.warnings: blockers.append("PARSER_WARNINGS")
    if state.warnings: blockers.append("STATE_WARNINGS")
    return RecoveryPlan(identity.job_id,identity.filename,digest,layer,c.line,
        analysis.heights[layer],xy,m.end,t,remaining,overlap_mm,
        {**state.values, "extrusion_snapshot":snapshot(text,analysis,c.line)},tuple(blockers))
