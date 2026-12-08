"""Images par Codex CLI (GPT, Sunburst), 0 $ d'API. Un lot = un JSON ; plusieurs images en parallèle.
  image.py <lot.json> [--par 4] [--seulement id1 id2] [--derogation "raison"]
Aucun visuel avant la validation du scénario enrichi (étape 3, projet.py valider decoupage) : refus, sauf --derogation si l'utilisateur l'a demandé.
lot.json : {"commun": "consignes valables pour toutes (style, appareil, grain ; la phrase de lumière seulement si toutes sont dans le même lieu : un lot par lieu)",
            "images": [{"id": "marie-A", "sortie": "references/marie-A.png", "prompt": "…", "refs": ["references/x.png"]}]}
Chemins relatifs au dossier de l'ad. 5 références au plus par image. Une image déjà présente est sautée : pour la refaire, ranger
l'ancienne dans archives/ (la nouvelle reprend son chemin), ou changer l'id ou le nom.
Chaque image faite depuis des références garde leur empreinte dans <nom>.refs.json : suivi.py signale l'image si l'une d'elles change."""
import argparse, hashlib, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('lot'); ap.add_argument('--par', type=int, default=4); ap.add_argument('--seulement', nargs='*')
ap.add_argument('--derogation', help="un visuel avant la validation du scénario enrichi, si l'utilisateur l'a demandé : la raison")
a = ap.parse_args()
R = c.racine(); lot = json.loads(Path(a.lot).read_text(encoding='utf-8')); J = R / 'images' / '_journaux'; J.mkdir(parents=True, exist_ok=True)
P = c.lire_projet(R)
if 'decoupage' in P['etapes'] and not c.validee(P, 'decoupage'):     # absente d'une ad créée avant cette étape : pas de contrôle
    if not a.derogation:
        c.stop("aucun visuel avant la validation du scénario enrichi (étape 3) : le faire valider (projet.py valider decoupage \"…\"), "
               "ou passer --derogation \"raison\" si l'utilisateur l'a demandé.")
    with c.ouvrir_projet(R) as p:
        p['decisions'].append({'quand': time.strftime('%Y-%m-%d %H:%M'), 'texte': f"visuels avant le scénario enrichi ({Path(a.lot).name}) : {a.derogation}"})


def format_ok(out):
    im = Image.open(out)
    if im.mode != 'RGB': im.convert('RGB').save(out)
    w, h = im.size
    return f'{w}x{h}' + ('' if abs(w / h - 9 / 16) < 0.02 else '  ATTENTION : pas en 9:16')


def empreinte(f):
    return hashlib.md5(Path(f).read_bytes()).hexdigest()


def faire(j):
    out = R / j['sortie']; refs = [R / r for r in j.get('refs', [])]
    if out.exists(): return j['id'], 'déjà là'
    if len(refs) > 5: return j['id'], 'REFUS : plus de 5 références (les assembler en planche)'
    absents = [str(r) for r in refs if not r.exists()]
    if absents: return j['id'], 'REFUS : référence absente ' + ', '.join(absents)
    out.parent.mkdir(parents=True, exist_ok=True)
    msg = ("Use your image generation tool to create exactly ONE image, vertical 9:16, at the highest quality, delivered at 1088 x 1920 pixels.\n\n"
           + (lot.get('commun', '') + '\n\n') + j['prompt']
           + ('\n\nAttached reference images, in order: ' + '; '.join(f"{i + 1} = {r.name}" for i, r in enumerate(refs)) + '. Keep every identity, object and place exactly as in the references.' if refs else '')
           + f"\n\nBefore saving, look at the result: count hands and fingers, check proportions and left/right hands; regenerate if wrong (3 tries at most). Save it as {out} (PNG, RGB) and write the exact prompt sent to the image tool to {out.with_suffix('.txt')}. Write nothing else.")
    cmd = [c.CODEX, 'exec', '-C', str(R), '-s', 'workspace-write', '--skip-git-repo-check', '-c', 'model_reasoning_effort="medium"']
    for r in refs: cmd += ['-i', str(r)]
    t = time.time()
    with open(J / f"{j['id']}.log", 'w') as log:
        subprocess.run(cmd + ['--', msg], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    if not out.exists(): return j['id'], f"PAS D'IMAGE (voir images/_journaux/{j['id']}.log ; quota Codex ou modération)"
    if refs: out.with_suffix('.refs.json').write_text(json.dumps({'refs': {n: empreinte(r) for n, r in zip(j['refs'], refs)}}, indent=1), encoding='utf-8')
    return j['id'], f'OK {format_ok(out)} en {time.time() - t:.0f} s'


todo = [j for j in lot['images'] if not a.seulement or j['id'] in a.seulement]
with ThreadPoolExecutor(a.par) as ex:
    for i, m in ex.map(faire, todo): print(f'{i} : {m}', flush=True)
