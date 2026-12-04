"""L'écrivain : Antigravity, Gemini Neon, effort high. Il reçoit un brief complet et rend le texte.
  ecrire.py <brief.md> <sortie.md>          (un tour = un brief complet : il ne se souvient pas du tour précédent)
Si la réponse contient une ligne « --- CHANGEMENTS --- » (brief de correction), ce qui la suit va dans <sortie>.changements.md
et <sortie.md> ne garde que le texte."""
import argparse, subprocess, tempfile
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('brief'); ap.add_argument('sortie'); ap.add_argument('--modele', default='gemini-4-neon-high'); ap.add_argument('--effort', default='high')
a = ap.parse_args()
with tempfile.TemporaryDirectory() as vide:      # dossier vide : il écrit, il ne fouille pas le projet
    r = subprocess.run([c.AGY, '-p', Path(a.brief).read_text(encoding='utf-8'), '--model', a.modele, '--effort', a.effort, '--print-timeout', '900s'],
                       cwd=vide, stdin=subprocess.DEVNULL, capture_output=True, text=True)
if r.returncode or not r.stdout.strip():
    c.stop('Antigravity : ' + (r.stderr or 'réponse vide')[-800:])
texte, sep, changements = r.stdout.partition('--- CHANGEMENTS ---')
sortie = Path(a.sortie); sortie.parent.mkdir(parents=True, exist_ok=True)
sortie.write_text(texte.strip() + '\n', encoding='utf-8')
print(f'{sortie} : {len(texte.split())} mots')
if sep:
    ch = sortie.with_name(sortie.stem + '.changements.md')
    ch.write_text(changements.strip() + '\n', encoding='utf-8')
    print(f'{ch} : ce qu\'il a changé, point par point')
