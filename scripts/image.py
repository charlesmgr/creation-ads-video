"""Images par Codex CLI (GPT, Sunburst) ou par Antigravity CLI (Gemini), 0 $ d'API. Un lot = un JSON ; plusieurs images en parallèle.
  image.py <lot.json> [--par 4] [--seulement id1 id2]
lot.json : {"commun": "consignes valables pour toutes (style, appareil, grain ; la phrase de lumière seulement si toutes sont dans le même lieu : un lot par lieu)",
            "images": [{"id": "marie-A", "sortie": "references/marie-A.png", "prompt": "…", "refs": ["references/x.png"]},
                       {"id": "marie-agy1", "sortie": "references/visages/marie-agy1.png", "prompt": "…", "outil": "antigravity"}]}
"outil" : "gpt" (défaut, 1088 x 1920) ou "antigravity" (768 x 1376 ; quota d'images court, qui revient après quelques heures :
le script le détecte et n'envoie plus rien à Antigravity pour ce lot).
Chemins relatifs au dossier de l'ad. 5 références au plus par image. Une image déjà présente est sautée : pour la refaire, changer l'id ou le nom (v2)."""
import argparse, json, re, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('lot'); ap.add_argument('--par', type=int, default=4); ap.add_argument('--seulement', nargs='*')
a = ap.parse_args()
R = c.racine(); lot = json.loads(Path(a.lot).read_text(encoding='utf-8')); J = R / 'images' / '_journaux'; J.mkdir(parents=True, exist_ok=True)
QUOTA = {'agy': None}; VERROU = threading.Lock()


def format_ok(out):
    im = Image.open(out)
    if im.mode != 'RGB': im.convert('RGB').save(out)
    w, h = im.size
    return f'{w}x{h}' + ('' if abs(w / h - 9 / 16) < 0.02 else '  ATTENTION : pas en 9:16')


def faire_agy(j, out, refs):
    """Antigravity : son outil generate_image. Il écrit le fichier lui-même, depuis le dossier de sortie."""
    with VERROU:
        if QUOTA['agy']: return j['id'], 'PAS ENVOYÉ : quota d\'images Antigravity épuisé (' + QUOTA['agy'] + ')'
    msg = ("Use your image generation tool to create exactly ONE photorealistic image, vertical 9:16, at the highest quality and resolution available.\n\n"
           + (lot.get('commun', '') + '\n\n') + j['prompt']
           + ('\n\nReference images to pass to the image tool as image inputs, in order: ' + '; '.join(f"{i + 1} = {r}" for i, r in enumerate(refs))
              + '. Keep every identity, object and place exactly as in the references.' if refs else '')
           + f"\n\nSave the image as {out} (PNG). Then reply with one line: the pixel size of the saved file, and whether the reference images were really passed to the tool (yes/no). Write nothing else and create no other file.")
    t = time.time()
    r = subprocess.run([c.AGY, '-p', msg, '--print-timeout', '900s'], cwd=str(out.parent), stdin=subprocess.DEVNULL, capture_output=True, text=True)
    (J / f"{j['id']}.log").write_text(msg + '\n\n--- RÉPONSE ---\n' + r.stdout + '\n--- STDERR ---\n' + r.stderr, encoding='utf-8')
    if out.exists():
        out.with_suffix('.txt').write_text(msg, encoding='utf-8')
        return j['id'], f'OK {format_ok(out)} en {time.time() - t:.0f} s (Antigravity : {r.stdout.strip()[-90:]})'
    rep = r.stdout + r.stderr
    if re.search(r'RESOURCE_EXHAUSTED|429|quota', rep, re.I):
        m = re.search(r'resets? in ([0-9hms ]+)', rep)
        with VERROU: QUOTA['agy'] = 'retour dans ' + m[1].strip() if m else 'retour dans quelques heures'
        return j['id'], 'QUOTA ANTIGRAVITY ÉPUISÉ : ' + QUOTA['agy'] + '. Relancer le même lot à son retour : le reste est sauté.'
    return j['id'], f"PAS D'IMAGE (voir images/_journaux/{j['id']}.log)"


def faire(j):
    out = R / j['sortie']; refs = [R / r for r in j.get('refs', [])]
    if out.exists(): return j['id'], 'déjà là'
    if len(refs) > 5: return j['id'], 'REFUS : plus de 5 références (les assembler en planche)'
    absents = [str(r) for r in refs if not r.exists()]
    if absents: return j['id'], 'REFUS : référence absente ' + ', '.join(absents)
    out.parent.mkdir(parents=True, exist_ok=True)
    if j.get('outil', 'gpt').lower() in ('antigravity', 'agy', 'gemini'): return faire_agy(j, out, refs)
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
    return j['id'], f'OK {format_ok(out)} en {time.time() - t:.0f} s'



todo = [j for j in lot['images'] if not a.seulement or j['id'] in a.seulement]
with ThreadPoolExecutor(a.par) as ex:
    for i, m in ex.map(faire, todo): print(f'{i} : {m}', flush=True)
