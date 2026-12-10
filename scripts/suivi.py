"""Où en est la validation, à lancer après chaque « Envoyer » et avant de rouvrir une page.
Pour chaque page (visages, assets, personnages, voix, tours compris) : ce qui est validé, à refaire (avec ses mots), ou en attente.
Puis les images périmées : faites depuis une référence qui a changé depuis (un lieu refait, un visage rechoisi).
  suivi.py [--page visages]
Une page = une famille de fichiers validations/<nom>.json, <nom>-2.json, <nom>-3.json… Pour un élément, le dernier tour qui le contient fait foi.
Les pages de l'étape 4 : visages, assets, voix (phase 1), personnages (phase 2). Quand la phase 1 est validée, il le dit : les tenues peuvent partir."""
import argparse, hashlib, json, re
from pathlib import Path
import commun as c

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--page', help='une seule famille de pages (ex. visages)')
a = ap.parse_args()
R = c.racine(); V = R / 'validations'


def lire(p):
    try: return json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError): return None


def genre(d):
    if isinstance(d, list): return 'assets', d
    if not isinstance(d, dict): return None, []
    for cle, g in (('personnages', 'visages'), ('roles', 'voix'), ('elements', 'assets')):
        if isinstance(d.get(cle), list): return g, d[cle]
    return None, []


# Les réponses envoyées, par page d'entrée : la dernière envoyée fait foi.
envoyees = {}
for p in sorted(V.glob('*.reponses.json'), key=lambda p: p.stat().st_mtime):
    d = lire(p)
    if d and d.get('termine') and d.get('entree'):
        envoyees[Path(d['entree']).name] = d.get('reponses', {})

familles = {}
for p in V.glob('*.json'):
    if p.name.endswith('.reponses.json'): continue
    g, items = genre(lire(p))
    if not g: continue
    m = re.fullmatch(r'(.+?)(?:-(\d+))?', p.stem)
    familles.setdefault(m[1], []).append((int(m[2] or 1), p, g, items))

reste = {'à refaire': 0, 'en attente': 0}
for nom in sorted(familles):
    if a.page and nom != a.page: continue
    tours = sorted(familles[nom], key=lambda t: t[0])
    courant = {}
    for n, p, g, items in tours:
        for it in items:
            if isinstance(it, dict) and it.get('id'): courant[it['id']] = (n, p, g, it)
    lignes, compte = [], {'validé': 0, 'à refaire': 0, 'en attente': 0}
    for i, (n, p, g, it) in courant.items():
        rep = envoyees.get(p.name)
        if rep is None:
            etat, quoi = 'en attente', f'page {p.name} pas encore envoyée'
        else:
            v = rep.get(i, {})
            if g == 'assets':
                ok = v.get('avis', 'ok') != 'refaire'
                etat, quoi = ('validé', '') if ok else ('à refaire', f"« {v.get('commentaire')} »" if v.get('commentaire') else 'sans commentaire')
            elif v.get('choix'):
                etat, quoi = 'validé', v.get('fichier') or v.get('nom') or v['choix']
            elif v.get('aucun') or v.get('aucune'):
                etat, quoi = 'à refaire', f"« {v.get('commentaire')} »" if v.get('commentaire') else 'sans commentaire'
            else:
                etat, quoi = 'en attente', 'sans réponse'
        compte[etat] += 1
        if etat != 'validé' or g != 'assets':
            lignes.append(f"  {etat:<10} {i}" + (f' (tour {n})' if n > 1 else '') + (f' : {quoi}' if quoi else ''))
    for k in reste: reste[k] += compte[k]
    print(f"{nom} ({tours[-1][2]}, {len(tours)} tour(s)) : {compte['validé']} validé(s), {compte['à refaire']} à refaire, {compte['en attente']} en attente")
    for l in lignes: print(l)

perimees = []
for f in R.rglob('*.refs.json'):
    if {'archives', 'rebuts'} & set(f.relative_to(R).parts): continue   # les anciennes versions et les candidats écartés
    base = f.name[:-len('.refs.json')]
    image = next((f.parent / (base + e) for e in ('.png', '.jpg', '.jpeg', '.webp') if (f.parent / (base + e)).exists()), None)
    if not image: continue
    for ref, md5 in (lire(f) or {}).get('refs', {}).items():
        rp = R / ref
        if not rp.exists() or hashlib.md5(rp.read_bytes()).hexdigest() != md5:
            perimees.append(f"  {image.relative_to(R)} ← {ref} {'a disparu' if not rp.exists() else 'a changé depuis'}")
if perimees and not a.page:
    print(f'périmées ({len(perimees)}) : à refaire depuis la nouvelle référence, puis à remontrer')
    for l in perimees: print(l)

total = reste['à refaire'] + reste['en attente'] + (0 if a.page else len(perimees))
manque = [] if a.page else [p for p in ('visages', 'assets', 'voix', 'personnages') if p not in familles]
if not familles: print('aucune page dans validations/')
elif total == 0 and not manque: print('Tout est validé.')
elif total == 0:
    print('Tout ce qui a été montré est validé. Pas encore de page : ' + ', '.join(manque) + '.')
    if 'personnages' in manque and 'visages' not in manque and 'assets' not in manque:
        print('Phase 1 validée : les personnages dans leurs tenues (phase 2) peuvent partir.')
else: print(f"Reste : {reste['à refaire']} à refaire, {reste['en attente']} en attente" + ('' if a.page else f', {len(perimees)} périmée(s)') + '.')
