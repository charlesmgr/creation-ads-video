"""Carton plein écran (« CECI EST UNE HISTOIRE VRAIE. », « TROIS ANS PLUS TÔT », une date de dossier) : une image 1080×1920 à monter comme un plan.
  carton.py "CECI EST UNE HISTOIRE VRAIE." images/carton-vrai.png [--fond "#000000"] [--texte "#FFFFFF"] [--taille 76] [--machine]
Un « | » dans le texte force un retour à la ligne. --machine : police machine à écrire (docu). Le texte tient dans la zone du 4:5. Le carton se lit sans presse : 0,7 s par ligne et 24 caractères par seconde au moins, et 3 s au moins
pour « histoire vraie » (3,5 à 4 s, c'est mieux). Sa durée minimale est notée à côté de l'image (<sortie>.carton.json) : monter.py refuse
un plan plus court."""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('phrase'); ap.add_argument('sortie'); ap.add_argument('--fond', default='#000000'); ap.add_argument('--texte', default='#FFFFFF'); ap.add_argument('--taille', type=int, default=76); ap.add_argument('--machine', action='store_true')
a = ap.parse_args(); W, H = 1080, 1920
for p, i in ([('/System/Library/Fonts/Supplemental/AmericanTypewriter.ttc', 0), ('/System/Library/Fonts/Courier.ttc', 1)] if a.machine else [('/System/Library/Fonts/Avenir Next.ttc', 2), ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 0)]):
    try: f = ImageFont.truetype(p, a.taille, index=i); break
    except OSError: f = None
if f is None: c.stop('aucune police trouvée')
lignes = []
for bloc in a.phrase.split('|'):
    l = ''
    for m in bloc.split():
        if l and f.getlength(l + ' ' + m) > W * 0.8: lignes.append(l); l = m
        else: l = (l + ' ' + m).strip()
    lignes.append(l)
if max(map(f.getlength, lignes)) > W * 0.9: c.stop('un mot déborde : baisser --taille')
lh = round(a.taille * 1.35)
if lh * len(lignes) > 1200: c.stop('trop de texte pour un carton')
im = Image.new('RGB', (W, H), a.fond); d = ImageDraw.Draw(im)
for k, l in enumerate(lignes): d.text((W / 2, H / 2 + (k - (len(lignes) - 1) / 2) * lh), l, font=f, fill=a.texte, anchor='mm')
Path(a.sortie).parent.mkdir(parents=True, exist_ok=True); im.save(a.sortie)
texte = ' '.join(lignes); mini = max(0.7 * len(lignes), len(texte) / 24 + 0.5, c.DUREE_HISTOIRE_VRAIE if c.HISTOIRE_VRAIE.search(texte) else 0)
Path(a.sortie).with_suffix('.carton.json').write_text(json.dumps({'texte': texte, 'duree_min': round(mini, 2)}, ensure_ascii=False), encoding='utf-8')
print(a.sortie, f'{len(lignes)} ligne(s), {mini:.1f} s au moins à l\'écran')
