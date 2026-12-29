#!/usr/bin/env python3
"""
Hey Jarvis V4 - Phone + Mac app

One Jarvis everywhere. Run this on your Mac:

    python3 app.py            # Mac only: http://127.0.0.1:8765
    python3 app.py --lan      # phone too (same Wi-Fi), prints a private link

Open the link on your Mac or phone, add it to the home screen, and set
Jarvis up inside the app: wake name, response voice, reply style and
your own custom commands. The same brain, memory, notes and timetable
are shared because they all live in jarvis_data.json on your Mac.

Safety: the app binds to localhost by default. With --lan it requires a
random token in the link, so only someone with your exact link can use
it. Never share that link publicly.
"""
import contextlib
import io
import json
import secrets
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import jarvis

TOKEN = secrets.token_urlsafe(12)

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>Hey Jarvis</title>
<style>
body{background:#04121f;color:#cfefff;font-family:-apple-system,system-ui,sans-serif;
margin:0;padding:20px;text-align:center}
.orb{width:150px;height:150px;margin:24px auto;border-radius:50%;
border:3px solid #35c4ff;box-shadow:0 0 45px #35c4ff88,inset 0 0 45px #35c4ff55;
display:flex;align-items:center;justify-content:center;font-size:22px;color:#9fe6ff}
#log{text-align:left;max-width:640px;margin:16px auto;white-space:pre-wrap;
background:#07263d;border-radius:14px;padding:14px;min-height:120px}
input,select,button{font-size:17px;padding:12px;border-radius:12px;border:1px solid #35c4ff;
background:#07263d;color:#cfefff;margin:4px}
button{background:#0b4a73;cursor:pointer}
details{max-width:640px;margin:14px auto;text-align:left}
label{display:block;margin:10px 0 2px}
</style></head><body>
<h1>Hey Jarvis</h1>
<div class="orb" id="orb">Yes Boss</div>
<div>
<input id="cmd" size="28" placeholder="Boliye, kya karna hai?" autofocus>
<button onclick="send()">Send</button>
<button onclick="listen()">🎙 Speak</button>
</div>
<div>
<button onclick="quick('morning briefing')">Morning briefing</button>
<button onclick="quick('aaj ke lectures')">Aaj ke lectures</button>
<button onclick="quick('help')">Help</button>
</div>
<div id="log">Welcome Boss. Setup neeche hai, ya seedha command do.</div>
<details><summary><b>Setup — apna Jarvis banao</b></summary>
<label>Wake name</label><input id="wake" value="hey jarvis">
<label>Reply</label><input id="reply" value="Yes Boss">
<label>Response voice</label><select id="voice"></select>
<label>Voice speed</label><input id="rate" type="number" value="175">
<label>Custom command (phrase = action)</label>
<input id="custom" size="34" placeholder="study mode = note study time">
<br><button onclick="saveSetup()">Save setup</button>
<button onclick="previewVoice()">Preview voice</button>
</details>
<script>
const token = new URLSearchParams(location.search).get('token') || '';
const log = document.getElementById('log');
function show(text){ log.textContent = text; }
function speak(text){
  const u = new SpeechSynthesisUtterance(text.replace(/^JARVIS: /gm,'').slice(0,400));
  const v = speechSynthesis.getVoices().find(x => x.name === document.getElementById('voice').value);
  if(v) u.voice = v;
  u.rate = Math.min(2, Math.max(0.5, document.getElementById('rate').value / 175));
  speechSynthesis.speak(u);
}
async function run(command){
  show('Jarvis soch raha hai...');
  const r = await fetch('/api/command?token=' + token, {method:'POST',
    headers:{'Content-Type':'application/json'}, body:JSON.stringify({command})});
  const data = await r.json();
  show(data.reply); speak(data.reply);
}
function send(){ const c = document.getElementById('cmd'); if(c.value.trim()) run(c.value.trim()); c.value=''; }
function quick(c){ run(c); }
document.getElementById('cmd').addEventListener('keydown', e => { if(e.key==='Enter') send(); });
function listen(){
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR){ show('Is browser mein voice input nahi hai Boss, type karo.'); return; }
  const rec = new SR(); rec.lang = 'en-IN';
  rec.onresult = e => run(e.results[0][0].transcript);
  rec.start(); show('Sun raha hoon Boss...');
}
function loadVoices(){
  const sel = document.getElementById('voice'); sel.innerHTML='';
  speechSynthesis.getVoices().forEach(v => {
    const o = document.createElement('option'); o.value=o.textContent=v.name; sel.appendChild(o);
  });
}
speechSynthesis.onvoiceschanged = loadVoices; loadVoices();
async function saveSetup(){
  await run('set wake name ' + document.getElementById('wake').value);
  await run('set reply ' + document.getElementById('reply').value);
  await run('set voice rate ' + document.getElementById('rate').value);
  const custom = document.getElementById('custom').value.trim();
  if(custom) await run('add command ' + custom);
  show('Setup save ho gaya Boss. Ab bolo: ' + document.getElementById('wake').value);
}
function previewVoice(){ speak(document.getElementById('reply').value + '. Main Hey Jarvis hoon.'); }
</script></body></html>"""


def run_command(command):
    """Run one Jarvis command and return his reply as text."""
    data = jarvis.load_data()
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        jarvis.handle(command, data)
    jarvis.save_data(data)
    return buffer.getvalue().strip() or "Done Boss."


class Handler(BaseHTTPRequestHandler):
    lan_mode = False

    def _allowed(self):
        if not self.lan_mode:
            return True
        query = parse_qs(urlparse(self.path).query)
        return query.get("token", [""])[0] == TOKEN

    def do_GET(self):
        if not self._allowed():
            self.send_response(403); self.end_headers()
            self.wfile.write(b"Boss, ye link private hai.")
            return
        body = PAGE.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if not self._allowed() or urlparse(self.path).path != "/api/command":
            self.send_response(403); self.end_headers(); return
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        reply = run_command(str(payload.get("command", ""))[:500])
        body = json.dumps({"reply": reply}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    lan = "--lan" in sys.argv
    Handler.lan_mode = lan
    host = "0.0.0.0" if lan else "127.0.0.1"
    server = HTTPServer((host, 8765), Handler)
    print("Hey Jarvis app ready, Boss.")
    if lan:
        print("Phone par ye private link kholo (same Wi-Fi):")
        print(f"  http://<your-mac-ip>:8765/?token={TOKEN}")
        print("Link kisi ke saath share mat karna.")
    else:
        print("Mac par kholo: http://127.0.0.1:8765")
        print("Phone ke liye: python3 app.py --lan")
    server.serve_forever()


if __name__ == "__main__":
    main()
