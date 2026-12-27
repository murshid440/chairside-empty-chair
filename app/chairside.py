"""Chairside: The Empty Chair That Panics Politely.
Edge companion for a barbershop: reacts to consented business events,
never sends anything without human approval. Stdlib only.
"""
import json, os
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, HTTPServer

FACES = {
 "calm":     ["  . .  ", "   _   ", "  \\_/  "],
 "buzzing":  ["  ^ ^  ", "   o   ", "  \\_/  "],
 "panic":    ["  O O  ", "   ~   ", "  /_\\  "],
 "waiting":  ["  - -  ", "   ?   ", "  ---  "],
 "proud":    ["  * *  ", "   v   ", "  \\_/  "],
 "droopy":   ["  . .  ", "   _   ", "  /_\\  "],
}
EVENTS = {
 "booking_confirmed": ("buzzing", "A chair just filled. Lovely."),
 "missed_call": ("panic", "Missed call! Drafting a polite text-back for approval."),
 "walk_in_queue": ("buzzing", "Queue forming. Kettle on."),
 "quiet_spell": ("droopy", "Quiet spell. Suggesting a review request draft."),
 "fully_booked": ("proud", "Fully booked. The chair is smug."),
 "no_show": ("droopy", "No-show. Drafting a kind rebook message."),
}

@dataclass
class Chair:
    mood: str = "calm"
    message: str = "Chair empty, calm, watching the door."
    pending: str | None = None
    log: list = field(default_factory=list)
    def event(self, name: str):
        if name not in EVENTS: raise ValueError(f"unknown event {name}")
        self.mood, self.message = EVENTS[name]
        self.pending = f"Draft for {name}: please approve before anything is sent." if name in ("missed_call","no_show","quiet_spell") else None
        if self.pending: self.mood = "waiting"
        self.log=(self.log+[name])[-50:]; return self.state()
    def decide(self, approve: bool):
        if not self.pending: return self.state()
        self.message = "Approved by human. (Demo: nothing actually sent.)" if approve else "Rejected by human. Draft binned."
        self.mood = "proud" if approve else "calm"; self.pending = None
        return self.state()
    def state(self):
        return {"mood": self.mood, "face": FACES[self.mood], "message": self.message,
                "pending_approval": self.pending, "events": self.log,
                "sends_without_approval": False}

chair = Chair()
PAGE = """<!doctype html><title>Chairside</title>
<body style="font-family:monospace;background:radial-gradient(circle at 50% 30%,#2a2118,#111);color:#f5e6c8;text-align:center;padding:2rem">
<style>@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}#f{animation:bob 2s ease-in-out infinite;text-shadow:0 0 24px #ffb347}button{background:#f5e6c8;border:0;border-radius:999px;padding:.6rem 1rem;cursor:pointer;font-family:monospace}</style>
<h1>🪑 The Empty Chair That Panics Politely</h1><pre id=f style="font-size:3rem"></pre>
<p id=m></p><p id=p></p>
<div id=b></div>
<button onclick="d(true)">Approve</button><button onclick="d(false)">Reject</button>
<script>
const ev=__EVENTS__; ev.forEach(e=>{let b=document.createElement('button');b.textContent=e;
b.onclick=()=>fetch('/event/'+e,{method:'POST'}).then(r=>r.json()).then(show);b.style.margin='.3rem';document.getElementById('b').append(b)});
function d(a){fetch('/decide/'+a,{method:'POST'}).then(r=>r.json()).then(show)}
function show(s){f.textContent=s.face.join('\\n');m.textContent=s.mood+': '+s.message;
p.textContent=s.pending_approval||'Nothing pending. Nothing sends without approval.'}
fetch('/state').then(r=>r.json()).then(show);
</script>""".replace("__EVENTS__", json.dumps(list(EVENTS)))

class H(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body=json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path=="/health": return self._json({"ok":True})
        if self.path=="/state": return self._json(chair.state())
        body=PAGE.encode(); self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        try:
            if self.path.startswith("/event/"): return self._json(chair.event(self.path[7:]))
            if self.path.startswith("/decide/"): return self._json(chair.decide(self.path[8:]=="true"))
        except ValueError as e: return self._json({"error":str(e)},400)
        return self._json({"error":"not found"},404)
    def log_message(self,*a): pass

if __name__=="__main__":
    port=int(os.environ.get("PORT","8080")); print(f"Chairside on :{port}",flush=True)
    HTTPServer(("0.0.0.0",port),H).serve_forever()
