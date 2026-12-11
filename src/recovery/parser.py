"""Offline conservative linear G-code analysis; never executes commands."""
from dataclasses import dataclass
import math
import re

WORD = re.compile(r"([A-Z])\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))", re.I)
EVENT = re.compile(r"RECOVERY_CHECKPOINT\s+LAYER=(\d+)\s+Z=([+-]?(?:\d+(?:\.\d*)?|\.\d+))", re.I)

@dataclass(frozen=True)
class Move:
    line: int
    layer: int | None
    start: tuple
    end: tuple
    extrusion: float | None
    feed: float | None

@dataclass
class Analysis:
    moves: list
    heights: dict
    warnings: list

def analyze(text):
    xyz = [None, None, None]
    e = None
    absolute = True
    e_absolute = True
    feed = None
    layer = None
    heights = {}
    moves, warnings = [], []
    for line_no, raw in enumerate(text.splitlines(), 1):
        code = raw.split(";",1)[0].strip().upper()
        if not code:
            continue
        event = EVENT.fullmatch(code)
        if event:
            n, z = int(event[1]), float(event[2])
            if not math.isfinite(z) or z < 0 or (layer is not None and n <= layer):
                raise ValueError(f"Invalid layer event at {line_no}")
            layer = n
            heights[n] = z
            continue
        words = list(WORD.finditer(code))
        if not words or words[0].start() != 0 or words[0][1].upper() not in ("G","M") or not words[0][2].isdigit():
            warnings.append((line_no, "Uninterpreted command"))
            xyz, e, feed = [None]*3, None, None
            continue
        cmd = words[0][1].upper()+str(int(words[0][2]))
        if cmd not in ("G0","G1","G90","G91","G92","M82","M83"):
            warnings.append((line_no, "Unsupported command: "+cmd))
            # Unknown macros/commands may change modal state; no safe resume claim.
            if cmd.startswith("G") or cmd not in ("M104","M109","M140","M190","M106","M107","M400"):
                xyz, e, feed = [None]*3, None, None
            continue
        if WORD.sub("",code).strip():
            raise ValueError(f"Malformed command at {line_no}")
        pairs = [(m[1].upper(),float(m[2])) for m in words[1:]]
        p = dict(pairs)
        if len(p)!=len(pairs) or any(not math.isfinite(v) for v in p.values()):
            raise ValueError(f"Invalid parameters at {line_no}")
        if cmd in ("G90","G91","M82","M83"):
            if p: raise ValueError(f"Unexpected parameters at {line_no}")
            if cmd in ("G90","G91"): absolute = cmd=="G90"
            else: e_absolute = cmd=="M82"
            continue
        if set(p)-set("XYZEF" if cmd!="G92" else "XYZE"):
            raise ValueError(f"Unsupported parameters at {line_no}")
        if cmd=="G92":
            if not p:
                raise ValueError(f"Unsupported bare G92 at {line_no}")
            for i,a in enumerate("XYZ"):
                if a in p: xyz[i]=p[a]
            if "E" in p: e=p["E"]
            continue
        start=tuple(xyz)
        for i,a in enumerate("XYZ"):
            if a in p:
                xyz[i]=p[a] if absolute else (None if xyz[i] is None else xyz[i]+p[a])
        delta=0.0
        if "E" in p:
            if absolute and e_absolute:
                delta=None if e is None else p["E"]-e
                e=p["E"]
            else:
                delta=p["E"]
                e=None if e is None else e+delta
        if "F" in p: feed=p["F"]
        moves.append(Move(line_no,layer,start,tuple(xyz),delta,feed))
    return Analysis(moves,heights,warnings)

def nominal_z(layer, first, regular):
    if type(layer) is not int or layer < 0 or not all(math.isfinite(v) and v>0 for v in (first,regular)):
        raise ValueError("Invalid zero-based layer or height")
    return first+layer*regular
