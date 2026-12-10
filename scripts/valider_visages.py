"""Page de validation des visages : la première de l'étape 4. Tous les personnages sur une seule page ; pour chacun, ses visages
candidats, faits par le moteur d'images de l'ad. L'utilisateur valide un visage d'un clic, ou répond « Aucun ne convient » et dit pourquoi.
Rien n'est validé d'avance.
  valider_visages.py <visages.json> [--sans-ouvrir] [--port N]
visages.json : {"titre": "Les visages", "personnages": [
  {"id": "marie", "nom": "Marie", "detail": "45 ans, aide-soignante, épuisée", "remarque": "(tour suivant) ses mots du tour d'avant",
   "candidates": [{"id": "marie-1", "fichier": "references/visages/marie-1.png",
                   "note": "le plus ordinaire, peau vraie", "preferee": true},
                  {"id": "marie-2", "fichier": "references/visages/marie-2.png"}, …]}, …]}
("outil" est facultatif : un badge sur l'image.)
Chemins relatifs au dossier de l'ad. À lancer en arrière-plan : le script se termine quand l'utilisateur clique « Envoyer »,
puis affiche ses choix. Le détail est dans validations/<nom>.reponses.json."""
import argparse, json
from pathlib import Path
import commun as c, page

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('fichier'); ap.add_argument('--sans-ouvrir', action='store_true'); ap.add_argument('--port', type=int, default=0)
a = ap.parse_args()
R = c.racine(); D = json.loads(Path(a.fichier).read_text(encoding='utf-8'))
PERS = {p['id']: p for p in D.get('personnages', [])}
if not PERS: c.stop('aucun personnage dans ' + a.fichier)
for p in PERS.values():
    p.setdefault('nom', p['id'])
    if not p.get('candidates'): c.stop(f"{p['id']} : aucun visage candidat")
    for k in p['candidates']:
        if page.type_de(k['fichier']) != 'image': c.stop(f"{p['id']} / {k['id']} : {k['fichier']} n'est pas une image")
fichiers = [k['fichier'] for p in PERS.values() for k in p['candidates']]
page.exiger(R, fichiers)
SORTIE, REP = page.sortie(R, a.fichier)


def accepter(d):
    p = PERS.get(d.get('id'))
    if not p: return None
    cands = {k['id']: k for k in p['candidates']}
    choix = d.get('choix') if d.get('choix') in cands else None
    v = {'commentaire': str(d.get('commentaire') or '')[:4000]}
    if choix: v.update({'choix': choix, **{k: cands[choix][k] for k in ('fichier', 'outil') if cands[choix].get(k)}})
    elif d.get('aucun'): v['aucun'] = True
    return p['id'], v


CSS = r"""
.distribution{display:flex;gap:8px;flex-wrap:wrap;padding:0 40px 4px;max-width:1400px;margin:0 auto}
.puce{font:600 12px/1 var(--mono);padding:8px 12px;background:transparent;color:var(--doux)}
.puce.ok{color:var(--vert);border-color:#2e5a43}.puce.ko{color:var(--rouge);border-color:#6b2d26}
main{max-width:1400px;margin:0 auto;padding:14px 40px 140px;display:flex;flex-direction:column;gap:26px}
.perso{position:relative;padding:28px 30px 26px;background:var(--carte);border:1px solid var(--ligne);border-radius:24px;animation:monte .5s both;
transition:border-color .2s,background .2s}
.perso.choisi{border-color:#356049;background:linear-gradient(135deg,#17201b 0%,var(--carte) 55%)}
.perso.refuse{border-color:#73322a;background:linear-gradient(135deg,#231613 0%,var(--carte) 55%)}
.perso h2{font:500 30px/1.1 var(--titre);margin:0 160px 4px 0}.detail{color:var(--doux);margin:0 160px 0 0;font-size:15px}
.remarque{margin:10px 0 0;font-size:14px;color:#ecc98c}
.etat{position:absolute;top:30px;right:30px;font:600 11px var(--mono);letter-spacing:.18em;text-transform:uppercase;color:var(--pale)}
.perso.choisi .etat{color:var(--vert)}.perso.refuse .etat{color:var(--rouge)}
.visages{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px;margin:22px 0 0;padding:0;list-style:none}
.vis{display:flex;flex-direction:column;border:2px solid var(--ligne);border-radius:18px;overflow:hidden;background:var(--carte2);
transition:border-color .15s,opacity .2s,transform .15s}
.vis:hover{border-color:#4a443e}.vis.on{border-color:var(--vert);box-shadow:0 0 0 4px rgba(91,201,143,.18)}
.perso.choisi .vis:not(.on){opacity:.42}.perso.choisi .vis:not(.on):hover{opacity:.85}
.cadre{position:relative;aspect-ratio:9/16;background:#0a0908;cursor:zoom-in}
.cadre img{width:100%;height:100%;object-fit:cover;display:block}
.outil{position:absolute;top:10px;left:10px;font:600 11px var(--mono);letter-spacing:.12em;text-transform:uppercase;padding:6px 9px;border-radius:999px;
background:rgba(14,13,12,.78);color:var(--texte);backdrop-filter:blur(4px)}
.coche{position:absolute;top:10px;right:10px;width:34px;height:34px;border-radius:50%;display:none;place-items:center;background:var(--vert);color:#0b1a12;font:700 18px var(--corps)}
.vis.on .coche{display:grid}
.bas{padding:12px 14px 14px;display:flex;flex-direction:column;gap:8px;flex:1}
.bas small{color:var(--doux);font-size:13px;line-height:1.35}.pref{font:italic 13px var(--titre);color:var(--ambre)}
.valider{margin-top:auto;width:100%}.valider.on{background:var(--vert);border-color:var(--vert);color:#0b1a12}
.pied{display:flex;gap:14px;align-items:flex-start;margin-top:18px}
.aucun{flex:none;background:transparent;color:var(--doux)}.aucun:hover{color:var(--texte)}.aucun.on{background:var(--rouge);border-color:var(--rouge);color:#1c0b08}
.com{display:none;min-height:48px}.perso.choisi .com,.perso.refuse .com{display:block}
.lb-bas{display:flex;justify-content:center}.lb-bas .valider{width:auto;min-width:280px;margin:0}
@media (max-width:900px){.distribution{padding:0 18px}main{padding:10px 18px 120px}.perso{padding:22px 18px}.perso h2,.detail{margin-right:0}
.etat{position:static;display:block;margin-bottom:8px}.visages{grid-template-columns:repeat(2,1fr);gap:10px}.pied{flex-direction:column}}
"""

CORPS = '<nav class="distribution" id="distribution" aria-label="Personnages"></nav><main id="persos"></main>'

JS = r"""
const persos=D.personnages;persos.forEach(p=>{if(!R[p.id])R[p.id]={}});
const etat=id=>R[id].choix?'ok':R[id].aucun?'ko':'';
function ouvrir(p,j){const k=p.candidates[j];
 const b=el('button',{type:'button',className:'valider'+(R[p.id].choix==k.id?' on':''),textContent:R[p.id].choix==k.id?'Visage validé ✓':'Valider ce visage',
  onclick:()=>{choisir(p.id,k.id);ouvrir(p,j)}});
 lb([{node:el('img',{src:url(k.fichier),alt:p.nom}),lbl:p.nom+' · '+(k.outil||'')+' · '+(j+1)+' / '+p.candidates.length,cls:'principal'}],b,
  p.candidates.length>1?d=>ouvrir(p,(j+d+p.candidates.length)%p.candidates.length):null)}
function carte(p,n){
 const liste=el('ul',{className:'visages'});
 p.candidates.forEach((k,j)=>{const li=el('li',{className:'vis'},
   el('div',{className:'cadre',onclick:()=>ouvrir(p,j)},el('img',{src:url(k.fichier),alt:p.nom+', visage '+(j+1),loading:'lazy'}),
    k.outil?el('span',{className:'outil',textContent:k.outil}):null,el('span',{className:'coche',textContent:'✓'})),
   el('div',{className:'bas'},k.note?el('small',{textContent:k.note}):null,k.preferee?el('span',{className:'pref',textContent:'préféré de Claude'}):null,
    el('button',{type:'button',className:'valider',onclick:()=>choisir(p.id,k.id)})));li.dataset.id=k.id;liste.append(li)});
 const com=el('textarea',{className:'com',rows:2});com.value=R[p.id].commentaire||'';com.oninput=()=>{R[p.id].commentaire=com.value;plusTard(p.id)};
 const s=el('section',{className:'perso',id:'perso-'+p.id},el('h2',{textContent:p.nom}),p.detail?el('p',{className:'detail',textContent:p.detail}):null,
  p.remarque?el('p',{className:'remarque',textContent:'Ta remarque au tour d\'avant : « '+p.remarque+' »'}):null,liste,
  el('div',{className:'pied'},el('button',{type:'button',className:'aucun',textContent:'Aucun ne convient',onclick:()=>aucun(p.id)}),com),el('span',{className:'etat'}));
 s.style.animationDelay=Math.min(n,8)*70+'ms';return s}
function majPerso(id){const v=R[id],s=document.getElementById('perso-'+id);
 s.classList.toggle('choisi',!!v.choix);s.classList.toggle('refuse',!!v.aucun);
 s.querySelectorAll('.vis').forEach(li=>{const on=li.dataset.id==v.choix,b=li.querySelector('.valider');li.classList.toggle('on',on);b.textContent=on?'Visage validé ✓':'Valider ce visage';b.setAttribute('aria-pressed',on)});
 const au=s.querySelector('.aucun');au.classList.toggle('on',!!v.aucun);au.setAttribute('aria-pressed',!!v.aucun);
 s.querySelector('.com').placeholder=v.aucun?'Ce qui ne va pas : âge, origine, corpulence, regard, « fait IA »… Je refais des visages avec ça.':'Une remarque sur ce visage ? (facultatif)';
 s.querySelector('.etat').textContent=v.choix?'Visage validé':v.aucun?'À refaire':'À choisir';compte()}
function compte(){const ok=persos.filter(p=>etat(p.id)=='ok').length,ko=persos.filter(p=>etat(p.id)=='ko').length;
 $('#compte').replaceChildren(el('b',{textContent:ok+' / '+persos.length}),el('br'),'visages validés'+(ko?' · '+ko+' à refaire':''));
 $('#distribution').replaceChildren(...persos.map(p=>el('button',{type:'button',className:'puce '+etat(p.id),textContent:(etat(p.id)=='ok'?'✓ ':etat(p.id)=='ko'?'✕ ':'○ ')+p.nom,onclick:()=>allerA('perso-'+p.id)})))}
function choisir(id,kid){const v=R[id];if(v.choix==kid)delete v.choix;else{v.choix=kid;delete v.aucun}majPerso(id);noter(id)}
function aucun(id){const v=R[id];if(v.aucun)delete v.aucun;else{v.aucun=true;delete v.choix}majPerso(id);noter(id);if(v.aucun)document.querySelector('#perso-'+id+' .com').focus()}
function envoyer(force){const manque=persos.filter(p=>!etat(p.id)),sans=persos.filter(p=>R[p.id].aucun&&!(R[p.id].commentaire||'').trim());
 if(!force&&(manque.length||sans.length)){const m=[manque.length?manque.length+' personnage(s) sans visage validé : '+manque.map(p=>p.nom).join(', ')+'.':'',
   sans.length?'« Aucun ne convient » sans un mot sur ce qui ne va pas : '+sans.map(p=>p.nom).join(', ')+'.':''].filter(Boolean).join(' ');
  bandeau(m,[el('button',{type:'button',textContent:'Y aller',onclick:()=>allerA('perso-'+(manque[0]||sans[0]).id)}),el('button',{type:'button',className:'secondaire',textContent:'Envoyer quand même',onclick:()=>envoyer(true)})]);return}
 const ok=persos.filter(p=>etat(p.id)=='ok').length,ko=persos.filter(p=>etat(p.id)=='ko').length;
 terminer(ok+' visage(s) validé(s)'+(ko?', '+ko+' personnage(s) à refaire : Claude refait des visages avec tes remarques.':'. Claude passe aux personnages dans leurs tenues.'))}
$('#envoyer').onclick=()=>envoyer(false);
persos.forEach((p,n)=>$('#persos').append(carte(p,n)));persos.forEach(p=>majPerso(p.id));
"""

html = page.page(D.get('titre') or 'Les visages', 'Casting visages · ' + Path(R).name, CSS, CORPS, JS, {'personnages': list(PERS.values())},
                 {k: v for k, v in REP.items() if k in PERS})
envoye = page.servir(R, html, fichiers, SORTIE, REP, accepter, {'page': 'visages', 'entree': a.fichier}, not a.sans_ouvrir, a.port)
ch = [i for i in PERS if REP.get(i, {}).get('choix')]; ko = [i for i in PERS if REP.get(i, {}).get('aucun')]
print(f"{'Envoyé' if envoye else 'Pas envoyé'} : {len(ch)} visage(s) validé(s), {len(ko)} à refaire, {len(PERS) - len(ch) - len(ko)} sans réponse")
for i in PERS:
    v = REP.get(i, {}); com = f" · « {v['commentaire']} »" if v.get('commentaire') else ''
    if v.get('choix'): print(f"  {i} → {v.get('fichier')} ({v.get('outil') or '?'}){com}")
    elif v.get('aucun'): print(f"  {i} : aucun ne convient{com or ' (sans commentaire)'}")
    else: print(f'  {i} : sans réponse')
print('détail :', SORTIE)
