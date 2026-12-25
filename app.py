"""Chat nội bộ: nhắn tin, gửi ảnh/video/file. Chạy: python app.py"""
import os, secrets, sqlite3, hmac
from datetime import datetime
from pathlib import Path
from flask import Flask, abort, g, jsonify, redirect, render_template_string, request, send_from_directory, session

BASE = Path(__file__).parent
DATA = Path(os.getenv("CHAT_DATA", BASE / "data"))
FILES = DATA / "files"
FILES.mkdir(parents=True, exist_ok=True)
PASSCODE = os.getenv("CHAT_PASSCODE", "doi-mat-khau-di")      # ĐỔI mật khẩu này
KEYFILE = DATA / "secret.key"
if not KEYFILE.exists():
    KEYFILE.write_text(secrets.token_hex(32))

app = Flask(__name__)
app.secret_key = KEYFILE.read_text()
app.config.update(MAX_CONTENT_LENGTH=2 * 1024**3, SESSION_COOKIE_SAMESITE="Lax", PERMANENT_SESSION_LIFETIME=60 * 86400)


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DATA / "chat.db")
        g.db.row_factory = sqlite3.Row
        g.db.execute("CREATE TABLE IF NOT EXISTS msg(id INTEGER PRIMARY KEY, name TEXT, text TEXT, file TEXT, orig TEXT, kind TEXT, at TEXT)")
    return g.db


@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()


@app.before_request
def guard():
    if request.endpoint in ("login", "static"):
        return
    if not session.get("ok"):
        return redirect("/login") if request.method == "GET" and request.endpoint == "home" else abort(401)
    if request.method == "POST" and not hmac.compare_digest(request.headers.get("X-CSRF", ""), session.get("csrf", "x")):
        abort(403)


@app.route("/login", methods=["GET", "POST"])
def login():
    err = ""
    if request.method == "POST":
        if hmac.compare_digest(request.form.get("p", ""), PASSCODE):
            session.clear()
            session.update(ok=True, csrf=secrets.token_hex(16), permanent=True)
            return redirect("/")
        err = "Sai mật khẩu"
    return render_template_string('<meta name=viewport content="width=device-width,initial-scale=1"><body style="font:18px system-ui;display:grid;place-items:center;height:90vh;background:#111;color:#eee"><form method=post><h2>Chat nội bộ</h2><input name=p type=password placeholder="Mật khẩu" autofocus style="padding:12px;font-size:18px"> <button style="padding:12px">Vào</button><p style=color:#f66>{{e}}</p></form>', e=err)


def row(r):
    return dict(id=r["id"], name=r["name"], text=r["text"], file=r["file"], orig=r["orig"], kind=r["kind"], at=r["at"])


@app.get("/api/messages")
def messages():
    after = request.args.get("after", 0, type=int)
    rows = db().execute("SELECT * FROM msg WHERE id>? ORDER BY id LIMIT 200", (after,)).fetchall() if after else \
        db().execute("SELECT * FROM (SELECT * FROM msg ORDER BY id DESC LIMIT 100) ORDER BY id").fetchall()
    return jsonify([row(r) for r in rows])


KINDS = {"image": {"jpg", "jpeg", "png", "gif", "webp", "heic", "avif"}, "video": {"mp4", "mov", "webm", "m4v", "mkv"}, "audio": {"mp3", "m4a", "wav", "ogg"}}
BLOCKED = {"html", "htm", "svg", "js", "php", "exe", "sh", "bat"}


@app.post("/api/send")
def send():
    name = (request.form.get("name") or "Ẩn danh").strip()[:30]
    text = (request.form.get("text") or "").strip()[:5000]
    f = request.files.get("file")
    stored = orig = kind = None
    if f and f.filename:
        orig = os.path.basename(f.filename)[:120]
        ext = orig.rsplit(".", 1)[-1].lower() if "." in orig else ""
        if ext in BLOCKED:
            abort(400, "Loại file không được phép")
        stored = secrets.token_hex(8) + ("." + ext if ext.isalnum() and len(ext) < 8 else "")
        f.save(FILES / stored)
        kind = next((k for k, v in KINDS.items() if ext in v), "file")
    if not text and not stored:
        abort(400)
    cur = db().execute("INSERT INTO msg(name,text,file,orig,kind,at) VALUES(?,?,?,?,?,?)", (name, text, stored, orig, kind, datetime.now().strftime("%d/%m %H:%M")))
    db().commit()
    return jsonify(id=cur.lastrowid)


@app.post("/api/delete/<int:mid>")
def delete(mid):
    r = db().execute("SELECT file FROM msg WHERE id=?", (mid,)).fetchone()
    if r and r["file"]:
        (FILES / r["file"]).unlink(missing_ok=True)
    db().execute("DELETE FROM msg WHERE id=?", (mid,))
    db().commit()
    return jsonify(ok=True)


@app.get("/f/<name>")
def get_file(name):
    r = db().execute("SELECT orig,kind FROM msg WHERE file=?", (name,)).fetchone()
    if not r:
        abort(404)
    inline = r["kind"] in ("image", "video", "audio") and not request.args.get("dl")
    return send_from_directory(FILES, name, conditional=True, as_attachment=not inline, download_name=r["orig"],
                               max_age=86400)


@app.after_request
def headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


PAGE = """<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Chat nội bộ</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;height:100dvh;display:flex;flex-direction:column;background:#0f1115;color:#eee;font:16px system-ui}
header{padding:10px 14px;background:#1a1d24;display:flex;gap:10px;align-items:center}header b{flex:1}header input{width:120px;padding:6px;border-radius:8px;border:0;background:#2a2e38;color:#eee}
#list{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:8px}
.m{max-width:min(85%,520px);background:#1f2430;border-radius:14px;padding:8px 12px;align-self:flex-start;word-break:break-word}.m.me{align-self:flex-end;background:#244a8f}
.m small{color:#9aa3b2;display:block}.m img,.m video{max-width:100%;max-height:340px;border-radius:10px;margin-top:6px;display:block}.m a{color:#8ec1ff}.m button{background:none;border:0;color:#9aa3b2;cursor:pointer}
form{display:flex;gap:8px;padding:10px;padding-bottom:max(10px,env(safe-area-inset-bottom));background:#1a1d24}#t{flex:1;padding:12px;border-radius:20px;border:0;background:#2a2e38;color:#eee;font-size:16px}
form button,label.b{background:#2f6fed;color:#fff;border:0;border-radius:20px;padding:0 16px;display:grid;place-items:center;cursor:pointer}#bar{height:3px;background:#2f6fed;width:0}#st{padding:0 14px;font-size:13px;color:#9aa3b2}
</style><header><b>💬 Chat nội bộ</b><input id=n placeholder="Tên bạn" maxlength=30></header>
<div id=list></div><div id=bar></div><div id=st></div>
<form id=f><label class=b>📎<input id=file type=file multiple hidden></label><input id=t placeholder="Nhắn tin..." autocomplete=off><button>Gửi</button></form>
<script>
const CSRF={{ csrf|tojson }},$=s=>document.querySelector(s),list=$('#list');let last=0,first=true;
$('#n').value=localStorage.n||'';$('#n').onchange=()=>localStorage.n=$('#n').value.trim();
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function draw(m){const me=m.name===($('#n').value.trim()||'Ẩn danh'),d=el('div','m'+(me?' me':''));d.id='m'+m.id;
d.append(el('small','',m.name+' · '+m.at));if(m.text)d.append(el('div','',m.text));
if(m.file){const u='/f/'+m.file;let x;
if(m.kind=='image'){x=el('a');x.href=u;x.target='_blank';const i=el('img');i.src=u;i.loading='lazy';x.append(i)}
else if(m.kind=='video'){x=el('video');x.src=u;x.controls=true;x.preload='metadata';x.playsInline=true}
else if(m.kind=='audio'){x=el('audio');x.src=u;x.controls=true}
else{x=el('a','',' 📄 '+m.orig);x.href=u}
d.append(x);if(m.kind!='file'){const dl=el('a','',' ⬇ Tải');dl.href=u+'?dl=1';d.append(dl)}}
const del=el('button','','🗑');del.onclick=async()=>{if(confirm('Xoá tin nhắn này?')){await post('/api/delete/'+m.id);d.remove()}};d.append(del);list.append(d)}
const post=(u,b)=>fetch(u,{method:'POST',headers:{'X-CSRF':CSRF},body:b});
async function poll(){try{const r=await fetch('/api/messages?after='+last);if(r.status==401)return location='/login';const a=await r.json();
const stick=list.scrollHeight-list.scrollTop-list.clientHeight<150||first;a.forEach(m=>{if(!$('#m'+m.id))draw(m);last=Math.max(last,m.id)});if(a.length&&stick)list.scrollTop=list.scrollHeight;first=false}catch(e){}setTimeout(poll,2000)}
function up(fd){return new Promise(ok=>{const x=new XMLHttpRequest();x.open('POST','/api/send');x.setRequestHeader('X-CSRF',CSRF);
x.upload.onprogress=e=>$('#bar').style.width=(e.loaded/e.total*100)+'%';x.onloadend=()=>{$('#bar').style.width=0;ok(x.status==200)};x.send(fd)})}
async function send(text,files){const name=$('#n').value.trim()||'Ẩn danh';
if(text){const f=new FormData();f.append('name',name);f.append('text',text);await up(f)}
let i=0;for(const file of files){$('#st').textContent=`Đang gửi ${++i}/${files.length}: ${file.name}`;const f=new FormData();f.append('name',name);f.append('file',file);if(!await up(f))alert('Gửi lỗi: '+file.name)}$('#st').textContent=''}
$('#f').onsubmit=e=>{e.preventDefault();const t=$('#t').value.trim();$('#t').value='';if(t)send(t,[])};
$('#file').onchange=e=>{send('',[...e.target.files]);e.target.value=''};
addEventListener('paste',e=>{const fs=[...e.clipboardData.files];if(fs.length)send('',fs)});
addEventListener('dragover',e=>e.preventDefault());addEventListener('drop',e=>{e.preventDefault();send('',[...e.dataTransfer.files])});
poll();
</script></html>"""


@app.get("/")
def home():
    return render_template_string(PAGE, csrf=session["csrf"])


if __name__ == "__main__":
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    print(f"\nMở trên điện thoại/máy khác cùng WiFi:  http://{ip}:5000\nMật khẩu: {PASSCODE}\n")
    app.run(host="0.0.0.0", port=5000, threaded=True)
