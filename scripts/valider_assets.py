"""Page de validation des assets : images, plans vidéo, musiques, ambiances, bruitages, tous sur une seule page, en grand.
Tout est validé par défaut. L'utilisateur invalide ce qui ne va pas et écrit le problème : c'est ce qu'on regénère.
Un clic sur une image ou une vidéo l'ouvre en plein écran (référence et version d'avant à côté, ← → pour passer à la suivante).
  valider_assets.py <assets.json> [--sans-ouvrir] [--port N]
assets.json : {"titre": "Les références", "elements": [
  {"id": "marie-bistrot", "groupe": "Marie", "titre": "Marie au bistrot", "fichier": "references/personnages/marie-bistrot.png",
   "type": "image|video|audio" (facultatif : déduit de l'extension), "reference": "…" (facultatif, montrée en incrustation),
   "note": "la phrase du plan, ce qu'il faut regarder…",
   "avant": "references/personnages/archives/marie-bistrot-v1.png" (tour suivant : la version refusée), "remarque": "ses mots du tour d'avant"}, …]}
Une simple liste d'éléments est acceptée aussi. Chemins relatifs au dossier de l'ad. À lancer en arrière-plan : le script se termine
quand l'utilisateur clique « Envoyer », puis affiche ce qui est à refaire. Le détail est dans validations/<nom>.reponses.json."""
import argparse, json
from pathlib import Path
import commun as c, page

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('fichier'); ap.add_argument('--sans-ouvrir', action='store_true'); ap.add_argument('--port', type=int, default=0)
a = ap.parse_args()
R = c.racine(); D = json.loads(Path(a.fichier).read_text(encoding='utf-8'))
if isinstance(D, list): D = {'elements': D}
E = D.get('elements', [])
if not E: c.stop('aucun élément dans ' + a.fichier)
if len({e['id'] for e in E}) != len(E): c.stop('deux éléments ont le même id')
for e in E:
    e['type'] = e.get('type') or page.type_de(e['fichier'])
    if e['type'] not in page.TYPES: c.stop(f"{e['id']} : type inconnu pour {e['fichier']}")
    if e.get('reference') and page.type_de(e['reference']) != 'image': c.stop(f"{e['id']} : la référence doit être une image")
    if e.get('avant') and page.type_de(e['avant']) != e['type']: c.stop(f"{e['id']} : la version d'avant n'est pas du même type")
fichiers = [e[k] for e in E for k in ('fichier', 'reference', 'avant') if e.get(k)]
page.exiger(R, fichiers)
SORTIE, REP = page.sortie(R, a.fichier)
IDS = {e['id'] for e in E}
for e in E: REP.setdefault(e['id'], {'avis': 'ok', 'commentaire': ''})
for k in [k for k in REP if k not in IDS]: del REP[k]


def accepter(d):
    if d.get('id') not in IDS: return None
    return d['id'], {'avis': 'refaire' if d.get('avis') == 'refaire' else 'ok', 'commentaire': str(d.get('commentaire') or '')[:4000]}


CSS = r"""
.actions .filtre{padding:9px 15px;font-size:14px;background:transparent;color:var(--doux)}.actions .filtre.on{color:var(--texte);border-color:#6a6259;background:var(--carte2)}
main{padding:0 40px 140px}
.groupe h2{font:500 26px/1.1 var(--titre);margin:30px 0 14px;display:flex;align-items:baseline;gap:12px}.groupe h2 span{font:12px var(--mono);color:var(--pale);letter-spacing:.08em}
.grille{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:20px}
.asset{display:flex;flex-direction:column;background:var(--carte);border:1px solid var(--ligne);border-radius:20px;overflow:hidden;animation:monte .45s both;transition:border-color .2s,box-shadow .2s}
.asset.ko{border-color:var(--rouge);box-shadow:0 0 0 1px var(--rouge),0 18px 40px -18px rgba(240,96,79,.45)}
.cadre{position:relative;height:460px;display:flex;align-items:center;justify-content:center;background:#0a0908;cursor:zoom-in;overflow:hidden}
.cadre>img,.cadre>video{width:100%;height:100%;object-fit:contain;display:block;transition:opacity .2s,filter .2s}
.cadre>video{cursor:default}
.cadre.son{height:auto;min-height:150px;cursor:default;padding:26px 22px;display:flex;flex-direction:column;justify-content:center;align-items:stretch;gap:14px;
background:repeating-linear-gradient(90deg,#141210 0 3px,#0c0b0a 3px 9px)}
.cadre.son .lbl{font:600 11px var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--doux)}
.asset.ko .cadre>img,.asset.ko .cadre>video{opacity:.55;filter:grayscale(.4)}
.inset{position:absolute;left:12px;bottom:12px;width:27%;margin:0;border-radius:9px;overflow:hidden;border:1px solid rgba(255,255,255,.28);box-shadow:0 8px 24px rgba(0,0,0,.6)}
.inset img{width:100%;display:block}.inset figcaption{position:absolute;top:5px;left:6px;font:600 10px var(--mono);letter-spacing:.12em;background:rgba(0,0,0,.65);padding:2px 6px;border-radius:5px}
.cadre.vid .inset{top:12px;bottom:auto;width:22%}
.refait{position:absolute;top:12px;right:12px;font:700 10px var(--mono);letter-spacing:.16em;text-transform:uppercase;background:var(--ambre);color:#151210;padding:5px 9px;border-radius:999px}
.tampon{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%) rotate(-8deg);font:700 22px var(--mono);letter-spacing:.22em;text-transform:uppercase;color:var(--rouge);
border:3px solid var(--rouge);padding:8px 16px;border-radius:8px;background:rgba(14,13,12,.7);opacity:0;pointer-events:none;transition:opacity .2s}
.asset.ko .tampon{opacity:1}
.cadre.son .tampon{top:14px;left:auto;right:14px;transform:rotate(-4deg);font-size:12px;border-width:2px;padding:5px 10px}
.cadre.vid .refait{right:58px}
.loupe{position:absolute;top:10px;right:10px;width:38px;height:38px;padding:0;background:rgba(0,0,0,.6);font-size:16px}
.info{padding:15px 16px 17px;display:flex;flex-direction:column;gap:9px}
.ligne1{display:flex;align-items:center;gap:10px}.ligne1 b{flex:1;min-width:0;font-size:16px;font-weight:600}
.statut{font:600 11px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--vert)}.ko .statut{color:var(--rouge)}
.bascule{padding:9px 15px;font-size:14px;background:transparent}.bascule:hover{border-color:var(--rouge);color:#ffb3a8}
.ko .bascule{background:transparent;color:var(--doux)}.ko .bascule:hover{border-color:var(--vert);color:var(--vert)}
.note{margin:0;color:var(--doux);font-size:14px}.remarque{margin:0;font-size:14px;color:#ecc98c}
.com{display:none;min-height:70px}.ko .com{display:block}
.masque{display:none!important}
.lb-info{display:grid;grid-template-columns:1fr auto;gap:10px 16px;align-items:start;max-width:1100px;margin:0 auto;padding:16px 18px;border:1px solid var(--ligne);border-radius:16px;background:var(--carte)}
.lb-info.ko{border-color:var(--rouge)}.lb-info .com{grid-column:1/-1}.lb-info b{font-size:17px}.lb-info .note,.lb-info .remarque{margin-top:3px}
@media (max-width:760px){main{padding:0 14px 120px}.grille{grid-template-columns:1fr}.cadre{height:380px}}
"""

CORPS = '<main id="assets"></main>'

JS = r"""
const E=D.elements;let filtre='tout',lbId=null;
const ko=id=>R[id].avis=='refaire',nom=e=>e.titre||e.id;
function visuel(e,f,auto){return e.type=='image'?el('img',{src:url(f),alt:nom(e),loading:'lazy'}):e.type=='video'?video(f,auto):lecteur(f)}
function carte(e,n){
 const cadre=el('div',{className:'cadre'+(e.type=='audio'?' son':e.type=='video'?' vid':'')});
 if(e.type=='audio'){cadre.append(el('span',{className:'lbl',textContent:e.avant?'Nouvelle version':'Écouter'}),lecteur(e.fichier));if(e.avant)cadre.append(el('span',{className:'lbl',textContent:'Avant'}),lecteur(e.avant))}
 else{cadre.append(visuel(e,e.fichier));cadre.onclick=ev=>{if(ev.target.tagName!='VIDEO')voir(e.id)};
  if(e.reference)cadre.append(el('figure',{className:'inset'},el('img',{src:url(e.reference),alt:'référence'}),el('figcaption',{textContent:'RÉF.'})));
  if(e.type=='video')cadre.append(el('button',{type:'button',className:'loupe','aria-label':'Plein écran',textContent:'⤢',onclick:ev=>{ev.stopPropagation();voir(e.id)}}))}
 if(e.avant&&e.type!='audio')cadre.append(el('span',{className:'refait',title:'Clique pour comparer avec la version d\'avant',textContent:'Refait'}));
 cadre.append(el('span',{className:'tampon',textContent:'À refaire'}));
 const com=zoneCom(e);
 const info=el('div',{className:'info'},el('div',{className:'ligne1'},el('b',{textContent:nom(e)}),el('span',{className:'statut'}),el('button',{type:'button',className:'bascule',onclick:()=>basculer(e.id)})),
  e.note?el('p',{className:'note',textContent:e.note}):null,e.remarque?el('p',{className:'remarque',textContent:'Ta remarque d\'avant : « '+e.remarque+' »'}):null,com);
 const art=el('article',{className:'asset',id:'a-'+e.id},cadre,info);art.style.animationDelay=Math.min(n,14)*35+'ms';return art}
function zoneCom(e){const t=el('textarea',{className:'com',rows:3,placeholder:'Ce qui ne va pas, et ce que tu veux à la place. Je le refais avec ça.'});t.value=R[e.id].commentaire||'';t.dataset.id=e.id;
 t.oninput=()=>{R[e.id].commentaire=t.value;document.querySelectorAll('textarea[data-id="'+CSS.escape(e.id)+'"]').forEach(x=>x!==t&&(x.value=t.value));plusTard(e.id)};return t}
function maj(id){const art=document.getElementById('a-'+id),k=ko(id);art.classList.toggle('ko',k);
 art.querySelector('.statut').textContent=k?'À refaire':'Validé';const b=art.querySelector('.bascule');b.textContent=k?'Revalider':'Invalider';b.setAttribute('aria-pressed',k);
 compte();filtrer()}
function basculer(id){R[id].avis=ko(id)?'ok':'refaire';maj(id);noter(id);
 if(lbId==id)voir(id);const t=(lbId==id?$('#lb .com'):document.querySelector('#a-'+CSS.escape(id)+' .com'));if(ko(id)&&t)t.focus()}
function compte(){const n=E.filter(e=>ko(e.id)).length;
 $('#compte').replaceChildren(el('b',{textContent:E.length-n}),' validé(s) · ',el('b',{textContent:n,style:n?'color:var(--rouge)':''}),' à refaire');
 $('#f-ko').textContent='À refaire ('+n+')'}
function filtrer(){document.querySelectorAll('.asset').forEach(a=>a.classList.toggle('masque',filtre=='ko'&&!a.classList.contains('ko')));
 document.querySelectorAll('.groupe').forEach(g=>g.classList.toggle('masque',!g.querySelector('.asset:not(.masque)')));
 $('#f-tout').classList.toggle('on',filtre=='tout');$('#f-ko').classList.toggle('on',filtre=='ko')}
const visibles=()=>E.filter(e=>e.type!='audio'&&(filtre=='tout'||ko(e.id)));
function voir(id){const e=E.find(x=>x.id==id);lbId=id;const p=[];
 if(e.reference)p.push({lbl:'Référence',node:el('img',{src:url(e.reference)}),cls:'cote'});
 p.push({lbl:nom(e)+(e.avant?' · nouvelle version':''),node:visuel(e,e.fichier,true),cls:'principal'});
 if(e.avant)p.push({lbl:'Avant',node:visuel(e,e.avant),cls:'cote'});
 const bas=el('div',{className:'lb-info'+(ko(id)?' ko':'')},el('div',{},el('b',{textContent:nom(e)}),el('span',{className:'statut',style:'margin-left:12px',textContent:ko(id)?'À refaire':'Validé'}),
   e.note?el('p',{className:'note',textContent:e.note}):null,e.remarque?el('p',{className:'remarque',textContent:'Ta remarque d\'avant : « '+e.remarque+' »'}):null),
  el('button',{type:'button',className:'bascule',textContent:ko(id)?'Revalider':'Invalider',onclick:()=>basculer(id)}),ko(id)?zoneCom(e):null);
 if(ko(id))bas.querySelector('.com').style.display='block';
 lb(p,bas,visibles().length>1?d=>{const L=visibles(),k=L.findIndex(x=>x.id==lbId);if(!L.length)return lbFermer();voir(L[((k<0?0:k+d)+L.length)%L.length].id)}:null)}
window.apresLb=()=>{const id=lbId;lbId=null;if(id)allerA('a-'+id)};
function envoyer(force){const k=E.filter(e=>ko(e.id)),sans=k.filter(e=>!(R[e.id].commentaire||'').trim());
 if(!force&&sans.length){bandeau(sans.length+' élément(s) à refaire sans un mot sur le problème : '+sans.map(nom).join(', ')+'. Sans ça, je devrai deviner.',
  [el('button',{type:'button',textContent:'Y aller',onclick:()=>{allerA('a-'+sans[0].id);setTimeout(()=>document.querySelector('#a-'+CSS.escape(sans[0].id)+' .com').focus(),500)}}),
   el('button',{type:'button',className:'secondaire',textContent:'Envoyer quand même',onclick:()=>envoyer(true)})]);return}
 terminer(k.length?k.length+' à refaire, '+(E.length-k.length)+' validé(s). '+AGm+' refait les éléments invalidés avec tes remarques, puis te remontre seulement ceux-là.':'Tout est validé ('+E.length+').')}
$('#actions').append(el('button',{type:'button',id:'f-tout',className:'filtre on',textContent:'Tout ('+E.length+')',onclick:()=>{filtre='tout';filtrer()}}),
 el('button',{type:'button',id:'f-ko',className:'filtre',onclick:()=>{filtre='ko';filtrer()}}));
$('#envoyer').onclick=()=>envoyer(false);
const groupes=[...new Set(E.map(e=>e.groupe||''))];let n=0;
groupes.forEach(g=>{const L=E.filter(e=>(e.groupe||'')==g);$('#assets').append(el('section',{className:'groupe'},g?el('h2',{},g,el('span',{textContent:L.length+' élément(s)'})):null,el('div',{className:'grille'},...L.map(e=>carte(e,n++)))))});
E.forEach(e=>maj(e.id));
"""

html = page.page(D.get('titre') or 'Les assets', 'Validation des assets · ' + Path(R).name, CSS, CORPS, JS, {'elements': E}, REP)
envoye = page.servir(R, html, fichiers, SORTIE, REP, accepter, {'page': 'assets', 'entree': a.fichier}, not a.sans_ouvrir, a.port)
ko = [e for e in E if REP[e['id']]['avis'] == 'refaire']
print(f"{'Envoyé' if envoye else 'Pas envoyé'} : {len(E) - len(ko)} validé(s), {len(ko)} à refaire")
for e in ko:
    print(f"  à refaire {e['id']} ({e['fichier']}) : " + (f"« {REP[e['id']]['commentaire']} »" if REP[e['id']]['commentaire'] else 'sans commentaire'))
print('détail :', SORTIE)
