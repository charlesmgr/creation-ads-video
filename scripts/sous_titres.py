"""Cartouches (sous-titres et hook) en calque vidéo transparent, à la même cadence que le montage : calage à l'image près.
  sous_titres.py <blocs.json> <sortie.mov> --format 9x16|4x5 --duree <s> [--apercu dossier]
blocs.json : {"styles": {"marie": {"fond": "#FFFFFF", "texte": "#111111", "mot": "#C8102E"}, "hook": {"fond": "#FFE500", "texte": "#111111", "taille": 100, "bas": 0.40, "separees": true, "fonds": ["#FFE500", "#FFFFFF"]}},
              "blocs": [{"style": "hook", "debut": 0, "fin": 4.2, "lignes": ["IL A VENDU", "MA MAISON"]},
                        {"style": "marie", "debut": 4.3, "fin": 6.0, "texte": "Je n'ai rien signé, moi.", "mots": [{"m": "Je", "d": 4.36, "f": 4.5}, …]}]}
- bas : hauteur du CENTRE du cartouche depuis le bas de l'image (0.40 par défaut, dans les deux formats). - separees : un cartouche par ligne.
- fond absent : texte nu, réservé à la mention « histoire vraie » ({"texte": "#FFFFFF", "taille": 40, "bas": 0.24}).
- mot : couleur du mot dit (facultatif, demande « mots »). - police : chemin .ttf/.ttc, index : graisse dans le .ttc. Une ligne trop longue est coupée en 2 lignes équilibrées ; 3 lignes ou plus = refus.
Chaque cartouche et chaque ligne se lisent d'un bloc : le retour à la ligne tombe là où la lecture respire (commun.cout_coupe), et une
coupe qui casse la lecture (après « le », « de », « il », « a été », avant « pas », entre « 20 » et « ans ») est signalée, entre deux lignes
comme entre deux cartouches qui se suivent. La mention « histoire vraie » reste 3 s au moins à l'écran : sinon, refus.
Pas de tiret dans un cartouche (—, –, ou - hors d'un mot composé) : refus, avec la liste des cartouches à corriger."""
import argparse, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('blocs'); ap.add_argument('sortie'); ap.add_argument('--format', choices=['9x16', '4x5'], required=True); ap.add_argument('--duree', type=float, required=True); ap.add_argument('--apercu')
a = ap.parse_args(); W, H = 1080, {'9x16': 1920, '4x5': 1350}[a.format]; FPS = 25; N = round(a.duree * FPS); d = json.loads(Path(a.blocs).read_text(encoding='utf-8')); alertes = []
LG = c.langue_de([b.get('texte') or ' '.join(b.get('lignes') or []) for b in d.get('blocs', [])])   # la langue des coupes de lecture
tirets = [f"{b.get('debut', 0):.2f} s : « {' / '.join(b.get('lignes') or [b.get('texte', '')])} »" for b in d.get('blocs', [])
          if c.TIRET.search(' '.join((b.get('lignes') or [b.get('texte', '')]) + [m['m'] for m in b.get('mots', [])]))]
if tirets: c.stop('pas de tiret dans les sous-titres : une virgule, un point ou rien à la place (le trait d\'union de « peut-être » reste).\n  ' + '\n  '.join(tirets))


def police(s, taille):
    for p, i in ([(s['police'], s.get('index', 0))] if s.get('police') else [('/System/Library/Fonts/Avenir Next.ttc', 8), ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0)]):
        try: return ImageFont.truetype(p, taille, index=i)
        except OSError: continue
    c.stop('aucune police trouvée : donner « police »')


def couper(t, f, lmax):
    mots = t.split(' ')
    if f.getlength(t) <= lmax or len(mots) < 2: return [t]
    cas = [(abs(f.getlength(' '.join(mots[:i])) - f.getlength(' '.join(mots[i:]))) + c.cout_coupe(mots[i - 1], mots[i], LG) * 8 + (400 if i in (1, len(mots) - 1) else 0), i) for i in range(1, len(mots))]
    i = min(cas)[1]; return [' '.join(mots[:i]), ' '.join(mots[i:])]


def preparer(b):
    s = d['styles'][b['style']]; taille = b.get('taille', s.get('taille', 84)); f = police(s, taille); lmax = W * s.get('largeur', 0.86)
    L = b.get('lignes') or couper(b['texte'], f, lmax)
    if len(L) > 2: alertes.append(f"{L[0]}… : {len(L)} lignes (2 recommandées)")
    if len(L) > 3: c.stop(f'{L} : trop de lignes, couper en plusieurs blocs')
    for l in L:
        if f.getlength(l) > W * 0.92: c.stop(f'« {l} » déborde à {taille} px : couper la phrase, ne pas réduire la police')
    n = len(' '.join(L)); lu = b['fin'] - b['debut']
    if lu < 0.5 + n / 24 * 0.6: alertes.append(f"« {' '.join(L)} » : {lu:.2f} s pour {n} caractères, trop bref à lire")
    if len(' '.join(L).split(' ')) == 1 and not b.get('seul'): alertes.append(f'« {L[0]} » : un mot seul')
    for x, y in zip(L, L[1:]):
        if c.cout_coupe(x.split(' ')[-1], y.split(' ')[0], LG) >= 80: alertes.append(f"« {x} / {y} » : ce retour à la ligne casse la lecture")
    if c.HISTOIRE_VRAIE.search(' '.join(L)) and lu < c.DUREE_HISTOIRE_VRAIE - 0.02:
        c.stop(f"« {' '.join(L)} » : {lu:.2f} s à l'écran. La mention « histoire vraie » reste {c.DUREE_HISTOIRE_VRAIE:.0f} s au moins : allonger « fin ».")
    b.update(_L=L, _f=f, _s=s, _t=taille); return b


def dessiner(actifs, t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for b in actifs:
        s, f, L = b['_s'], b['_f'], b['_L']; asc, desc = f.getmetrics(); px, py = round(b['_t'] * .42), round(b['_t'] * .27)
        lh = round(b['_t'] * 1.14); hc = round(b['_t'] * .72); sep = s.get('separees'); pas = hc + 2 * py + round(b['_t'] * .14) + (round(b['_t'] * .12) if sep else 0) if sep else lh
        yc = H * (1 - b.get('bas', s.get('bas', .40))); y0 = yc - pas * (len(L) - 1) / 2; r = round(b['_t'] * .26)
        if not sep and s.get('fond'):
            lw = max(f.getlength(l) for l in L); dr.rounded_rectangle([W / 2 - lw / 2 - px, y0 - hc / 2 - py, W / 2 + lw / 2 + px, y0 + pas * (len(L) - 1) + hc / 2 + py], r, fill=s['fond'])
        k = 0; mots = b.get('mots') or []
        for i, l in enumerate(L):
            y = y0 + i * pas; lw = f.getlength(l); x = W / 2 - lw / 2
            if sep and (s.get('fonds') or s.get('fond')): dr.rounded_rectangle([x - px, y - hc / 2 - py, x + lw + px, y + hc / 2 + py], r, fill=(s.get('fonds') or [s.get('fond')])[i % len(s.get('fonds') or [1])])
            base = y + hc / 2       # la hauteur des capitales est centrée dans le cartouche
            for m in l.split(' '):
                vif = s.get('mot') and k < len(mots) and mots[k]['d'] <= t + 1e-6 and (k + 1 == len(mots) or t < mots[k + 1]['d'])
                dr.text((x, base), m, font=f, fill=s['mot'] if vif else s['texte'], anchor='ls'); x += f.getlength(m + ' '); k += 1
    return im


B = sorted((preparer(b) for b in d['blocs']), key=lambda b: b['debut'])
haut = lambda b: b.get('bas', b['_s'].get('bas', .40))
for i, x in enumerate(B):
  for y in B[i + 1:]:
    if y['debut'] < x['fin'] - 0.02 and abs(haut(x) - haut(y)) < .13: alertes.append(f"« {' '.join(x['_L'])} » et « {' '.join(y['_L'])} » se chevauchent")
for x, y in zip(B, B[1:]):      # deux cartouches qui se suivent dans la même phrase : la coupe entre elles doit se lire
    if x['_s'] is y['_s'] and 0 <= y['debut'] - x['fin'] < 0.6 and c.cout_coupe(x['_L'][-1].split(' ')[-1], y['_L'][0].split(' ')[0], LG) >= 80:
        alertes.append(f"« {' '.join(x['_L'])} » | « {' '.join(y['_L'])} » : cette coupe entre deux cartouches casse la lecture")
for b in B:
    if b.get('mots') and len(b['mots']) != sum(len(l.split(' ')) for l in b['_L']): alertes.append(f"« {' '.join(b['_L'])} » : {len(b['mots'])} temps pour {sum(len(l.split(' ')) for l in b['_L'])} mots, le mot coloré sera décalé")
    if b['fin'] > a.duree + .04: alertes.append(f"« {' '.join(b['_L'])} » finit après la vidéo")
Path(a.sortie).parent.mkdir(parents=True, exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', '-pix_fmt', 'argb', a.sortie], stdin=subprocess.PIPE)
cle = brut = None; vide = bytes(W * H * 4)
for n in range(N):
    t = n / FPS; act = [b for b in B if round(b['debut'] * FPS) <= n < round(b['fin'] * FPS)]
    k = tuple((id(b), sum(m['d'] <= t + 1e-6 for m in b.get('mots') or []) if b['_s'].get('mot') else 0) for b in act)
    if k != cle:
        im = dessiner(act, t) if act else None; brut = im.tobytes() if im else vide
        if a.apercu and im and (cle is None or [x[0] for x in k] != [x[0] for x in cle]):
            Path(a.apercu).mkdir(parents=True, exist_ok=True); fond = Image.new('RGBA', im.size, (96, 110, 120, 255)); fond.alpha_composite(im); fond.convert('RGB').save(f'{a.apercu}/{n:05d}.jpg', quality=88)
        cle = k
    p.stdin.write(brut)
p.stdin.close()
if p.wait(): c.stop('ffmpeg a échoué')
print(f'{a.sortie} : {N} images, {len(B)} blocs'); [print('À REVOIR', x) for x in alertes]
