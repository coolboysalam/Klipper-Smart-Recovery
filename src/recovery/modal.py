"""Advisory modal snapshot with explicit uncertainty."""
from .state import before_line
from .extruder import before_move

def snapshot(text,analysis,line):
    state=before_line(text,line)
    e=before_move(analysis,line)
    return {"settings":state.values,"warnings":state.warnings,
            "retraction_debt":e.debt,"net_commanded_e":e.net,
            "runtime_verified":False,"executable":False}
