"""Read-only layer visualization data; coordinates are logical, not physical."""
import math
from dataclasses import asdict
from .matcher import candidates

def layer_view(analysis, layer, nozzle=None, selected_line=None, fraction=None):
    if type(layer) is not int or layer not in analysis.heights:
        raise ValueError("Unknown layer")
    if nozzle is not None and (len(nozzle)!=2 or not all(math.isfinite(v) for v in nozzle)):
        raise ValueError("Invalid nozzle XY")
    if (selected_line is None)!=(fraction is None):
        raise ValueError("Selection requires line and fraction")
    if fraction is not None and (not math.isfinite(fraction) or not 0<=fraction<=1):
        raise ValueError("Invalid fraction")
    segments=[]
    skipped=0
    selected=False
    for m in analysis.moves:
        if m.layer!=layer: continue
        if m.arc is not None:
            skipped+=1
            continue
        if any(v is None or not math.isfinite(v) for v in (*m.start,*m.end)):
            skipped+=1
            continue
        a,b=m.start[:2],m.end[:2]
        if a==b: continue
        kind="unknown" if m.extrusion is None else ("extrusion" if m.extrusion>0 else "travel")
        def add(start,end,phase):
            if start!=end:
                segments.append(dict(line=m.line,start=start,end=end,kind=kind,phase=phase))
        if m.line==selected_line:
            if kind!="extrusion": raise ValueError("Selection is not positive-E motion")
            selected=True
            mid=tuple(u+(v-u)*fraction for u,v in zip(a,b))
            add(a,mid,"assumed_before")
            add(mid,b,"after")
        else:
            add(a,b,"unknown" if selected_line is None else ("assumed_before" if m.line<selected_line else "after"))
    if selected_line is not None and not selected:
        raise ValueError("Selected line unavailable")
    return dict(layer=layer,nominal_z=analysis.heights[layer],segments=segments,
                nozzle=nozzle,skipped=skipped,warnings=analysis.warnings,
                matches=[] if nozzle is None else [asdict(c) for c in candidates(analysis,*nozzle,layer)],
                executable=False)
