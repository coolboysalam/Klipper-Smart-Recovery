"""Extract explicit settings before a selected line; advisory only."""
import re
import math
from dataclasses import dataclass, field
from .parser import WORD

@dataclass
class PrintState:
    values: dict = field(default_factory=dict)
    warnings: list = field(default_factory=list)

def before_line(text,line):
    if type(line) is not int or line<1:
        raise ValueError("Invalid line")
    s=PrintState()
    for n,raw in enumerate(text.splitlines(),1):
        if n>=line: break
        code=raw.split(";",1)[0].strip().upper()
        if not code: continue
        pa=re.fullmatch(r"SET_PRESSURE_ADVANCE\s+ADVANCE=([0-9]+(?:\.[0-9]+)?)",code)
        if pa:
            s.values["pressure_advance"]=float(pa[1])
            continue
        words=list(WORD.finditer(code))
        if not words or words[0].start()!=0 or WORD.sub("",code).strip():
            s.warnings.append((n,"Unresolved command or macro"))
            continue
        cmd=words[0][1].upper()+words[0][2]
        pairs=[(w[1].upper(),float(w[2])) for w in words[1:]]
        p=dict(pairs)
        if len(p)!=len(pairs) or not all(math.isfinite(v) for v in p.values()):
            s.warnings.append((n,"Invalid parameters"))
            continue
        keys={"M104":"nozzle_target","M109":"nozzle_target","M140":"bed_target","M190":"bed_target","M106":"fan_pwm","M220":"speed_percent","M221":"flow_percent"}
        if cmd in keys:
            if set(p)=={"S"} and p["S"]>=0 and (cmd!="M106" or p["S"]<=255):
                s.values[keys[cmd]]=p["S"]
            elif cmd=="M106" and not p:
                s.values["fan_pwm"]=255.
            else:
                s.values.pop(keys[cmd],None)
                s.warnings.append((n,"Unsupported setting parameters"))
        elif cmd=="M107" and not p:
            s.values["fan_pwm"]=0.
        elif cmd in ("G90","G91","M82","M83") and not p:
            s.values["xyz_absolute" if cmd.startswith("G") else "e_absolute"]=cmd in ("G90","M82")
        elif cmd in ("G0","G1","G2","G3","G92"):
            if "F" in p and cmd!="G92": s.values["feed"]=p["F"]
        else:
            s.warnings.append((n,"Unresolved command: "+cmd))
    return s
