"""Découpe une réplique transcrite en cartouches calées sur la voix, et les ajoute à blocs.json (lu par sous_titres.py).
  blocs.py <mots.json de transcrire.py> <blocs.json> --style marie --debut 4.36 [--entree 0] [--fin 6.1] [--max 34]
- debut : instant du film où commence la piste de voix ; entree : secondes coupées au début de cette piste ; fin : instant du film où la personne suivante prend l'image.
- max : caractères par cartouche (2 lignes). Coupe à la ponctuation, sinon au sens, jamais après un petit mot, jamais un mot seul.
Rejouer la commande remplace les cartouches de cette réplique. Le style doit exister dans blocs.json ("styles"), sinon il est créé en blanc : choisir ensuite ses couleurs.
Le texte suit la transcription : relire les noms propres et les nombres contre le script.
Pas de tiret dans les sous-titres : un tiret de la transcription devient une virgule sur le mot d'avant, ou disparaît en début de réplique."""
import argparse, json, re
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('mots'); ap.add_argument('blocs'); ap.add_argument('--style', required=True); ap.add_argument('--debut', type=float, required=True)
ap.add_argument('--entree', type=float, default=0); ap.add_argument('--fin', type=float); ap.add_argument('--max', type=int, default=34); a = ap.parse_args()
PETITS = set('avec sans chez comme mais donc si quand with without but if from le la les l de des du d un une et ou à a au aux en dans sur par pour que qui ne je tu il elle on nous vous ils elles mon ma mes ton ta tes son sa ses ce cette ces se me te y the of to and in on at my your his her a an i is el los las y un una der die das und ein eine il lo gli e di che o os as e um uma'.split())
mots = [m for m in json.loads(Path(a.mots).read_text(encoding='utf-8'))['mots'] if m['d'] >= a.entree - 0.05]
propres = []
for m in mots:      # pas de tiret : « Marc — mon mari — a signé » devient « Marc, mon mari, a signé »
    w = re.sub(r'(\d)\s*[-—–]\s*(\d)', r'\1 à \2', m['m'])      # 20-30 ans : 20 à 30 ans
    w = re.sub(r'([.,!?;:…])\s*,', r'\1', c.TIRET.sub(', ', w).replace(' ,', ','))
    avant = w.startswith(',')
    w = re.sub(r'\s+', ' ', w.lstrip(', ')).strip()
    if avant and propres and not re.search(r'[.,!?;:…»"]$', propres[-1]['m']): propres[-1]['m'] += ','
    if w: propres.append({**m, 'm': w})
mots = propres
t = lambda s: round(s - a.entree + a.debut, 3)
L = lambda g: len(' '.join(m['m'] for m in g))
petit = lambda m: re.sub(r'\W', '', m['m'].lower()) in PETITS and not re.search(r'[.,!?;:…]$', m['m'])

phrases, g = [], []
for i, m in enumerate(mots):
    g.append(m); blanc = i + 1 < len(mots) and mots[i + 1]['d'] - m['f'] > 0.45
    if re.search(r'[.!?…]["»]?$', m['m']) or blanc: phrases.append(g); g = []
if g: phrases.append(g)

groupes = []
for p in phrases:
    while p:
        if L(p) <= a.max: groupes.append(p); break
        k = max([n for n in range(1, len(p)) if L(p[:n]) <= a.max] or [1])
        def prix(n):      # plus petit = meilleure coupe
            return (0 if re.search(r'[,;:]$', p[n - 1]['m']) else 6) + (20 if petit(p[n - 1]) else 0) + (15 if len(p) - n == 1 else 0) + (15 if n == 1 else 0) + (k - n) * 2.5
        n = min(range(1, k + 1), key=prix); groupes.append(p[:n]); p = p[n:]
i = 1
while i < len(groupes):      # un mot seul rejoint son voisin quand la place le permet
    if len(groupes[i]) == 1 and L(groupes[i - 1] + groupes[i]) <= a.max + 6 and groupes[i][0]['d'] - groupes[i - 1][-1]['f'] < 0.45: groupes[i - 1] += groupes.pop(i)
    else: i += 1

f = Path(a.blocs); d = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {'styles': {}, 'blocs': []}
if a.style not in d['styles']: d['styles'][a.style] = {'fond': '#FFFFFF', 'texte': '#111111'}; print(f'style « {a.style} » créé en blanc : choisir ses couleurs')
cle = f'{Path(a.mots).stem}@{a.debut}'
nouveaux = []
for i, g in enumerate(groupes):
    suite = t(groupes[i + 1][0]['d']) if i + 1 < len(groupes) else a.fin
    fin = t(g[-1]['f']) + 0.12
    if suite is not None: fin = suite if suite - fin < 0.35 else fin      # pas de clignotement entre deux cartouches
    if a.fin: fin = min(fin, a.fin)
    nouveaux.append({'source': cle, 'style': a.style, 'debut': t(g[0]['d']), 'fin': round(fin, 3), 'texte': ' '.join(m['m'] for m in g), 'mots': [{'m': m['m'], 'd': t(m['d']), 'f': t(m['f'])} for m in g]})
d['blocs'] = sorted([b for b in d['blocs'] if b.get('source', '').split('@')[0] != cle.split('@')[0]] + nouveaux, key=lambda b: b['debut'])
f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
for b in nouveaux: print(f"{b['debut']:7.2f} → {b['fin']:6.2f}  {b['texte']}")
