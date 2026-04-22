import http.server, json, threading, socket, os, queue, urllib.parse

# ── 状态 ──────────────────────────────────────────
state = {
    "phase": 0, "running": False, "going": False,
    "remaining": 0, "total": 0, "overtime": 0, "isOT": False, "mins": [7, 8]
}
state_lock = threading.Lock()
clients = []
clients_lock = threading.Lock()
timer_thread = None

def tick():
    import time
    while True:
        time.sleep(1)
        with state_lock:
            if not state["running"]: break
            if state["isOT"]: state["overtime"] += 1
            else:
                state["remaining"] -= 1
                if state["remaining"] <= 0:
                    state["remaining"] = 0; state["isOT"] = True; state["overtime"] = 0
        push_state()

def push_state():
    with state_lock: data = json.dumps(state)
    dead = []
    with clients_lock:
        for q in clients:
            try: q.put(data)
            except: dead.append(q)
        for q in dead: clients.remove(q)

def start_tick():
    global timer_thread
    if timer_thread and timer_thread.is_alive(): return
    timer_thread = threading.Thread(target=tick, daemon=True)
    timer_thread.start()

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try: s.connect(("8.8.8.8", 80)); return s.getsockname()[0]
    except: return "127.0.0.1"
    finally: s.close()

# ── 页面 ──────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_timer_html():
    path = os.path.join(BASE_DIR, "defense_timer_corner.html")
    with open(path, encoding="utf-8") as f: return f.read()

REMOTE_HTML = b"""<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>\xe9\x81\xa5\xe6\x8e\xa7\xe5\x99\xa8</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0e0e10;color:#f0f0ee;font-family:'Segoe UI',sans-serif;
  display:flex;flex-direction:column;align-items:center;justify-content:center;
  min-height:100vh;padding:24px 16px;gap:20px}
.time{font-family:monospace;font-size:72px;font-weight:300;letter-spacing:-2px;
  font-variant-numeric:tabular-nums;transition:color .3s}
.time.warn{color:#e89e2e}.time.danger,.time.ot{color:#e05252}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.4}}
.time.ot{animation:blink 1.1s infinite}
.phase{font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#5b7fff}
.phase.p2{color:#e89e2e}
.bar-wrap{width:100%;max-width:320px;height:3px;background:rgba(255,255,255,.1);border-radius:2px;overflow:hidden}
.bar{height:100%;background:#5b7fff;transition:width 1s linear,background .3s;border-radius:2px}
.bar.p2{background:#e89e2e}.bar.danger{background:#e05252}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:12px;width:100%;max-width:320px}
.btn{padding:18px 0;border-radius:10px;font-size:15px;font-weight:500;
  border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.06);
  color:rgba(240,240,238,.6);cursor:pointer;transition:all .15s;font-family:inherit}
.btn:active{transform:scale(.96);background:rgba(255,255,255,.14)}
.btn.start{background:rgba(91,127,255,.2);border-color:#5b7fff;color:#8aabff;grid-column:1/-1}
.btn.next{background:rgba(232,158,46,.15);border-color:#e89e2e;color:#e89e2e}
.status{font-size:11px;color:rgba(255,255,255,.25)}
</style></head><body>
<div class="phase" id="ph">\xe6\xb1\x87\xe6\x8a\xa5\xe9\x98\xb6\xe6\xae\xb5</div>
<div class="time" id="tm">--:--</div>
<div class="bar-wrap"><div class="bar" id="bar" style="width:100%"></div></div>
<div class="btns">
  <button class="btn start" id="bS" onclick="cmd('toggle')">\xe5\xbc\x80\xe5\xa7\x8b</button>
  <button class="btn next" onclick="cmd('next')">\xe4\xb8\x8b\xe4\xb8\x80\xe9\x98\xb6\xe6\xae\xb5</button>
  <button class="btn" onclick="cmd('reset')">\xe9\x87\x8d\xe7\xbd\xae</button>
</div>
<div class="status" id="st">\xe8\xbf\x9e\xe6\x8e\xa5\xe4\xb8\xad...</div>
<script>
function cmd(c){fetch('/cmd/'+c)}
function fmt(s){const a=Math.abs(s),m=Math.floor(a/60),sc=a%60;return(s<0?'+':'')+m+':'+String(sc).padStart(2,'0')}
const es=new EventSource('/events');
es.onmessage=e=>{
  const s=JSON.parse(e.data);
  const ph=document.getElementById('ph');
  ph.textContent=s.phase===0?'\xe6\xb1\x87\xe6\x8a\xa5\xe9\x98\xb6\xe6\xae\xb5':'\xe9\x97\xae\xe7\xad\x94\xe9\x98\xb6\xe6\xae\xb5';
  ph.className='phase'+(s.phase===1?' p2':'');
  const t=document.getElementById('tm'),bar=document.getElementById('bar');
  const pct=s.total>0?(s.remaining/s.total*100).toFixed(1):0;
  if(s.isOT){t.textContent=fmt(-s.overtime);t.className='time ot';bar.style.width='0%';bar.className='bar danger';}
  else{
    t.textContent=fmt(s.remaining);
    bar.style.width=(s.going?pct:100)+'%';
    bar.className='bar'+(s.phase===1?' p2':'')+(s.remaining<=60&&s.going?' danger':'');
    t.className='time'+(s.remaining<=60&&s.going?' danger':s.remaining<=s.total*.3&&s.going?' warn':'');
  }
  const bS=document.getElementById('bS');
  bS.textContent=s.running?'\xe6\x9a\x82\xe5\x81\x9c':(s.going?'\xe7\xbb\xa7\xe7\xbb\xad':'\xe5\xbc\x80\xe5\xa7\x8b');
  document.getElementById('st').textContent='\xe5\xb7\xb2\xe8\xbf\x9e\xe6\x8e\xa5 \u2713';
};
es.onerror=()=>document.getElementById('st').textContent='\xe8\xbf\x9e\xe6\x8e\xa5\xe6\x96\xad\xe5\xbc\x80\xef\xbc\x8c\xe9\x87\x8d\xe8\xaf\x95\xe4\xb8\xad...';
</script></body></html>"""

def qr_page_html(ip, port):
    url = f"http://{ip}:{port}/remote"
    # 简单文字提示页，不依赖任何库
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>遥控地址</title>
<style>body{{background:#0e0e10;color:#f0f0ee;font-family:'Segoe UI',sans-serif;
display:flex;flex-direction:column;align-items:center;justify-content:center;
min-height:100vh;gap:20px;padding:24px}}
.url{{font-size:22px;font-weight:500;color:#5b7fff;word-break:break-all;text-align:center}}
p{{color:rgba(255,255,255,.45);font-size:13px;text-align:center}}
.big{{font-size:48px;margin-bottom:-8px}}</style>
</head><body>
<div class="big">📱</div>
<p>手机浏览器输入以下地址打开遥控器<br>（需连接同一 WiFi）</p>
<div class="url">{url}</div>
<p style="margin-top:8px;font-size:11px;color:rgba(255,255,255,.2)">计时器显示页：http://{ip}:{port}/</p>
</body></html>""".encode("utf-8")

# ── HTTP Handler ──────────────────────────────────
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/timer"):
            body = get_timer_html().encode("utf-8")
            self.respond(200, "text/html; charset=utf-8", body)
        elif p == "/remote":
            self.respond(200, "text/html; charset=utf-8", REMOTE_HTML)
        elif p == "/qr":
            self.respond(200, "text/html; charset=utf-8", qr_page_html(get_local_ip(), PORT))
        elif p == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            q = queue.Queue()
            with clients_lock: clients.append(q)
            push_state()
            try:
                while True:
                    data = q.get(timeout=30)
                    self.wfile.write(f"data: {data}\n\n".encode())
                    self.wfile.flush()
            except: pass
            finally:
                with clients_lock:
                    if q in clients: clients.remove(q)
        elif p.startswith("/cmd/"):
            self.handle_cmd(p[5:])
            self.respond(200, "text/plain", b"ok")
        else:
            self.respond(404, "text/plain", b"not found")

    def handle_cmd(self, action):
        with state_lock:
            if action == "toggle":
                if not state["going"]:
                    m = state["mins"]
                    state["total"] = m[state["phase"]] * 60
                    state["remaining"] = state["total"]
                    state["isOT"] = False; state["overtime"] = 0; state["going"] = True
                state["running"] = not state["running"]
            elif action == "next":
                if state["phase"] < 1:
                    state["phase"] = 1; state["running"] = False; state["going"] = False
                    state["isOT"] = False; state["overtime"] = 0
                    state["total"] = state["mins"][1] * 60
                    state["remaining"] = state["total"]
            elif action == "reset":
                state["phase"] = 0; state["running"] = False; state["going"] = False
                state["isOT"] = False; state["overtime"] = 0
                state["total"] = state["mins"][0] * 60
                state["remaining"] = state["total"]
        if action == "toggle" and state["running"]: start_tick()
        if action == "next":
            with state_lock: state["running"] = True; state["going"] = True
            start_tick()
        push_state()

    def respond(self, code, ct, body):
        self.send_response(code)
        self.send_header("Content-Type", ct)
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

PORT = 8765

if __name__ == "__main__":
    with state_lock:
        state["remaining"] = state["mins"][0] * 60
        state["total"] = state["remaining"]
    ip = get_local_ip()
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"\n✓  答辩计时服务已启动\n")
    print(f"   计时器（展示屏）：http://{ip}:{PORT}/")
    print(f"   手机遥控地址：    http://{ip}:{PORT}/remote")
    print(f"   查看遥控地址：    http://{ip}:{PORT}/qr\n")
    print(f"   （手机和电脑需在同一 WiFi 下）")
    print(f"\n   按 Ctrl+C 停止\n")
    try: server.serve_forever()
    except KeyboardInterrupt: print("\n已停止")
