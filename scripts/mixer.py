"""Mixage rejouable : voix au même niveau, musique et ambiance qui s'effacent dessous, bruitages. Sort un WAV 48 kHz stéréo pour monter.py.
  mixer.py <mix.json> <sortie.wav>
mix.json : {"duree": 62.4, "pistes": [
  {"type": "voix", "fichier": "audio/P01.mp3", "debut": 0.12, "id": "P01", "filtre": "highpass=f=85"},
  {"type": "musique", "fichier": "audio/musique.mp3", "debut": 0, "niveau": -33, "fondu_sortie": 1.5},
  {"type": "ambiance", "fichier": "audio/cuisine.mp3", "debut": 0, "duree": 20, "boucle": true, "fondu_entree": 0.2, "fondu_sortie": 0.3},
  {"type": "bruitage", "fichier": "audio/porte.mp3", "debut": 14.36, "niveau": -20}]}
- niveau : LUFS visés, piste par piste. Par défaut : voix -18, musique -34, ambiance -44, bruitage -24. C'est un point de départ : l'écart juste se règle à l'écoute.
- entree : secondes sautées au début du fichier ; duree : longueur gardée ; filtre : filtres ffmpeg libres (pièce, téléphone, porte fermée…), appliqués avant la mise au niveau.
- efface (musique et ambiance) : false pour que la piste ne baisse pas sous la voix (intro sans parole).
Affiche le niveau d'origine de chaque voix : un écart de plus de 6 LU avec les autres signale une prise à réécouter."""
import argparse, json, re, subprocess, tempfile
from pathlib import Path
import commun as c

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('mix'); ap.add_argument('sortie')
a = ap.parse_args()
R = c.racine(Path(a.mix).resolve().parent)
m = json.loads(Path(a.mix).read_text(encoding='utf-8'))
NIV = {'voix': -18, 'musique': -34, 'ambiance': -44, 'bruitage': -24}
D = float(m['duree']); origine = []


def sonie(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    v = re.search(r'"input_i"\s*:\s*"(-?[\d.]+|-inf)"', r)
    if v and v.group(1) != '-inf' and float(v.group(1)) > -69:
        return float(v.group(1))
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr   # trop court pour une mesure en LUFS
    v = re.search(r'max_volume: (-?[\d.]+)', r)
    return float(v.group(1)) - 12 if v else None


with tempfile.TemporaryDirectory() as t:
    bus = {'voix': [], 'fond': [], 'libre': []}
    for i, p in enumerate(m['pistes']):
        src = R / p['fichier']
        if p.get('type') not in NIV: c.stop(f"piste {i} : type inconnu {p.get('type')}")
        if not src.is_file(): c.stop(f'fichier absent : {src}')
        if p['debut'] >= D: c.stop(f"piste {i} ({p['fichier']}) commence après la fin du mixage")
        net = f'{t}/{i}.wav'; reste = D - p['debut']
        filtres = [p['filtre']] if p.get('filtre') else []
        longueur = min(float(p.get('duree', 1e9)), reste)
        if not p.get('boucle'): longueur = min(longueur, c.duree(src) - float(p.get('entree', 0)))
        if longueur <= 0: c.stop(f"piste {i} ({p['fichier']}) : rien à garder après l'entrée à {p.get('entree')} s")
        if p['type'] == 'voix' and c.duree(src) - float(p.get('entree', 0)) > longueur + 0.02 and 'duree' not in p:
            c.stop(f"voix {p.get('id', i)} coupée par la fin du mixage : allonger « duree » (la voix finit à {p['debut'] + c.duree(src) - float(p.get('entree', 0)):.2f} s)")
        c.ff(*(['-stream_loop', '-1'] if p.get('boucle') else []), '-ss', p.get('entree', 0), '-i', src, '-t', f'{longueur:.4f}', '-vn',
             *(['-af', ','.join(filtres)] if filtres else []), '-ar', 48000, '-ac', 2, '-c:a', 'pcm_f32le', net)
        s = sonie(net)
        if s is None: c.stop(f"piste {i} ({p['fichier']}) est muette")
        g = float(p.get('niveau', NIV[p['type']])) - s
        if p['type'] == 'voix': origine.append((p.get('id', p['fichier']), s))
        fe, fs = float(p.get('fondu_entree', 0.01)), float(p.get('fondu_sortie', 0.01))
        ch = f"volume={g:.2f}dB,afade=t=in:d={fe},afade=t=out:st={max(0, longueur - fs):.4f}:d={fs},adelay={round(p['debut'] * 1000)}:all=1"
        bus['voix' if p['type'] == 'voix' else 'fond' if p['type'] in ('musique', 'ambiance') and p.get('efface', True) else 'libre'].append((net, ch))
    entrees, g, noms = [], [], {}
    for b, l in bus.items():
        for k, (f, ch) in enumerate(l):
            g.append(f"[{len(entrees) // 2}:a]{ch}[{b}{k}]"); entrees += ['-i', f]
        if l:
            g.append(''.join(f'[{b}{k}]' for k in range(len(l))) + f"amix=inputs={len(l)}:normalize=0:duration=longest,apad=whole_dur={D:.4f},atrim=0:{D:.4f}[{b}]"); noms[b] = f'[{b}]'
    if 'voix' in noms and 'fond' in noms:
        g.append('[voix]asplit[v1][cle]'); g.append('[fond][cle]sidechaincompress=threshold=0.02:ratio=4:attack=60:release=450[f2]'); noms['voix'], noms['fond'] = '[v1]', '[f2]'
    g.append(''.join(noms.values()) + f'amix=inputs={len(noms)}:normalize=0:duration=longest,alimiter=limit=0.89:level=0,atrim=0:{D:.4f}[s]')
    c.ff(*entrees, '-filter_complex', ';'.join(g), '-map', '[s]', '-ar', 48000, '-ac', 2, '-c:a', 'pcm_s24le', a.sortie)
if origine:
    med = sorted(x[1] for x in origine)[len(origine) // 2]
    for n, s in origine:
        print(f"voix {n} : {s:.1f} LUFS à l'origine" + ('   ← à réécouter' if abs(s - med) > 6 else ''))
print(f'{a.sortie} : {c.duree(a.sortie):.2f} s, {len(m["pistes"])} pistes')
