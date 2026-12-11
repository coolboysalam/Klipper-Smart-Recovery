"""Read-only, loopback review API; no printer command endpoints."""
import json
import math
import os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
from .automatic import discover
from .identity import Identity, verified_bytes
from .parser import analyze
from .matcher import candidates
from .plan import build_plan
from .moonraker import Moonraker
from dataclasses import asdict

def review(client,jobs,path,query):
    found=discover(client,jobs)
    if path=="/api/discover":
        return found
    identity=Identity(found["job_id"],found["filename"],found["sha256"])
    data=verified_bytes(client,identity)
    layer=int(query["layer"][0])
    if layer not in [p[0] for p in (found["current"],found["previous"]) if p]:
        raise ValueError("Layer not in saved checkpoints")
    x,y=(float(query[k][0]) for k in ("x","y"))
    if not all(math.isfinite(v) for v in (x,y)):
        raise ValueError("Invalid coordinates")
    if path=="/api/matches":
        return {"matches":[asdict(c) for c in candidates(analyze(data.decode("utf-8-sig")),x,y,layer)],"executable":False}
    if path=="/api/plan":
        return build_plan(data,identity,layer,x,y,int(query["line"][0]),float(query.get("overlap",["0"])[0])).manifest()
    raise ValueError("Unknown endpoint")

def handler(client,jobs,web):
    web=Path(web)
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host")!="127.0.0.1:8765":
                self.send_error(403)
                return
            u=urlsplit(self.path)
            assets={"/":"index.html","/index.html":"index.html","/dashboard.js":"dashboard.js","/dashboard.css":"dashboard.css","/viewer.html":"viewer.html","/integration.js":"integration.js"}
            if u.path in assets:
                try:
                    p=web/assets[u.path]
                    body=p.read_bytes()
                except OSError:
                    self.send_error(404)
                    return
                mime={".html":"text/html",".js":"application/javascript",".css":"text/css"}[p.suffix]
                self.reply(200,body,mime)
            elif u.path in ("/api/discover","/api/matches","/api/plan"):
                try:
                    result=review(client,jobs,u.path,parse_qs(u.query,max_num_fields=8))
                    self.reply(200,json.dumps(result,allow_nan=False).encode(),"application/json")
                except (ValueError,KeyError,IndexError,OSError,TypeError,RuntimeError):
                    self.reply(409,b'{"error":"review_unavailable"}',"application/json")
            else:
                self.send_error(404)
        def reply(self,status,body,mime):
            self.send_response(status)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cross-Origin-Resource-Policy","same-origin")
            self.end_headers()
            self.wfile.write(body)
    return Handler

def main():
    client=Moonraker(os.getenv("MOONRAKER_URL","http://127.0.0.1:7125"),os.getenv("MOONRAKER_API_KEY"))
    jobs=Path(os.getenv("KSR_JOBS_DIR",str(Path.home()/".local/state/klipper-smart-recovery/jobs")))
    web=Path(__file__).resolve().parents[2]/"web"
    HTTPServer(("127.0.0.1",8765),handler(client,jobs,web)).serve_forever()

if __name__=="__main__":
    main()
