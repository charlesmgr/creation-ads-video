"""Relecture indépendante par Codex : il voit les images ou le texte et la consigne, pas mon avis. Deux passes séparées par défaut.
  relire.py <consigne.md> <sortie-sans-extension> [--texte textes/v1.md …] [--images a.png b.png …] [--passes 2]
Groupes d'une dizaine d'images au plus. Écrit <sortie>-1.md, <sortie>-2.md."""
import argparse, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('consigne'); ap.add_argument('sortie'); ap.add_argument('--texte', nargs='*', default=[]); ap.add_argument('--images', nargs='*', default=[]); ap.add_argument('--passes', type=int, default=2)
a = ap.parse_args()
noms = '\n'.join(f'{i + 1} = {Path(p).name}' for i, p in enumerate(a.images))
msg = Path(a.consigne).read_text(encoding='utf-8') + (f'\n\nImages jointes, dans cet ordre :\n{noms}' if noms else '') + \
      ''.join(f'\n\n--- {Path(p).name} ---\n' + Path(p).read_text(encoding='utf-8') for p in a.texte) + \
      "\n\n--- fin ---\nPour chaque défaut : " + ("l'image, la zone précise, ce qu'on voit" if a.images else 'les phrases exactes') + \
      ", pourquoi c'est un défaut, bloquant ou mineur. Réponds aux questions par oui ou non avec la preuve, jamais par une note. N'écris aucun fichier."
Path(a.sortie).resolve().parent.mkdir(parents=True, exist_ok=True)


def passe(n):
    out = Path(f'{a.sortie}-{n}.md').resolve()
    cmd = [c.CODEX, 'exec', '-s', 'read-only', '--skip-git-repo-check', '-c', 'model_reasoning_effort="high"', '-o', str(out)]
    for p in a.images: cmd += ['-i', str(Path(p).resolve())]
    r = subprocess.run(cmd + ['--', msg], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    return str(out) if out.exists() else f'passe {n} sans réponse : {(r.stderr or r.stdout)[-300:]}'


with ThreadPoolExecutor(a.passes) as ex:
    for m in ex.map(passe, range(1, a.passes + 1)): print(m)
