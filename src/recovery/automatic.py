"""On-demand discovery of a bound recovery candidate; never starts motion."""
from .bound_lookup import lookup

def discover(client, directory):
    status=client.recovery_status()
    stats=status.get("print_stats",{})
    sd=status.get("virtual_sdcard",{})
    if stats.get("state") not in ("standby","error","cancelled","complete") or sd.get("is_active") is not False:
        raise ValueError("Printer is not confirmed inactive")
    variables=status.get("save_variables",{}).get("variables",{})
    state=variables.get("ksr_state")
    if not isinstance(state,dict):
        raise ValueError("No saved recovery checkpoint")
    result=lookup(client,directory,state)
    # Recheck once after file verification; not a periodic loop.
    fresh=client.recovery_status()
    if fresh.get("print_stats",{}).get("state")!=stats.get("state") or fresh.get("virtual_sdcard",{}).get("is_active") is not False or fresh.get("save_variables",{}).get("variables",{}).get("ksr_state")!=state:
        raise ValueError("Printer state changed during discovery")
    return {**result,"physical_z_verified":False,"executable":False}
