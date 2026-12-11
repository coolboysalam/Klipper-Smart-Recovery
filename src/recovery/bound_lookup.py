"""Resolve a saved macro token to its own prepared identity, on demand."""
import re
from pathlib import Path
from .recovery_lookup import load_identity
from .binding import validate_binding

def lookup(client,directory,state):
    token=state.get("job_id")
    if not isinstance(token,str) or not re.fullmatch("[0-9a-f]{32}",token):
        raise ValueError("Invalid checkpoint token")
    identity=load_identity(Path(directory)/(token+".json"))
    return validate_binding(client,identity,state)
