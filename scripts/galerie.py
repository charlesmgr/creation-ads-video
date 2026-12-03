"""Page de validation : un élément à la fois, en très grand, jamais de mosaïque. L'utilisateur répond OK / à refaire + commentaire.
  galerie.py <galerie.json> [--sans-ouvrir]
galerie.json : [{"id": "marie-A", "groupe": "Personnages", "titre": "Marie, tenue A", "type": "image|audio|video|texte", "fichier": "references/marie-A.png",
                 "reference": "references/marie-portrait.png" (facultatif, affichée à côté), "note": "…", "cout": "…", "choix": "voix-marie" (facultatif : variantes entre lesquelles choisir)}]
Chemins relatifs au dossier de l'ad. À lancer en arrière-plan : le script se termine quand l'utilisateur clique « Envoyer ».
Les réponses sont enregistrées au fil de l'eau dans validations/<nom de galerie>.json."""
import argparse, json, mimetypes, re, subprocess, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('galerie'); ap.add_argument('--sans-ouvrir', action='store_true'); ap.add_argument('--port', type=int, default=0)
a = ap.parse_args()
R = c.racine(); G = json.loads(Path(a.galerie).read_text(encoding='utf-8')); SORTIE = R / 'validations' / (Path(a.galerie).stem + '.json'); SORTIE.parent.mkdir(exist_ok=True)
for g in G:
    for k in ('fichier', 'reference'):
        if g.get(k) and not (R / g[k]).is_file(): c.stop(f"{g['id']} : fichier absent {g[k]}")
    if g['type'] == 'texte': g['texte'] = (R / g['fichier']).read_text(encoding='utf-8') if g.get('fichier') else g.get('texte', '')
REP = json.loads(SORTIE.read_text(encoding='utf-8')).get('reponses', {}) if SORTIE.exists() else {}
FICHIERS = [g[k] for g in G for k in ('fichier', 'reference') if g.get(k)]
verrou = threading.Lock()


def sauver(fini):
    SORTIE.write_text(json.dumps({'quand': time.strftime('%Y-%m-%d %H:%M'), 'termine': fini, 'reponses': REP}, ensure_ascii=False, indent=1), encoding='utf-8')


PAGE = r"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Validation</title><style>
*{box-sizing:border-box}body{margin:0;height:100vh;display:flex;flex-direction:column;background:#141414;color:#f2f2f2;font:16px/1.45 -apple-system,Helvetica,sans-serif}
header{display:flex;gap:16px;align-items:center;padding:10px 18px;border-bottom:1px solid #2c2c2c}header b{font-size:18px}#pos{color:#a5a5a5}#etat{margin-left:auto;color:#a5a5a5}
main{flex:1;min-height:0;display:flex;justify-content:center;align-items:center;gap:18px;padding:12px;overflow:auto}
figure{margin:0;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:0}figure img,figure video{max-height:calc(100% - 26px);max-width:100%;object-fit:contain;cursor:zoom-in}
figcaption{height:26px;color:#a5a5a5;font-size:14px}.ref{flex:0 1 32%}.zoom{align-items:flex-start;justify-content:flex-start}.zoom figure{height:auto}.zoom .ref{display:none}.zoom img{max-height:none;max-width:none;cursor:zoom-out}
pre{white-space:pre-wrap;font:20px/1.6 Georgia,serif;max-width:760px;max-height:100%;overflow:auto;padding:0 20px;margin:0}audio{width:min(720px,80vw)}
footer{display:flex;gap:10px;align-items:center;padding:12px 18px;border-top:1px solid #2c2c2c}textarea{flex:1;height:52px;background:#1f1f1f;color:#fff;border:1px solid #444;border-radius:8px;padding:8px;font:inherit}
button{font:600 16px -apple-system,sans-serif;border:1px solid #555;border-radius:8px;padding:12px 18px;background:#262626;color:#fff;cursor:pointer}button:focus-visible,textarea:focus-visible{outline:3px solid #7db7ff}
.ok.on{background:#1c7c45;border-color:#1c7c45}.no.on{background:#b3372b;border-color:#b3372b}#fin{background:#f2f2f2;color:#111}</style>
<header><b id="titre"></b><span id="pos"></span><span id="note"></span><span id="etat"></span><button id="fin">Envoyer</button></header><main id="m"></main>
<footer><button id="p" aria-label="Précédent">←</button><button class="no" id="no">À refaire (R)</button><textarea id="c" placeholder="Commentaire"></textarea><button class="ok" id="ok">OK (O)</button><button id="n" aria-label="Suivant">→</button></footer>
<script>const G=__G__,R=__R__,$=i=>document.getElementById(i);let i=0;const el=(t,p)=>Object.assign(document.createElement(t),p);
const post=(u,d)=>fetch(u,{method:'POST',headers:{'Content-Type':'application/json','X-Galerie':'1'},body:JSON.stringify(d)});
function media(g,k){const f=el('figure',{className:k=='reference'?'ref':''}),u='/f?'+encodeURIComponent(g[k]);const t=k=='reference'?'image':g.type;
 f.append(t=='image'?el('img',{src:u,onclick:()=>$('m').classList.toggle('zoom')}):t=='video'?el('video',{src:u,controls:true,autoplay:true,playsInline:true}):el('audio',{src:u,controls:true,autoplay:true}),el('figcaption',{textContent:k=='reference'?'référence':(g.choix?'choix : '+g.choix:'')}));return f}
function voir(){const g=G[i],r=R[g.id]||{};$('m').className='';$('m').replaceChildren(...(g.type=='texte'?[el('pre',{textContent:g.texte})]:[...(g.reference?[media(g,'reference')]:[]),media(g,'fichier')]));
 $('titre').textContent=g.titre||g.id;$('pos').textContent=(g.groupe?g.groupe+' · ':'')+(i+1)+' / '+G.length;$('note').textContent=[g.note,g.cout].filter(Boolean).join(' · ');$('c').value=r.commentaire||'';etat()}
function etat(){const r=R[G[i].id]||{};$('ok').classList.toggle('on',r.avis=='ok');$('no').classList.toggle('on',r.avis=='refaire');const n=G.filter(g=>(R[g.id]||{}).avis).length;$('etat').textContent=n+' réponse(s) sur '+G.length}
async function noter(av){const id=G[i].id;R[id]={...(R[id]||{}),commentaire:$('c').value,...(av?{avis:av}:{})};etat();try{const x=await post('/r',{id,...R[id]});if(!x.ok)throw 0}catch(e){$('etat').textContent='NON ENREGISTRÉ : la page ne répond plus'}}
function aller(d){const v=R[G[i].id]||{};if($('c').value!=(v.commentaire||''))noter();i=Math.min(G.length-1,Math.max(0,i+d));voir()}
$('ok').onclick=()=>noter('ok').then(()=>aller(1));$('no').onclick=()=>{noter('refaire');$('c').focus()};$('p').onclick=()=>aller(-1);$('n').onclick=()=>aller(1);$('c').onchange=()=>noter();
$('fin').onclick=async()=>{await noter();const m=G.filter(g=>!(R[g.id]||{}).avis).length;if(m&&!confirm(m+' élément(s) sans réponse. Envoyer quand même ?'))return;await post('/fin',{});document.body.replaceChildren(el('pre',{textContent:'C\'est envoyé. Tu peux fermer cette page.',style:'margin:auto'}))};
onkeydown=e=>{if(e.target.tagName=='TEXTAREA'||e.metaKey||e.ctrlKey)return;({ArrowRight:()=>aller(1),ArrowLeft:()=>aller(-1),o:()=>$('ok').click(),r:()=>{$('no').click();e.preventDefault()}}[e.key]||(()=>{}))()};voir()</script></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *x): pass

    def local(self): return re.fullmatch(r'(127\.0\.0\.1|localhost)(:\d+)?', self.headers.get('Host', '')) is not None

    def rendre(self, code, ctype, b, extra=()):
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b)))
        for k, v in extra: self.send_header(k, v)
        self.end_headers()
        try: self.wfile.write(b)
        except (BrokenPipeError, ConnectionResetError): pass

    def do_GET(self):
        from urllib.parse import unquote
        if not self.local(): return self.rendre(403, 'text/plain', b'')
        if self.path == '/':
            js = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
            with verrou: p = PAGE.replace('__G__', js(G)).replace('__R__', js(REP))
            return self.rendre(200, 'text/html; charset=utf-8', p.encode())
        f = unquote(self.path[3:]) if self.path.startswith('/f?') else None
        if f not in FICHIERS: return self.rendre(404, 'text/plain', b'')
        b = (R / f).read_bytes(); t = mimetypes.guess_type(f)[0] or 'application/octet-stream'
        m = re.match(r'bytes=(\d+)-(\d*)', self.headers.get('Range', ''))
        if m and int(m[1]) < len(b):
            d = int(m[1]); e = min(int(m[2]) if m[2] else len(b) - 1, len(b) - 1)
            return self.rendre(206, t, b[d:e + 1], [('Content-Range', f'bytes {d}-{e}/{len(b)}'), ('Accept-Ranges', 'bytes')])
        self.rendre(200, t, b, [('Accept-Ranges', 'bytes')])

    def do_POST(self):
        if not self.local() or self.headers.get('X-Galerie') != '1': return self.rendre(403, 'text/plain', b'')
        d = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
        with verrou:
            if self.path == '/r' and d.get('id') in {g['id'] for g in G}: REP[d.pop('id')] = {k: d.get(k) for k in ('avis', 'commentaire')}
            sauver(self.path == '/fin')
        self.rendre(200, 'application/json', b'{}')
        if self.path == '/fin': threading.Thread(target=srv.shutdown).start()


srv = ThreadingHTTPServer(('127.0.0.1', a.port), H); url = f'http://127.0.0.1:{srv.server_port}/'
print('page :', url, flush=True)
if not a.sans_ouvrir: subprocess.run(['open', url])
srv.serve_forever()
ok = [k for k, v in REP.items() if v.get('avis') == 'ok']; ko = {k: v.get('commentaire') or '' for k, v in REP.items() if v.get('avis') == 'refaire'}
print(f'{len(ok)} OK, {len(ko)} à refaire, {len(G) - len(ok) - len(ko)} sans réponse'); [print(f'  à refaire {k} : {v}') for k, v in ko.items()]
[print(f"  commentaire {k} : {v['commentaire']}") for k, v in REP.items() if v.get('commentaire') and v.get('avis') != 'refaire']
print('détail :', SORTIE)
