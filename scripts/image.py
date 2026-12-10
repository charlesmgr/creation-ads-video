"""Images par GPT (Codex CLI, Sunburst) ou par Antigravity CLI (Gemini), 0 $ d'API. Un lot = un JSON ; 20 images à la fois.
  image.py <lot.json> [--par 20] [--seulement id1 id2] [--moteur gpt|antigravity] [--derogation "raison"]
Le moteur : celui de l'ad (projet.py images gpt|antigravity), ou --moteur pour ce lot ; une image peut imposer le sien ("outil").
Sans moteur choisi : refus. On demande à l'utilisateur sur quel modèle il veut travailler, puis on le note.
  GPT : 1088 x 1920. Antigravity : la plus grande taille qu'il donne (768 x 1376 relevé le 04/12/2026) ; son quota d'images est
  court et revient après quelques heures.
20 images partent en même temps (--par) ; dès qu'une finit, la suivante part, et chacune s'affiche dès qu'elle est faite.
Un quota épuisé est détecté : le reste du lot n'est plus envoyé à ce moteur. Relancer le même lot à son retour, ou l'autre moteur
(--moteur) : les images déjà faites sont sautées.
Aucun visuel avant la validation du scénario enrichi (étape 3, projet.py valider decoupage) : refus, sauf --derogation si l'utilisateur l'a demandé.
lot.json : {"commun": "consignes valables pour toutes (style, appareil, grain ; la phrase de lumière seulement si toutes sont dans le même lieu : un lot par lieu)",
            "images": [{"id": "marie-A", "sortie": "references/marie-A.png", "prompt": "…", "refs": ["references/x.png"]},
                       {"id": "marie-agy", "sortie": "references/visages/marie-agy.png", "prompt": "…", "outil": "antigravity"}]}
Chemins relatifs au dossier de l'ad. 5 références au plus par image. Une image déjà présente est sautée : pour la refaire, ranger
l'ancienne dans archives/ (la nouvelle reprend son chemin), ou changer l'id ou le nom.
Chaque image faite depuis des références garde leur empreinte dans <nom>.refs.json : suivi.py signale l'image si l'une d'elles change."""
import argparse, hashlib, json, re, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('lot'); ap.add_argument('--par', type=int, default=20, help='images en même temps (20)'); ap.add_argument('--seulement', nargs='*')
ap.add_argument('--moteur', help='gpt ou antigravity, pour ce lot (sinon celui de l\'ad)')
ap.add_argument('--derogation', help="un visuel avant la validation du scénario enrichi, si l'utilisateur l'a demandé : la raison")
a = ap.parse_args()
R = c.racine(); lot = json.loads(Path(a.lot).read_text(encoding='utf-8')); J = R / 'images' / '_journaux'; J.mkdir(parents=True, exist_ok=True)
P = c.lire_projet(R)


def moteur_de(nom):
    n = (nom or '').strip().lower()
    if n in ('gpt', 'codex', 'sunburst', 'openai'): return 'gpt'
    if n in ('antigravity', 'agy', 'gemini', 'google'): return 'antigravity'
    return None


MOTEUR = moteur_de(a.moteur) or moteur_de(P.get('images'))
if a.moteur and not moteur_de(a.moteur): c.stop(f"moteur inconnu : {a.moteur} (gpt ou antigravity)")
todo = [j for j in lot['images'] if not a.seulement or j['id'] in a.seulement]
if not MOTEUR and any(not moteur_de(j.get('outil')) for j in todo):
    c.stop("moteur d'images pas encore choisi pour cette ad : demander à l'utilisateur s'il veut travailler avec GPT ou Antigravity, "
           "puis le noter (projet.py images gpt|antigravity), ou passer --moteur pour ce lot.")
if 'decoupage' in P['etapes'] and not c.validee(P, 'decoupage'):     # absente d'une ad créée avant cette étape : pas de contrôle
    if not a.derogation:
        c.stop("aucun visuel avant la validation du scénario enrichi (étape 3) : le faire valider (projet.py valider decoupage \"…\"), "
               "ou passer --derogation \"raison\" si l'utilisateur l'a demandé.")
    with c.ouvrir_projet(R) as p:
        p['decisions'].append({'quand': time.strftime('%Y-%m-%d %H:%M'), 'texte': f"visuels avant le scénario enrichi ({Path(a.lot).name}) : {a.derogation}"})

QUOTA = {}; VERROU = threading.Lock()   # moteur → « retour dans … » dès qu'un quota est épuisé

# La vérification que le modèle fait lui-même avant d'enregistrer, la même pour les deux moteurs.
ENTIER = ("Give the image tool the whole description above, word for word: do not shorten, summarise or rephrase it; every "
          "detail in it is there to prevent a visible error.")
VERIFIER = """Before saving, look at the result closely, as a demanding film director checking a frame, and regenerate (3 tries at most) until every point holds:
- PEOPLE: exactly the people the prompt names, each once; every face matches its reference (same face, age, hair, skin); two eyes looking the same way, natural teeth, two ears.
- BODIES: every visible hand has five fingers and sits at the end of the right arm of the right person; two arms and two legs per person at natural angles; feet on the ground, a seated body on its seat; nobody floats, nobody passes through furniture or another person.
- OBJECTS: built like the real thing, at their real size against a hand or a body, resting on what carries them, in the number and state the prompt gives; no object merged into a hand or into another object.
- THE PLACE: one coherent perspective, verticals straight, every piece of furniture complete down to the floor; doors, windows and furniture where the prompt and the place reference put them; shadows and reflections follow the light described.
- PAPERS AND SCREENS: upright for the viewer; no readable letters, numbers or logos unless the prompt writes them.
- THE SHOT: the framing, the gaze, the emotion and the instant the prompt gives; the subtitle band (51% to 66% of the height from the top) free of faces and hands."""


def format_ok(out):
    im = Image.open(out)
    if im.mode != 'RGB': im.convert('RGB').save(out)
    w, h = im.size
    return f'{w}x{h}' + ('' if abs(w / h - 9 / 16) < 0.02 else '  ATTENTION : pas en 9:16')


def empreinte(f):
    return hashlib.md5(Path(f).read_bytes()).hexdigest()


def quota(moteur, texte):
    """Un quota épuisé dans la réponse : il est noté, et le reste du lot n'est plus envoyé à ce moteur."""
    if not re.search(r'RESOURCE_EXHAUSTED|usage[ _]limit|rate[ _]?limit|\b429\b|quota', texte, re.I): return None
    m = re.search(r'(?:resets?|try again|retry)\s+(?:in|after|at)\s+([0-9][0-9hms :.,]*(?:[ap]m)?)', texte, re.I)
    with VERROU: QUOTA[moteur] = 'retour dans ' + m[1].strip(' .,') if m else 'retour dans quelques heures'
    return QUOTA[moteur]


def gpt(j, out, refs):
    msg = ("Use your image generation tool to create exactly ONE image, vertical 9:16, at the highest quality, delivered at 1088 x 1920 pixels.\n\n"
           + (lot.get('commun', '') + '\n\n') + j['prompt']
           + ('\n\nAttached reference images, in order: ' + '; '.join(f"{i + 1} = {r.name}" for i, r in enumerate(refs)) + '. Keep every identity, object and place exactly as in the references.' if refs else '')
           + f"\n\n{ENTIER}\n\n{VERIFIER}\n\nSave it as {out} (PNG, RGB) and write the exact prompt sent to the image tool to {out.with_suffix('.txt')}. Write nothing else.")
    cmd = [c.CODEX, 'exec', '-C', str(R), '-s', 'workspace-write', '--skip-git-repo-check', '-c', 'model_reasoning_effort="medium"']
    for r in refs: cmd += ['-i', str(r)]
    with open(J / f"{j['id']}.log", 'w') as log:
        subprocess.run(cmd + ['--', msg], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    if out.exists(): return ''
    q = quota('gpt', (J / f"{j['id']}.log").read_text(encoding='utf-8', errors='replace')[-4000:])
    return f"QUOTA GPT ÉPUISÉ : {q}" if q else f"PAS D'IMAGE (voir images/_journaux/{j['id']}.log ; modération ?)"


def antigravity(j, out, refs):
    """Antigravity : son outil generate_image. Il lit les références et écrit le fichier lui-même."""
    msg = ("Use your image generation tool to create exactly ONE photorealistic image, vertical 9:16, at the highest quality and resolution available.\n\n"
           + (lot.get('commun', '') + '\n\n') + j['prompt']
           + ('\n\nReference images to pass to the image tool as image inputs, in order: ' + '; '.join(f"{i + 1} = {r}" for i, r in enumerate(refs))
              + '. Keep every identity, object and place exactly as in the references.' if refs else '')
           + f"\n\n{ENTIER}\n\n{VERIFIER}\n\nSave the image as {out} (PNG). Then reply with one line: the pixel size of the saved file, and whether the "
             "reference images were really passed to the image tool (yes/no). Write nothing else and create no other file.")
    r = subprocess.run([c.AGY, '-p', msg, '--add-dir', str(R), '--print-timeout', '900s'], cwd=str(out.parent),
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    (J / f"{j['id']}.log").write_text(msg + '\n\n--- RÉPONSE ---\n' + r.stdout + '\n--- STDERR ---\n' + r.stderr, encoding='utf-8')
    if out.exists():
        out.with_suffix('.txt').write_text(msg, encoding='utf-8')
        rep = r.stdout.strip().splitlines()[-1][:90] if r.stdout.strip() else ''
        return '' if not rep else f'(Antigravity : {rep})'
    q = quota('antigravity', r.stdout + r.stderr)
    return f"QUOTA ANTIGRAVITY ÉPUISÉ : {q}" if q else f"PAS D'IMAGE (voir images/_journaux/{j['id']}.log)"


def faire(j):
    out = R / j['sortie']; refs = [R / r for r in j.get('refs', [])]
    m = moteur_de(j.get('outil')) or MOTEUR
    if out.exists(): return j['id'], 'déjà là'
    if len(refs) > 5: return j['id'], 'REFUS : plus de 5 références (les assembler en planche)'
    absents = [str(r) for r in refs if not r.exists()]
    if absents: return j['id'], 'REFUS : référence absente ' + ', '.join(absents)
    with VERROU:
        if m in QUOTA: return j['id'], f'PAS ENVOYÉ : quota {m} épuisé ({QUOTA[m]})'
    out.parent.mkdir(parents=True, exist_ok=True)
    t = time.time()
    note = (gpt if m == 'gpt' else antigravity)(j, out, refs)
    if not out.exists(): return j['id'], note
    if refs: out.with_suffix('.refs.json').write_text(json.dumps({'refs': {n: empreinte(r) for n, r in zip(j['refs'], refs)}}, indent=1), encoding='utf-8')
    return j['id'], f'OK {format_ok(out)} en {time.time() - t:.0f} s, {m}' + (f' {note}' if note else '')


print(f"{len(todo)} image(s), {min(a.par, len(todo)) or 0} à la fois, moteur {MOTEUR or 'imposé par chaque image'}", flush=True)
GENRES = (('OK', 'faite(s)'), ('déjà', 'déjà là'), ('REFUS', 'refusée(s)'), ('PAS ENVOYÉ', 'pas envoyée(s)'), ('QUOTA', 'quota épuisé'),
          ("PAS D'IMAGE", 'sans image'))
bilan = {}
with ThreadPoolExecutor(max(1, a.par)) as ex:
    futurs = [ex.submit(faire, j) for j in todo]
    for n, f in enumerate(as_completed(futurs), 1):
        i, m = f.result(); print(f'[{n}/{len(todo)}] {i} : {m}', flush=True)
        k = next((g for d, g in GENRES if m.startswith(d)), 'autre'); bilan[k] = bilan.get(k, 0) + 1
print('Bilan : ' + ', '.join(f'{v} {k}' for k, v in bilan.items()) + (' — quota : ' + ' ; '.join(f'{k} {v}' for k, v in QUOTA.items()) if QUOTA else ''))
