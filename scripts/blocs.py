"""Découpe une réplique transcrite en cartouches calées sur la voix, et les ajoute à blocs.json (lu par sous_titres.py).
  blocs.py <mots.json de transcrire.py> <blocs.json> --style marie --debut 4.36 [--entree 0] [--fin 6.1] [--max 34]
- debut : instant du film où commence la piste de voix ; entree : secondes coupées au début de cette piste ; fin : instant du film où la personne suivante prend l'image.
- max : caractères par cartouche (2 lignes). Chaque cartouche se lit d'un bloc : une phrase entière quand elle tient, sinon des morceaux
  de longueur voisine, coupés à la ponctuation, sinon avant « et, mais, qui, parce que… », jamais après un article, une préposition, un
  pronom sujet ou un auxiliaire, ni avant « pas », ni entre un nombre et son unité (commun.cout_coupe). Jamais un mot seul.
- ligne : caractères par ligne (20 à 84 px) : une cartouche de deux lignes doit aussi pouvoir revenir à la ligne là où la lecture respire.
Rejouer la commande remplace les cartouches de cette réplique. Le style doit exister dans blocs.json ("styles"), sinon il est créé en blanc : choisir ensuite ses couleurs.
Le texte suit la transcription : relire les noms propres et les nombres contre le script.
Pas de tiret dans les sous-titres : un tiret de la transcription devient une virgule sur le mot d'avant, ou disparaît en début de réplique."""
import argparse, json, re
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('mots'); ap.add_argument('blocs'); ap.add_argument('--style', required=True); ap.add_argument('--debut', type=float, required=True)
ap.add_argument('--entree', type=float, default=0); ap.add_argument('--fin', type=float); ap.add_argument('--max', type=int, default=34)
ap.add_argument('--ligne', type=int, default=20, help='caractères par ligne (20 à 84 px)'); a = ap.parse_args()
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
_sortie = Path(a.blocs)   # la langue des coupes de lecture : ces mots et les cartouches déjà écrites
LG = c.langue_de([m['m'] for m in mots] + ([b.get('texte', '') for b in json.loads(_sortie.read_text(encoding='utf-8')).get('blocs', [])] if _sortie.exists() else []))
t = lambda s: round(s - a.entree + a.debut, 3)
L = lambda g: len(' '.join(m['m'] for m in g))

phrases, g = [], []
for i, m in enumerate(mots):
    g.append(m); blanc = i + 1 < len(mots) and mots[i + 1]['d'] - m['f'] > 0.45
    if c.FIN_PHRASE.search(m['m']) or blanc: phrases.append(g); g = []
if g: phrases.append(g)


def ligne(g):
    """Prix du retour à la ligne d'une cartouche : 0 si elle tient sur une ligne, sinon la meilleure coupe en deux lignes."""
    if L(g) <= a.ligne or len(g) < 2: return 0
    cas = [c.cout_coupe(g[k - 1]['m'], g[k]['m'], LG) + abs(L(g[:k]) - L(g[k:])) / 2 for k in range(1, len(g)) if max(L(g[:k]), L(g[k:])) <= a.ligne + 4]
    return 0.4 * (min(cas) if cas else 200)      # les deux lignes se lisent ensemble : moins grave qu'une coupe entre deux cartouches


def decouper(p):
    """Une phrase en cartouches qui se lisent d'un bloc : le moins de cartouches possible, de longueur voisine, coupées là où la
    lecture respire (programmation dynamique sur les coupes possibles)."""
    n = len(p); cible = L(p) / max(1, -(-L(p) // a.max)); prix = [0.0] + [float('inf')] * n; dep = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            lg = L(p[i:j])
            if lg > a.max and j - i > 1: break
            v = (prix[i] + 6 + ((lg - cible) / 4) ** 2 + (30 if j - i == 1 and n > 1 else 0) + ligne(p[i:j])
                 + (c.cout_coupe(p[j - 1]['m'], p[j]['m'], LG) if j < n else 0))
            if v < prix[j]: prix[j], dep[j] = v, i
    morceaux, j = [], n
    while j > 0: morceaux.append(p[dep[j]:j]); j = dep[j]
    return morceaux[::-1]


groupes = [g for p in phrases for g in decouper(p)]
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
