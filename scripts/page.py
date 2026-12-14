"""Socle des pages de validation (valider_visages.py, valider_voix.py, valider_assets.py).
Un serveur local : il n'écoute que 127.0.0.1, ne sert que les fichiers de la page, enregistre chaque réponse au fil de l'eau
dans validations/<nom>.reponses.json, et s'arrête quand l'utilisateur clique « Envoyer »."""
import html as h, json, mimetypes, re, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import commun as c

TYPES = {'image': {'.png', '.jpg', '.jpeg', '.webp', '.gif'}, 'video': {'.mp4', '.mov', '.m4v', '.webm'},
         'audio': {'.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac', '.aiff'}}


def type_de(f):
    ext = Path(f).suffix.lower()
    return next((t for t, e in TYPES.items() if ext in e), None)


def exiger(R, fichiers):
    for f in fichiers:
        if not (R / f).is_file():
            c.stop(f'fichier absent : {f} (chemins relatifs au dossier de l\'ad)')


def sortie(R, entree):
    """validations/<nom>.reponses.json. Une page restée ouverte sans « Envoyer » reprend ses réponses ; une page déjà envoyée
    n'est jamais écrasée : le tour suivant s'écrit dans <nom>-2.reponses.json, etc."""
    (R / 'validations').mkdir(exist_ok=True)
    n = 1
    while True:
        p = R / 'validations' / f"{Path(entree).stem}{'' if n == 1 else f'-{n}'}.reponses.json"
        if not p.exists():
            return p, {}
        d = json.loads(p.read_text(encoding='utf-8'))
        if not d.get('termine'):
            return p, d.get('reponses', {})
        n += 1


CSS = r"""
:root{--fond:#0e0d0c;--carte:#181614;--carte2:#1f1c19;--ligne:#2d2925;--texte:#efe9df;--doux:#a39b8f;--pale:#6f685e;
--ambre:#f2a93b;--vert:#5bc98f;--rouge:#f0604f;--titre:"Iowan Old Style","Palatino",Georgia,serif;
--corps:"Avenir Next","Avenir","Helvetica Neue",sans-serif;--mono:ui-monospace,"SF Mono",Menlo,monospace}
*{box-sizing:border-box}html{background:var(--fond)}
body{margin:0;min-height:100vh;color:var(--texte);font:16px/1.5 var(--corps);
background:radial-gradient(1100px 520px at 88% -8%,#2b2013 0%,transparent 62%),radial-gradient(900px 500px at -10% 110%,#16201b 0%,transparent 60%),var(--fond)}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:50;opacity:.06;
background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}
body.fige{overflow:hidden}
.tete{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;align-items:flex-end;gap:14px 22px;padding:22px 40px 16px;
background:linear-gradient(180deg,rgba(14,13,12,.97) 0%,rgba(14,13,12,.92) 75%,rgba(14,13,12,0) 100%);backdrop-filter:blur(8px)}
.kicker{font:600 11px/1 var(--mono);letter-spacing:.2em;text-transform:uppercase;color:var(--ambre)}
h1{font:500 34px/1.1 var(--titre);margin:7px 0 0;letter-spacing:-.01em}
.compte{margin-left:auto;font:13px/1.4 var(--mono);color:var(--doux);text-align:right}.compte b{color:var(--texte);font-size:20px;font-weight:600}
.actions{display:flex;gap:8px}
button{font:600 15px/1 var(--corps);cursor:pointer;border-radius:999px;border:1px solid var(--ligne);background:var(--carte2);color:var(--texte);
padding:11px 18px;transition:background .15s,border-color .15s,color .15s,transform .1s}
button:hover{border-color:#57504a}button:active{transform:scale(.97)}
button:focus-visible,textarea:focus-visible{outline:2px solid var(--ambre);outline-offset:2px}
.envoyer{background:var(--texte);color:#141210;border-color:var(--texte);padding:13px 28px;font-size:16px}.envoyer:hover{background:#fff}
.secondaire{background:transparent}
textarea{width:100%;background:#0f0e0d;color:var(--texte);border:1px solid var(--ligne);border-radius:12px;padding:11px 13px;font:15px/1.45 var(--corps);resize:vertical}
textarea::placeholder{color:var(--pale)}
.bandeau{flex-basis:100%;display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px;border-radius:14px;
background:#2a1712;border:1px solid #6b2d26;color:#f6d3cc;font-size:15px;animation:monte .25s both}.bandeau[hidden]{display:none}.bandeau span{flex:1;min-width:260px}
.lecteur{display:flex;align-items:center;gap:12px;min-width:0}
.play{width:46px;height:46px;padding:0;border-radius:50%;display:grid;place-items:center;flex:none;background:var(--texte);color:#141210;border:0}
.play svg{width:16px;height:16px}.lecteur.joue .play{background:var(--ambre)}.lecteur.err .temps{color:var(--rouge)}
.barre{flex:1;min-width:70px;height:28px;cursor:pointer;position:relative;display:flex;align-items:center}
.barre::before{content:"";position:absolute;left:0;right:0;height:4px;border-radius:2px;background:#34302b}
.barre i{position:absolute;left:0;height:4px;border-radius:2px;background:var(--ambre);width:0}
.temps{font:12px var(--mono);color:var(--doux);min-width:92px;text-align:right;white-space:nowrap}
.lb{position:fixed;inset:0;z-index:40;background:#080706;display:flex;flex-direction:column}.lb[hidden]{display:none}
.lb-scene{flex:1;min-height:0;display:flex;justify-content:center;align-items:stretch;gap:20px;padding:58px 80px 12px}
.lb-scene figure{margin:0;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px}
.lb-scene figure.principal{flex:1 1 60%}.lb-scene figure.cote{flex:0 1 26%;opacity:.92}
.lb-scene img,.lb-scene video{max-width:100%;max-height:calc(100vh - 230px);object-fit:contain;border-radius:6px;cursor:zoom-in}
.lb-scene.reel{overflow:auto;justify-content:flex-start;align-items:flex-start}.lb-scene.reel figure.cote{display:none}
.lb-scene.reel img{max-width:none;max-height:none;cursor:zoom-out}
.lb-scene figcaption{font:600 11px var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--doux)}
.lb-scene .lecteur{width:min(620px,70vw)}
.lb-bas{padding:0 80px 22px}
.lb-x{position:absolute;top:14px;right:18px}.lb-g,.lb-d{position:absolute;top:50%;transform:translateY(-50%);width:52px;height:52px;padding:0;font-size:20px}
.lb-g{left:14px}.lb-d{right:14px}.lb-g[hidden],.lb-d[hidden]{display:none}
.sauve{position:fixed;right:22px;bottom:20px;z-index:60;font:600 12px var(--mono);padding:9px 14px;border-radius:999px;opacity:0;transition:opacity .3s;pointer-events:none}
.sauve.ok{opacity:1;background:#173023;color:var(--vert)}.sauve.ko{opacity:1;background:#3a1510;color:#ffb3a8}
.fin{max-width:640px;margin:22vh auto 0;padding:0 30px;animation:monte .5s both}.fin h1{font-size:52px}.fin p{font-size:18px}.fin .doux{color:var(--doux)}
@keyframes monte{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media (max-width:760px){.tete{padding:16px 18px 12px}h1{font-size:26px}.lb-scene{padding:58px 14px 10px;flex-direction:column}.lb-bas{padding:0 14px 16px}}
"""

JS = r"""
const D=__DONNEES__,R=__REPONSES__,AG=__AGENT__,AGm=AG[0].toUpperCase()+AG.slice(1),$=s=>document.querySelector(s);
function el(t,p,...k){const e=document.createElement(t);for(const[a,v]of Object.entries(p||{}))a.includes('-')?e.setAttribute(a,v):e[a]=v;e.append(...k.filter(x=>x!=null&&x!==false));return e}
const url=f=>'/f?'+encodeURIComponent(f);
const post=(u,d)=>fetch(u,{method:'POST',headers:{'Content-Type':'application/json','X-Page':'1'},body:JSON.stringify(d)});
let tS;function sauve(ok){const s=$('#sauve');s.textContent=ok?'Enregistré':'NON ENREGISTRÉ : la page ne répond plus. Garde-la ouverte et préviens '+AG+'.';s.className='sauve '+(ok?'ok':'ko');clearTimeout(tS);if(ok)tS=setTimeout(()=>s.className='sauve',1300)}
async function noter(id){try{const x=await post('/r',{id,...R[id]});if(!x.ok)throw 0;sauve(true)}catch(e){sauve(false)}}
const attente={};function plusTard(id){clearTimeout(attente[id]);attente[id]=setTimeout(()=>noter(id),500)}
const medias=new Set();function solo(m){medias.forEach(x=>x!==m&&!x.paused&&x.pause())}
document.addEventListener('play',e=>{if(e.target.matches&&e.target.matches('video,audio'))solo(e.target)},true);
const I_PLAY='<svg viewBox="0 0 16 16"><path d="M4 2.4v11.2l9.6-5.6z" fill="currentColor"/></svg>',I_PAUSE='<svg viewBox="0 0 16 16"><path d="M3.6 2.4h3.1v11.2H3.6zM9.3 2.4h3.1v11.2H9.3z" fill="currentColor"/></svg>';
const mmss=s=>isFinite(s)?Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0'):'–:––';
function lecteur(f,vol){const a=new Audio();if(vol!=null)a.volume=vol;a.preload='metadata';a.src=url(f);medias.add(a);
 const b=el('button',{type:'button',className:'play','aria-label':'Écouter'});b.innerHTML=I_PLAY;
 const i=el('i'),barre=el('div',{className:'barre'},i),t=el('span',{className:'temps',textContent:'–:––'}),w=el('div',{className:'lecteur'},b,barre,t);
 const maj=()=>{i.style.width=(a.duration?a.currentTime/a.duration*100:0)+'%';t.textContent=(a.currentTime>0?mmss(a.currentTime)+' / ':'')+mmss(a.duration)};
 a.addEventListener('loadedmetadata',maj);a.addEventListener('timeupdate',maj);
 a.addEventListener('play',()=>{solo(a);w.classList.add('joue');b.innerHTML=I_PAUSE;b.setAttribute('aria-label','Pause')});
 const arret=()=>{w.classList.remove('joue');b.innerHTML=I_PLAY;b.setAttribute('aria-label','Écouter')};a.addEventListener('pause',arret);a.addEventListener('ended',arret);
 a.addEventListener('error',()=>{w.classList.add('err');t.textContent='illisible'});
 b.onclick=e=>{e.stopPropagation();a.paused?a.play():a.pause()};
 barre.onclick=e=>{e.stopPropagation();if(!a.duration)return;const r=barre.getBoundingClientRect();a.currentTime=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*a.duration;if(a.paused)a.play()};
 return w}
function video(f,auto){const v=el('video',{src:url(f)+'#t=0.1',controls:true,preload:'metadata',playsInline:true,autoplay:!!auto});medias.add(v);return v}
let lbNav=null;
function lb(panneaux,bas,nav){const s=$('#lb .lb-scene');s.className='lb-scene';
 s.replaceChildren(...panneaux.map(p=>el('figure',{className:p.cls||''},p.node,p.lbl?el('figcaption',{textContent:p.lbl}):null)));
 s.querySelectorAll('img').forEach(im=>im.onclick=()=>s.classList.toggle('reel'));
 $('#lb .lb-bas').replaceChildren(...(bas?[bas]:[]));lbNav=nav||null;$('#lb .lb-g').hidden=$('#lb .lb-d').hidden=!nav;
 $('#lb').hidden=false;document.body.classList.add('fige')}
function lbFermer(){$('#lb').querySelectorAll('video').forEach(v=>v.pause());medias.forEach(m=>m.pause());$('#lb').hidden=true;document.body.classList.remove('fige');lbNav=null;if(window.apresLb)apresLb()}
$('#lb .lb-x').onclick=lbFermer;$('#lb .lb-g').onclick=()=>lbNav&&lbNav(-1);$('#lb .lb-d').onclick=()=>lbNav&&lbNav(1);
$('#lb').addEventListener('click',e=>{if(e.target.id=='lb'||e.target.classList.contains('lb-scene'))lbFermer()});
document.addEventListener('keydown',e=>{if($('#lb').hidden)return;if(e.target.tagName=='TEXTAREA'){if(e.key=='Escape')lbFermer();return}
 if(e.key=='Escape')lbFermer();else if(e.key=='ArrowRight'&&lbNav)lbNav(1);else if(e.key=='ArrowLeft'&&lbNav)lbNav(-1)});
function bandeau(msg,boutons){const b=$('#bandeau');b.replaceChildren(el('span',{textContent:msg}),...boutons);b.hidden=false}
function allerA(id){$('#bandeau').hidden=true;const n=document.getElementById(id);if(!n)return;n.scrollIntoView({behavior:'smooth',block:'center'});n.animate([{boxShadow:'0 0 0 3px var(--ambre)'},{boxShadow:'0 0 0 0 transparent'}],{duration:1600})}
async function terminer(resume){try{const x=await post('/fin',{reponses:R});if(!x.ok)throw 0}catch(e){sauve(false);return}
 medias.forEach(m=>m.pause());document.body.classList.remove('fige');scrollTo(0,0);
 document.body.replaceChildren(el('div',{className:'fin'},el('div',{className:'kicker',textContent:'Envoyé'}),el('h1',{textContent:"C'est envoyé."}),el('p',{textContent:resume}),el('p',{className:'doux',textContent:'Tu peux fermer cette page : '+AG+' reprend la main.'})))}
"""

GABARIT = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITRE__</title><style>__CSS__</style></head><body>
<header class="tete"><div><div class="kicker">__KICKER__</div><h1>__TITRE__</h1></div><div class="compte" id="compte"></div>
<div class="actions" id="actions"></div><button class="envoyer" id="envoyer" type="button">Envoyer</button><div class="bandeau" id="bandeau" role="alert" hidden></div></header>
__CORPS__
<div class="lb" id="lb" hidden role="dialog" aria-modal="true"><button class="lb-x" type="button">Fermer (Échap)</button>
<button class="lb-g" type="button" aria-label="Précédent">←</button><button class="lb-d" type="button" aria-label="Suivant">→</button>
<div class="lb-scene"></div><div class="lb-bas"></div></div><div class="sauve" id="sauve" aria-live="polite"></div>
<script>__JS__</script></body></html>"""


def page(titre, kicker, css, corps, js, donnees, reponses):
    j = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
    gab = GABARIT.replace('__CSS__', CSS + css).replace('__CORPS__', corps).replace('__JS__', JS + js)
    vals = {'TITRE': h.escape(titre), 'KICKER': h.escape(kicker), 'DONNEES': j(donnees), 'REPONSES': j(reponses), 'AGENT': j(c.agent())}
    return re.sub(r'__(TITRE|KICKER|DONNEES|REPONSES|AGENT)__', lambda m: vals[m[1]], gab)


def servir(R, html_page, fichiers, chemin, reponses, accepter, meta, ouvrir=True, port=0):
    """Bloque jusqu'au clic sur « Envoyer ». accepter(dict) -> (id, réponse propre) ou None."""
    fichiers = set(fichiers); verrou = threading.Lock(); fini = {'ok': False}

    def sauver():
        chemin.write_text(json.dumps({**meta, 'quand': time.strftime('%Y-%m-%d %H:%M'), 'termine': fini['ok'], 'reponses': reponses},
                                     ensure_ascii=False, indent=1), encoding='utf-8')

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass

        def local(self): return re.fullmatch(r'(127\.0\.0\.1|localhost)(:\d+)?', self.headers.get('Host', '')) is not None

        def entetes(self, code, ctype, n, extra=()):
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(n))
            self.send_header('Cache-Control', 'no-store')
            for k, v in extra: self.send_header(k, v)
            self.end_headers()

        def rendre(self, code, ctype, b):
            self.entetes(code, ctype, len(b))
            try: self.wfile.write(b)
            except (BrokenPipeError, ConnectionResetError): pass

        def do_GET(self):
            from urllib.parse import unquote
            if not self.local(): return self.rendre(403, 'text/plain', b'')
            if self.path == '/': return self.rendre(200, 'text/html; charset=utf-8', html_page.encode())
            f = unquote(self.path[3:]) if self.path.startswith('/f?') else None
            if f not in fichiers: return self.rendre(404, 'text/plain', b'')
            p = R / f; taille = p.stat().st_size; t = mimetypes.guess_type(f)[0] or 'application/octet-stream'
            debut, fin, code = 0, taille - 1, 200
            m = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers.get('Range', '').strip())
            if m and (m[1] or m[2]):
                code = 206
                if m[1]: debut = int(m[1]); fin = min(int(m[2]), taille - 1) if m[2] else taille - 1
                else: debut = max(0, taille - int(m[2]))
                if debut >= taille or fin < debut:
                    return self.entetes(416, t, 0, [('Content-Range', f'bytes */{taille}')])
            n = fin - debut + 1
            self.entetes(code, t, n, [('Accept-Ranges', 'bytes')] + ([('Content-Range', f'bytes {debut}-{fin}/{taille}')] if code == 206 else []))
            try:
                with open(p, 'rb') as fh:
                    fh.seek(debut)
                    while n > 0:
                        b = fh.read(min(1 << 16, n))
                        if not b: break
                        self.wfile.write(b); n -= len(b)
            except (BrokenPipeError, ConnectionResetError): pass

        def do_POST(self):
            if not self.local() or self.headers.get('X-Page') != '1': return self.rendre(403, 'text/plain', b'')
            try: d = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
            except ValueError: return self.rendre(400, 'text/plain', b'')
            with verrou:
                lot = [d] if self.path == '/r' else [{'id': k, **v} for k, v in (d.get('reponses') or {}).items() if isinstance(v, dict)]
                for x in lot:
                    r = accepter(x)
                    if r: reponses[r[0]] = r[1]
                if self.path == '/fin': fini['ok'] = True
                sauver()
            self.rendre(200, 'application/json', b'{}')
            if self.path == '/fin': threading.Thread(target=srv.shutdown).start()

    sauver()
    srv = ThreadingHTTPServer(('127.0.0.1', port), H); url = f'http://127.0.0.1:{srv.server_port}/'
    print('page :', url, flush=True)
    if ouvrir: webbrowser.open(url)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    if not fini['ok']: print('page fermée sans « Envoyer » : réponses partielles gardées dans', chemin)
    return fini['ok']
