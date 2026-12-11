"""Fail-closed review session. No live execution capability."""
from dataclasses import dataclass,field

@dataclass
class Session:
    stopped: bool=False
    proposals: list=field(default_factory=list)

    def add(self,proposal):
        if self.stopped or proposal.executable:
            raise RuntimeError("Review session blocked")
        self.proposals.append(proposal)

    def emergency_stop(self):
        # Local latch only: does not stop printer hardware.
        self.stopped=True
        self.proposals.clear()

    def resume(self):
        raise RuntimeError("Live resume disabled pending hardware validation")
