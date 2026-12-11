"""Read-only event service. Reconnect backoff is not layer polling."""
import os
import time
from urllib.parse import urlsplit, urlunsplit
from pathlib import Path
from .moonraker import Moonraker
from .events import EventTracker
from .event_store import save_identity
from .subscription import listen

def websocket_url(base):
    p=urlsplit(base)
    if p.scheme not in ("http","https") or not p.hostname or p.username or p.query or p.fragment:
        raise ValueError("Invalid Moonraker URL")
    return urlunsplit(("wss" if p.scheme=="https" else "ws",p.netloc,p.path.rstrip("/")+"/websocket","",""))

def run(base, path, api_key=None):
    import websocket
    client=Moonraker(base,api_key)
    tracker=EventTracker(client,lambda identity:save_identity(path,identity))
    delay=1
    while True:
        socket=None
        started=time.monotonic()
        try:
            socket=websocket.create_connection(websocket_url(base),header=["X-Api-Key: "+api_key] if api_key else [],timeout=10)
            socket.settimeout(None)
            listen(socket,tracker)
        except (OSError,ValueError,RuntimeError,KeyError,websocket.WebSocketException):
            tracker.disconnect()
        finally:
            if socket is not None: socket.close()
        if time.monotonic()-started>60: delay=1
        time.sleep(delay)
        delay=min(delay*2,60)

def main():
    run(os.environ.get("MOONRAKER_URL","http://127.0.0.1:7125"),
        Path(os.environ.get("KSR_IDENTITY_PATH",str(Path.home()/".local/state/klipper-smart-recovery/identity.json"))),
        os.environ.get("MOONRAKER_API_KEY"))

if __name__=="__main__":
    main()
