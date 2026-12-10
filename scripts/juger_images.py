"""Le juge des images : GPT (Codex) relit chaque image et décide seul si elle part chez l'utilisateur ou si elle se corrige.
Décidé par Charles le 10/12/2026 : « la relecture des images sera dorénavant faite par gpt ». Claude ne re-juge pas : il donne au
juge l'image, ses références, ce qu'elle doit montrer, le plan d'avant (les raccords) et les critères, applique les corrections que le juge écrit, et montre.

  juger_images.py <lot.json> […]        juge chaque image des lots (le format d'image.py : id, sortie, refs, prompt)
  --seulement P07-01 …                  seulement ces images (id ou nom de fichier)
  --remarques validations/x.reponses.json   les mots de l'utilisateur sur la version refusée : le juge vérifie d'abord ce point
  --plans images/lots/departs.json …    où trouver le prompt du plan quand l'image est une retouche (par défaut : departs et arrivées)
  --corriger [--tours 2]                corrige ce que le juge demande (retouche de l'image, ou image refaite), avec image.py, et rejuge
  --placer                              met chaque image retenue à sa place (son dossier, ou images/ pour ce qui sort de images/_retouches/) ; l'ancienne va dans archives/
  --par 10

Les verdicts vont dans validations/juge/ (un fichier par image) et validations/juge/bilan.json. Plusieurs candidats du même plan
(P24-05, P24-05-b, P24-05-c, et les corrections -t1, -t2) : chacun est jugé, puis le juge choisit le meilleur parmi ceux qu'il
valide ; les autres vont dans rebuts/, à côté. Une image que le juge n'a pas validée après les tours reste dans
images/_retouches/ et part chez l'utilisateur avec la note du juge."""
import argparse, json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import commun as c

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('lots', nargs='+'); ap.add_argument('--seulement', nargs='*'); ap.add_argument('--remarques')
ap.add_argument('--plans', nargs='*', default=['images/lots/departs.json', 'images/lots/arrivees.json'])
ap.add_argument('--corriger', action='store_true'); ap.add_argument('--tours', type=int, default=2)
ap.add_argument('--placer', action='store_true'); ap.add_argument('--par', type=int, default=10)
a = ap.parse_args()
R = c.racine()
J = R / 'validations/juge'; J.mkdir(parents=True, exist_ok=True)
T = R / 'images/_retouches'
S = Path(__file__).resolve().parent

CRITERES = """1. Les mains : chaque main visible a cinq doigts (un pouce, quatre doigts), des articulations naturelles ; elle est au bout d'un bras visible de la bonne personne (suis chaque bras depuis l'épaule) ; une main qui tient un objet l'entoure, en contact réel ; deux mains de personnes différentes ne fusionnent pas.
2. Les personnes : le nombre que le texte donne, chacune une fois ; aucun double, aucun inconnu au fond, dans un miroir ou une vitre.
3. Les corps : deux bras, deux jambes, des proportions réelles pour l'âge ; le poids posé (pieds au sol, assise sur le siège) ; les tailles relatives justes (une enfant de 1,20 m arrive à la poitrine d'une femme de 1,63 m).
4. Les visages : chaque personne qui a une référence a exactement son visage, sa couleur de peau, ses cheveux, sa carrure et son âge ; deux yeux dans la même direction ; la tenue est celle que le texte décrit (numéro, brassard, badge, ruban visibles quand la partie du corps l'est).
5. Les regards : chacun regarde où le texte le dit ; personne ne regarde l'objectif si ce n'est pas écrit.
6. L'instant : l'image montre l'instant d'avant l'action décrite, pas son résultat (sauf pour une image d'arrivée).
7. Le lieu : une seule perspective, les verticales droites, chaque meuble entier et posé au sol ; les ombres suivent la lumière ; le lieu a l'apparence de sa référence.
8. Les feuilles : un cahier, une page, un dessin qu'une personne lit, écrit ou dessine lui fait face (vu de la caméra, il peut être la tête en bas) ; une feuille que personne n'utilise, ou montrée à la caméra, est à l'endroit pour le spectateur.
9. Les objets : construits comme en vrai, à leur vraie taille et dans la couleur de leur référence (un téléphone vu de dos montre ses objectifs ; une portière tient à la voiture par ses charnières, à son bord avant ; un but mesure 7,32 × 2,44 m).
10. L'image est verticale : une chose large (stade, terrain, tribune, but, voiture) sort par les bords ; rien n'est resserré ou compressé pour tenir en entier.
11. Aucun texte lisible parasite, aucun logo, aucune marque.
12. La bande de 51 à 66 % de la hauteur (depuis le haut) est libre de visages et de mains ; l'essentiel tient entre 16 et 84 %.
13. Ça ne fait pas IA : peau naturelle (ni cireuse ni lisse), un visage de vraie personne (pas un mannequin), une lumière qui vient du lieu."""

REPONSE = """Réponds UNIQUEMENT par ce JSON, sans rien autour :
{"verdict": "ok" ou "a_corriger",
 "defauts": [{"ou": "la zone précise de l'image", "quoi": "ce qu'on voit", "correction": "en anglais : l'instruction de retouche, précise, de ce qui doit changer et comment"}],
 "refaire": false,
 "note": "une phrase sur l'image"}
« a_corriger » seulement s'il y a au moins un défaut qu'un spectateur verrait à l'écran, sur un téléphone, pendant les quelques secondes du plan. Un défaut mineur va dans la note, pas dans les défauts. « refaire » : true seulement si la composition entière est fausse et qu'une retouche ne suffira pas."""

GARDE = ("This is an EDIT of the first reference image. Keep the image IDENTICAL: the same people, faces, hair, costumes, place, light, "
         "weather, camera, lens and framing; nothing else moves or changes size. Change ONLY this: ")
BANDE = "Keep the band from 51% to 66% of the image height free of faces and hands (subtitles)."
MAINS = ("Every visible hand has exactly five digits (one thumb, four fingers), natural joints, attached to the right arm; a hand that "
         "holds something wraps its fingers around it, in real contact.")


def base(stem):
    """Le nom de la place de l'image : sans le suffixe de candidat (-b, -c…) ni de correction (-t1, -t2)."""
    return re.sub(r'(?:-[b-z]|-t\d+)+$', '', stem)


def lire(p):
    return json.loads((R / p).read_text(encoding='utf-8')) if (R / p).exists() else {}


PLANS = {}
for f in a.plans:
    for x in lire(f).get('images', []): PLANS[base(Path(x['sortie']).stem)] = x
REMARQUES = {}
if a.remarques:
    for k, v in lire(a.remarques).get('reponses', {}).items():
        if v.get('avis') == 'refaire' and v.get('commentaire'): REMARQUES[base(k)] = v['commentaire'].strip()


def json_de(texte):
    m = re.search(r'\{.*\}', texte, re.S)
    try: return json.loads(m.group(0)) if m else None
    except json.JSONDecodeError: return None


def codex(msg, images, sortie):
    cmd = [c.CODEX, 'exec', '-C', str(R), '-s', 'read-only', '--skip-git-repo-check', '-c', 'model_reasoning_effort="high"', '-o', str(sortie)]
    for i in images: cmd += ['-i', str(R / i)]
    r = subprocess.run(cmd + ['--', msg], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    return sortie.read_text(encoding='utf-8') if sortie.exists() else (r.stderr or r.stdout)[-500:]


def juger(x):
    img = Path(x['sortie']); refs = [r for r in x.get('refs', []) if (R / r).exists() and r != x['sortie']][:6]
    prompt = x.get('prompt') or (R / img.with_suffix('.txt')).read_text(encoding='utf-8', errors='replace') if (R / img.with_suffix('.txt')).exists() else x.get('prompt', '')
    plan = PLANS.get(base(img.stem))
    m = re.search(r'THE SHOT BEFORE \((P[\w-]+)\)', (plan or {}).get('prompt', '') or prompt)
    avant = next((f'images/{m.group(1)}{s_}.png' for s_ in ('', '-arrivee', '-depart') if m and (R / f'images/{m.group(1)}{s_}.png').exists()), None)
    if avant in refs or avant == x['sortie']: avant = None
    msg = ("Tu es le relecteur des images d'un film : une ad vidéo verticale, réaliste. Tu n'as pas fait ces images, et ton verdict "
           "décide seul : « ok » l'envoie à l'utilisateur, « a_corriger » la renvoie en correction.\n\n"
           "L'IMAGE À JUGER est la première image jointe." +
           (f" Les suivantes sont ses références, dans l'ordre : {', '.join(Path(r).name for r in refs)} (personnes, lieu, objets : "
            "l'image doit leur être fidèle ; si la première référence est l'image avant retouche, juge le résultat, pas l'avant)." if refs else '') +
           (f" La dernière image jointe est le plan d'avant ({Path(avant).stem}), déjà validé : il sert aux raccords (tenues, côtés, "
            "objets et leur état, lumière), pas au cadrage." if avant else '') +
           f"\n\nCE QUE L'IMAGE DOIT MONTRER (la demande qui l'a faite) :\n{prompt}\n" +
           (f"\nLE PLAN, tel que le film le demande :\n{plan['prompt']}\n" if plan and plan.get('prompt') and plan['prompt'] not in prompt else '') +
           (f"\nL'UTILISATEUR A REFUSÉ LA VERSION PRÉCÉDENTE DE CE PLAN : « {REMARQUES[base(img.stem)]} ». Vérifie d'abord que ce "
            "point est réglé ; s'il ne l'est pas, c'est un défaut. Il a vu cette version précédente et n'a refusé que ce point : ce qui était "
            "déjà ainsi dans la version précédente est validé et ne se rouvre pas (une expression, un geste, un cadrage). Ne signale en plus "
            "que ce que la nouvelle version a cassé ou ajouté.\n" if base(img.stem) in REMARQUES else '') +
           f"\nRegarde l'image en entier, puis chaque main, chaque visage, chaque objet, chaque bord, à 100 %. Les critères :\n{CRITERES}\n\n{REPONSE}")
    brut = codex(msg, [x['sortie']] + refs + ([avant] if avant else []), J / f'{img.stem}.reponse.md')
    v = json_de(brut) or {'verdict': 'sans_reponse', 'defauts': [], 'note': brut[-300:]}
    v.update(id=x['id'], image=x['sortie'])
    (J / f'{img.stem}.json').write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding='utf-8')
    return v


def choisir(vs):
    """Plusieurs candidats validés pour la même place : le juge choisit."""
    if len(vs) == 1: return vs[0]
    msg = (f"Voici {len(vs)} versions de la même image d'un film (images 1 à {len(vs)}), toutes sans défaut bloquant. Le plan :\n"
           f"{(PLANS.get(base(Path(vs[0]['image']).stem)) or {}).get('prompt', '')}\n\nLaquelle montre le mieux ce plan et fait le "
           'plus vrai ? Réponds UNIQUEMENT par ce JSON : {"choix": numéro, "pourquoi": "une phrase"}')
    r = json_de(codex(msg, [v['image'] for v in vs], J / f"choix-{base(Path(vs[0]['image']).stem)}.md")) or {}
    k = r.get('choix', 1)
    gagnant = vs[k - 1] if isinstance(k, int) and 1 <= k <= len(vs) else vs[0]
    gagnant['choix'] = r.get('pourquoi', '')
    return gagnant


def compagnons(png):
    return [png] + [png.with_name(png.stem + e) for e in ('.refs.json', '.txt') if png.with_name(png.stem + e).exists()]


DEPLACES = {}


def deplacer(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    for f in compagnons(src): shutil.move(f, dest.with_name(dest.stem + f.name[len(src.stem):]))
    DEPLACES[src.relative_to(R).as_posix()] = dest.relative_to(R).as_posix()


PLACE = {}   # base → dossier de l'image à sa place (references/…, images/)


def dossier(chemin):
    p = R / chemin
    return p.parent if p.parent != T else PLACE.get(base(p.stem), R / 'images')


def placer(v):
    src = R / v['image']; dest = dossier(v['image']) / f"{base(src.stem)}.png"
    if src == dest or not src.exists(): return v['image']
    if dest.exists():
        arch, n = dest.parent / 'archives' / dest.name, 1
        while arch.exists(): arch = dest.parent / 'archives' / f'{dest.stem}-v{n}.png'; n += 1
        deplacer(dest, arch)
    deplacer(src, dest)
    return dest.relative_to(R).as_posix()


def corriger(vs, tour):
    """Une retouche par image à corriger (ou l'image refaite depuis son plan) → image.py → les nouvelles entrées à juger."""
    lot = []
    for v in vs:
        img = Path(v['image']); x = ENTREES[v['image']]
        if v.get('refaire') and PLANS.get(base(img.stem)):
            p = PLANS[base(img.stem)]
            lot.append(dict(p, id=f"{base(img.stem)}-t{tour}", sortie=f"images/_retouches/{base(img.stem)}-t{tour}.png"))
            continue
        quoi = ' '.join(d.get('correction', '') for d in v.get('defauts', []) if d.get('correction'))
        refs = [v['image']] + [r for r in x.get('refs', []) if r != v['image'] and not r.startswith(('images/P', 'images/_retouches', 'images/archives'))][:4]
        lot.append({'id': f"{base(img.stem)}-t{tour}", 'sortie': f"images/_retouches/{base(img.stem)}-t{tour}.png", 'refs': refs,
                    'prompt': GARDE + quoi + ' ' + BANDE + (' ' + MAINS if re.search(r'hand|finger|thumb|wrist', quoi, re.I) else '')})
    if not lot: return []
    f = R / f'images/lots/corrections-t{tour}.json'
    f.write_text(json.dumps({'commun': '', 'images': lot}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\ncorrections, tour {tour} : {len(lot)} image(s) → {f.relative_to(R)}', flush=True)
    subprocess.run([sys.executable, str(S / 'image.py'), str(f), '--par', str(a.par)], cwd=R)
    return [x for x in lot if (R / x['sortie']).exists()]


ENTREES = {}
for f in a.lots:
    for x in lire(f).get('images', []):
        if a.seulement and x['id'] not in a.seulement and Path(x['sortie']).stem not in a.seulement and base(x['id']) not in a.seulement: continue
        if (R / x['sortie']).exists(): ENTREES[x['sortie']] = x
        if (R / x['sortie']).parent != T: PLACE.setdefault(base(Path(x['sortie']).stem), (R / x['sortie']).parent)
if not ENTREES: c.stop('aucune image à juger (les sorties des lots existent-elles ?)')
print(f'{len(ENTREES)} image(s) à juger, {a.par} à la fois', flush=True)

with ThreadPoolExecutor(a.par) as ex: verdicts = list(ex.map(juger, ENTREES.values()))
for v in verdicts: print(f"  {Path(v['image']).stem} : {v['verdict']}" + (' — ' + ' ; '.join(d.get('quoi', '') for d in v['defauts']) if v['defauts'] else ''), flush=True)

tour = 1
while a.corriger and tour <= a.tours:
    places_ok = {base(Path(v['image']).stem) for v in verdicts if v['verdict'] == 'ok'}
    garde = {}
    for v in verdicts:   # une correction par place, depuis son dernier essai
        if v['verdict'] != 'ok' and base(Path(v['image']).stem) not in places_ok: garde[base(Path(v['image']).stem)] = v
    nouvelles = corriger(list(garde.values()), tour)
    if not nouvelles: break
    for x in nouvelles: ENTREES[x['sortie']] = x
    with ThreadPoolExecutor(a.par) as ex: nv = list(ex.map(juger, nouvelles))
    for v in nv: print(f"  {Path(v['image']).stem} : {v['verdict']}" + (' — ' + ' ; '.join(d.get('quoi', '') for d in v['defauts']) if v['defauts'] else ''), flush=True)
    verdicts += nv; tour += 1

# une image par place : le meilleur candidat validé, choisi par le juge
par_place = {}
for v in verdicts: par_place.setdefault(base(Path(v['image']).stem), []).append(v)
bilan = (json.loads((J / 'bilan.json').read_text(encoding='utf-8')) if (J / 'bilan.json').exists() else {})
for place, vs in sorted(par_place.items()):
    ok = [v for v in vs if v['verdict'] == 'ok']
    retenu = choisir(ok) if ok else vs[-1]
    for v in vs:
        if v is not retenu and a.placer and (R / v['image']).exists() and '/_retouches/' in v['image']:
            deplacer(R / v['image'], (R / v['image']).parent / 'rebuts' / Path(v['image']).name)
    chemin = placer(retenu) if a.placer and retenu['verdict'] == 'ok' else retenu['image']
    bilan[place] = {'verdict': retenu['verdict'], 'image': chemin, 'note': retenu.get('note', ''), 'choix': retenu.get('choix', ''),
                    'defauts': retenu.get('defauts', []), 'candidats': len(vs)}
    print(f"{place} : {retenu['verdict']} → {chemin}" + (f"  ({retenu['choix']})" if retenu.get('choix') else ''))

# les .refs.json des images déplacées suivent les fichiers déplacés (jamais ceux des autres images : une image faite depuis
# l'ancienne version doit rester signalée comme périmée par suivi.py)
for dest in set(DEPLACES.values()):
    f = R / Path(dest).with_suffix('.refs.json')
    if f.exists():
        d = json.loads(f.read_text(encoding='utf-8'))
        d['refs'] = {DEPLACES.get(k, k): h for k, h in d.get('refs', {}).items()}
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
(J / 'bilan.json').write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding='utf-8')
n_ok = sum(1 for p in par_place if bilan[p]['verdict'] == 'ok')
print(f"\nBilan : {n_ok} validée(s) par le juge sur {len(par_place)} ; le détail : {J.relative_to(R)}/bilan.json")
