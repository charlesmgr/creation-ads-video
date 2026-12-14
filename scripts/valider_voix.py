"""Page de validation des voix : tous les personnages sur une seule page. Pour chacun, sa photo, sa réplique et ses voix candidates.
L'utilisateur choisit une voix d'un clic, ou répond « Aucune ne convient » et dit pourquoi. Rien n'est choisi d'avance.
  valider_voix.py <voix.json> [--sans-ouvrir] [--port N]
voix.json : {"titre": "Les voix", "roles": [
  {"id": "marie", "nom": "Marie", "detail": "45 ans, épuisée, garde tout pour elle", "photo": "references/marie-visage.png",
   "replique": "sa vraie réplique, celle des candidates", "remarque": "(tour suivant) ses mots du tour d'avant",
   "candidates": [{"id": "marie-claire", "nom": "Claire", "fichier": "audio/voix/marie-claire.mp3", "voice_id": "…",
                   "note": "grave, posée, 2,6 mots/s", "preferee": true}, …]}, …]}
Toutes les candidates se jouent au même niveau perçu (celui de la plus basse), pour qu'on compare des voix et pas des volumes.
Chemins relatifs au dossier de l'ad. À lancer en arrière-plan : le script se termine quand l'utilisateur clique « Envoyer »,
puis affiche ses choix. Le détail est dans validations/<nom>.reponses.json."""
import argparse, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import commun as c, page

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('fichier'); ap.add_argument('--sans-ouvrir', action='store_true'); ap.add_argument('--port', type=int, default=0)
a = ap.parse_args()
R = c.racine(); D = json.loads(Path(a.fichier).read_text(encoding='utf-8'))
ROLES = {r['id']: r for r in D.get('roles', [])}
if not ROLES: c.stop('aucun rôle dans ' + a.fichier)
for r in ROLES.values():
    r.setdefault('nom', r['id'])
    if not r.get('candidates'): c.stop(f"{r['id']} : aucune voix candidate")
    for k in r['candidates']:
        if page.type_de(k['fichier']) != 'audio': c.stop(f"{r['id']} / {k['id']} : {k['fichier']} n'est pas un son")
fichiers = [r['photo'] for r in ROLES.values() if r.get('photo')] + [k['fichier'] for r in ROLES.values() for k in r['candidates']]
page.exiger(R, fichiers)
CANDS = [k for r in ROLES.values() for k in r['candidates']]
with ThreadPoolExecutor(8) as ex: NIV = list(ex.map(lambda k: c.sonie(R / k['fichier']), CANDS))
if any(n is not None for n in NIV):      # toutes au niveau de la plus basse : on compare des voix, pas des volumes
    BAS = min(n for n in NIV if n is not None)
    for k, n in zip(CANDS, NIV): k['gain'] = round(10 ** ((BAS - n) / 20), 3) if n is not None else 1
SORTIE, REP = page.sortie(R, a.fichier)


def accepter(d):
    r = ROLES.get(d.get('id'))
    if not r: return None
    cands = {k['id']: k for k in r['candidates']}
    choix = d.get('choix') if d.get('choix') in cands else None
    v = {'commentaire': str(d.get('commentaire') or '')[:4000]}
    if choix: v.update({'choix': choix, **{k: cands[choix][k] for k in ('nom', 'voice_id', 'fichier') if cands[choix].get(k)}})
    elif d.get('aucune'): v['aucune'] = True
    return r['id'], v


CSS = r"""
.distribution{display:flex;gap:8px;flex-wrap:wrap;padding:0 40px 4px;max-width:1260px;margin:0 auto}
.puce{font:600 12px/1 var(--mono);padding:8px 12px;background:transparent;color:var(--doux)}
.puce.ok{color:var(--vert);border-color:#2e5a43}.puce.ko{color:var(--rouge);border-color:#6b2d26}
main{max-width:1260px;margin:0 auto;padding:14px 40px 140px;display:flex;flex-direction:column;gap:22px}
.role{position:relative;display:grid;grid-template-columns:250px 1fr;gap:34px;padding:30px;background:var(--carte);border:1px solid var(--ligne);
border-radius:24px;animation:monte .5s both;transition:border-color .2s,background .2s}
.role.choisie{border-color:#356049;background:linear-gradient(135deg,#17201b 0%,var(--carte) 55%)}
.role.refusee{border-color:#73322a;background:linear-gradient(135deg,#231613 0%,var(--carte) 55%)}
.qui img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:16px;display:block;cursor:zoom-in;background:#0a0908}
.sansphoto{width:100%;aspect-ratio:3/4;border-radius:16px;display:grid;place-items:center;background:var(--carte2);font:500 90px var(--titre);color:var(--pale)}
.qui h2{font:500 28px/1.12 var(--titre);margin:16px 0 4px}.detail{color:var(--doux);margin:0;font-size:14px}
.etat{position:absolute;top:24px;right:28px;font:600 11px var(--mono);letter-spacing:.18em;text-transform:uppercase;color:var(--pale)}
.role.choisie .etat{color:var(--vert)}.role.refusee .etat{color:var(--rouge)}
blockquote{margin:6px 90px 20px 0;padding-left:18px;border-left:2px solid var(--ambre);font:italic 21px/1.5 var(--titre);color:#e6ddcf}
.remarque{margin:-6px 0 18px;font-size:14px;color:#ecc98c}
.candidates{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.cand{display:grid;grid-template-columns:22px minmax(150px,230px) 1fr auto;align-items:center;gap:18px;padding:12px 14px 12px 18px;
border:1px solid var(--ligne);border-radius:18px;background:var(--carte2);transition:border-color .15s,background .15s}
.cand:hover{border-color:#4a443e}.cand.on{border-color:var(--vert);background:#14261c}
.num{font:600 13px var(--mono);color:var(--pale)}.nom b{display:block;font-size:17px;font-weight:600}.nom small{display:block;color:var(--doux);font-size:13px;line-height:1.35;margin-top:2px}
.pref{display:inline-block;margin-top:4px;font:italic 13px var(--titre);color:var(--ambre)}
.choisir{min-width:120px}.choisir.on{background:var(--vert);border-color:var(--vert);color:#0b1a12}
.pied{display:flex;gap:14px;align-items:flex-start;margin-top:14px}
.aucune{flex:none;background:transparent;color:var(--doux)}.aucune:hover{color:var(--texte)}.aucune.on{background:var(--rouge);border-color:var(--rouge);color:#1c0b08}
.com{display:none;min-height:48px}.role.choisie .com,.role.refusee .com{display:block}
@media (max-width:900px){.distribution{padding:0 18px}main{padding:10px 18px 120px}.role{grid-template-columns:1fr;padding:22px}.qui img,.sansphoto{max-width:240px}
blockquote{margin-right:0}.cand{grid-template-columns:22px 1fr auto}.cand .lecteur{grid-column:1/-1}.pied{flex-direction:column}}
"""

CORPS = '<nav class="distribution" id="distribution" aria-label="Personnages"></nav><main id="roles"></main>'

JS = r"""
const roles=D.roles;roles.forEach(r=>{if(!R[r.id])R[r.id]={}});
const etat=id=>R[id].choix?'ok':R[id].aucune?'ko':'';
function carte(r,n){
 const qui=el('div',{className:'qui'},r.photo?el('img',{src:url(r.photo),alt:r.nom,onclick:()=>lb([{node:el('img',{src:url(r.photo)}),lbl:r.nom,cls:'principal'}])}):el('div',{className:'sansphoto',textContent:(r.nom||'?')[0]}),
  el('h2',{textContent:r.nom}),r.detail?el('p',{className:'detail',textContent:r.detail}):null);
 const liste=el('ol',{className:'candidates'});
 r.candidates.forEach((k,j)=>{const li=el('li',{className:'cand'},el('span',{className:'num',textContent:j+1}),
   el('div',{className:'nom'},el('b',{textContent:k.nom||k.id}),k.note?el('small',{textContent:k.note}):null,k.preferee?el('span',{className:'pref',textContent:'préférée de '+AG}):null),
   lecteur(k.fichier,k.gain),el('button',{type:'button',className:'choisir',onclick:()=>choisir(r.id,k.id)}));li.dataset.id=k.id;liste.append(li)});
 const com=el('textarea',{className:'com',rows:2});com.value=R[r.id].commentaire||'';com.oninput=()=>{R[r.id].commentaire=com.value;plusTard(r.id)};
 const voix=el('div',{className:'voix'},r.replique?el('blockquote',{textContent:'« '+r.replique+' »'}):null,
  r.remarque?el('p',{className:'remarque',textContent:'Ta remarque au tour d\'avant : « '+r.remarque+' »'}):null,liste,
  el('div',{className:'pied'},el('button',{type:'button',className:'aucune',textContent:'Aucune ne convient',onclick:()=>aucune(r.id)}),com));
 const s=el('section',{className:'role',id:'role-'+r.id},qui,voix,el('span',{className:'etat'}));s.style.animationDelay=Math.min(n,8)*70+'ms';return s}
function majRole(id){const v=R[id],s=document.getElementById('role-'+id);
 s.classList.toggle('choisie',!!v.choix);s.classList.toggle('refusee',!!v.aucune);
 s.querySelectorAll('.cand').forEach(li=>{const on=li.dataset.id==v.choix,b=li.querySelector('.choisir');li.classList.toggle('on',on);b.textContent=on?'Choisie ✓':'Choisir';b.setAttribute('aria-pressed',on)});
 const au=s.querySelector('.aucune');au.classList.toggle('on',!!v.aucune);au.setAttribute('aria-pressed',!!v.aucune);
 s.querySelector('.com').placeholder=v.aucune?'Ce qui ne va pas : âge, timbre, débit, accent, énergie… Je cherche d\'autres voix avec ça.':'Une remarque sur cette voix ? (facultatif)';
 s.querySelector('.etat').textContent=v.choix?'Voix choisie':v.aucune?'À refaire':'À choisir';compte()}
function compte(){const ok=roles.filter(r=>etat(r.id)=='ok').length,ko=roles.filter(r=>etat(r.id)=='ko').length;
 $('#compte').replaceChildren(el('b',{textContent:ok+' / '+roles.length}),el('br'),'voix choisies'+(ko?' · '+ko+' à refaire':''));
 $('#distribution').replaceChildren(...roles.map(r=>el('button',{type:'button',className:'puce '+etat(r.id),textContent:(etat(r.id)=='ok'?'✓ ':etat(r.id)=='ko'?'✕ ':'○ ')+r.nom,onclick:()=>allerA('role-'+r.id)})));
 const p=$('#prendre');if(p)p.hidden=!roles.some(r=>!etat(r.id)&&r.candidates.some(k=>k.preferee))}
function choisir(id,kid){const v=R[id];if(v.choix==kid)delete v.choix;else{v.choix=kid;delete v.aucune}majRole(id);noter(id)}
function aucune(id){const v=R[id];if(v.aucune)delete v.aucune;else{v.aucune=true;delete v.choix}majRole(id);noter(id);if(v.aucune)document.querySelector('#role-'+id+' .com').focus()}
if(roles.some(r=>r.candidates.some(k=>k.preferee)))$('#actions').append(el('button',{type:'button',id:'prendre',className:'secondaire',textContent:'Prendre les préférées de '+AG,
 onclick:()=>roles.forEach(r=>{const k=r.candidates.find(k=>k.preferee);if(k&&!etat(r.id))choisir(r.id,k.id)})}));
function envoyer(force){const manque=roles.filter(r=>!etat(r.id)),sans=roles.filter(r=>R[r.id].aucune&&!(R[r.id].commentaire||'').trim());
 if(!force&&(manque.length||sans.length)){const m=[manque.length?manque.length+' personnage(s) sans réponse : '+manque.map(r=>r.nom).join(', ')+'.':'',
   sans.length?'« Aucune ne convient » sans un mot sur ce qui manque : '+sans.map(r=>r.nom).join(', ')+'.':''].filter(Boolean).join(' ');
  bandeau(m,[el('button',{type:'button',textContent:'Y aller',onclick:()=>allerA('role-'+(manque[0]||sans[0]).id)}),el('button',{type:'button',className:'secondaire',textContent:'Envoyer quand même',onclick:()=>envoyer(true)})]);return}
 const ok=roles.filter(r=>etat(r.id)=='ok').length,ko=roles.filter(r=>etat(r.id)=='ko').length;
 terminer(ok+' voix choisie(s)'+(ko?', '+ko+' personnage(s) à refaire : '+AG+' cherche d\'autres voix avec tes remarques.':'.'))}
$('#envoyer').onclick=()=>envoyer(false);
roles.forEach((r,n)=>$('#roles').append(carte(r,n)));roles.forEach(r=>majRole(r.id));
"""

html = page.page(D.get('titre') or 'Les voix', 'Casting voix · ' + Path(R).name, CSS, CORPS, JS, {'roles': list(ROLES.values())},
                 {k: v for k, v in REP.items() if k in ROLES})
envoye = page.servir(R, html, fichiers, SORTIE, REP, accepter, {'page': 'voix', 'entree': a.fichier}, not a.sans_ouvrir, a.port)
ch = [i for i in ROLES if REP.get(i, {}).get('choix')]; ko = [i for i in ROLES if REP.get(i, {}).get('aucune')]
print(f"{'Envoyé' if envoye else 'Pas envoyé'} : {len(ch)} voix choisie(s), {len(ko)} à refaire, {len(ROLES) - len(ch) - len(ko)} sans réponse")
for i, r in ROLES.items():
    v = REP.get(i, {}); com = f" · « {v['commentaire']} »" if v.get('commentaire') else ''
    if v.get('choix'): print(f"  {i} → {v.get('nom') or v['choix']}" + (f" (voice_id {v['voice_id']})" if v.get('voice_id') else '') + com)
    elif v.get('aucune'): print(f"  {i} : aucune ne convient{com or ' (sans commentaire)'}")
    else: print(f'  {i} : sans réponse')
print('détail :', SORTIE)
