"""One-shot Moonraker WebSocket subscription, using an injected transport."""
import json

def listen(socket, tracker):
    """Socket must implement send/recv; caller owns authentication and reconnect."""
    tracker.disconnect()
    try:
        socket.send(json.dumps({"jsonrpc":"2.0","method":"printer.objects.subscribe","params":{"objects":{"print_stats":["state","filename"]}},"id":1}))
        initialized=False
        while True:
            raw=socket.recv()
            if not raw:
                return
            msg=json.loads(raw)
            if msg.get("id")==1:
                if "error" in msg: raise RuntimeError("Subscription rejected")
                tracker.update(msg["result"]["status"]["print_stats"])
                initialized=True
            elif initialized:
                tracker.notification(msg)
    finally:
        tracker.disconnect()
