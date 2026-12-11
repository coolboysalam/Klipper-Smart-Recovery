"""Validate original-source lineage for repeated recovery previews."""
from dataclasses import dataclass
import re
import math

@dataclass(frozen=True)
class Origin:
    job_id: str
    sha256: str
    line: int
    fraction: float

def advance(origin, local_fraction):
    if not origin.job_id or not re.fullmatch("[0-9a-f]{64}",origin.sha256) or type(origin.line) is not int or origin.line<1 or not all(math.isfinite(v) and 0<=v<=1 for v in (origin.fraction,local_fraction)):
        raise ValueError("Invalid lineage")
    return Origin(origin.job_id,origin.sha256,origin.line,origin.fraction+(1-origin.fraction)*local_fraction)
