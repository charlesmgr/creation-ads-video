"""Assemblage ffmpeg, en nombre entier d'images à 25 i/s. Sert à l'animatique (images fixes) comme au film (clips).
  monter.py <plan.json> <sortie.mp4> --format 9x16|4x5 [--brouillon]
plan.json : {"plans": [{"id": "P01", "source": "images/P01.png" ou "video/P01.mp4", "images": 75, "entree": 0.2, "parle": false, "zoom": [1.0, 1.05], "x": 0.5, "y": 0.5, "haut_4x5": 285}],
             "audio": "audio/mix.wav", "sous_titres": {"9x16": "video/st-9x16.mov", "4x5": "video/st-4x5.mov"}}
- images : durée du plan en images (25 = 1 s). - entree : secondes coupées au début du clip. - parle : true = clip synchronisé (cadence gardée) ; sinon lu image pour image à 25 i/s.
- zoom : du début à la fin du plan. - haut_4x5 : pixels rognés en haut pour le 4:5 (285 = centré, de 0 à 570). Chemins relatifs au dossier de l'ad."""
import argparse, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('plan'); ap.add_argument('sortie'); ap.add_argument('--format', choices=['9x16', '4x5'], required=True); ap.add_argument('--brouillon', action='store_true'); a = ap.parse_args()
R = c.racine(); P = json.loads(Path(a.plan).read_text(encoding='utf-8')); H = {'9x16': 1920, '4x5': 1350}[a.format]
TAGS = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']


def faire(x):
    i, p, d = x; src = R / p['source']; n = int(p['images']); out = f'{d}/{i:04d}.mp4'
    if n != p['images'] or n < 1: c.stop(f"{p.get('id')} : « images » doit être un entier")
    if not src.exists(): c.stop(f"{p.get('id')} : absent {p['source']}")
    carton = src.with_suffix('.carton.json')      # un carton de carton.py : sa durée de lecture, et 3 s au moins pour « histoire vraie »
    if carton.is_file() and n / 25 < json.loads(carton.read_text(encoding='utf-8'))['duree_min'] - 0.02:
        k = json.loads(carton.read_text(encoding='utf-8'))
        c.stop(f"{p.get('id')} : le carton « {k['texte']} » reste {n / 25:.2f} s, {k['duree_min']:.2f} s au moins pour le lire sans presse. Allonger « images ».")
    z0, z1 = p.get('zoom', [1, 1]); fixe = src.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'); cad = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,crop=1080:1920'
    if fixe:
        f = (f"scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,crop=2160:3840,"
             f"zoompan=z='{z0}+({z1}-({z0}))*on/{max(n - 1, 1)}':x='(iw-iw/zoom)*{p.get('x', .5)}':y='(ih-ih/zoom)*{p.get('y', .5)}':d={n}:s=1080x1920:fps=25"); ent = ['-i', str(src)]
    else:
        f = ('fps=25,' if p.get('parle') else 'setpts=N/25/TB,') + cad; ent = [*(['-ss', str(p['entree'])] if p.get('entree') else []), '-i', str(src)]
        if (z0, z1) != (1, 1): f += f",scale=2160:-2:flags=lanczos,zoompan=z='{z0}+({z1}-({z0}))*on/{max(n - 1, 1)}':x='(iw-iw/zoom)*{p.get('x', .5)}':y='(ih-ih/zoom)*{p.get('y', .5)}':d=1:s=1080x1920:fps=25"
    if a.format == '4x5': f += f",crop=1080:1350:0:{p.get('haut_4x5', 285)}"
    c.ff(*ent, '-map', '0:v:0', '-an', '-vf', f + ',format=yuv420p,setsar=1', '-r', 25, '-frames:v', n, '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', 0, *TAGS, out)
    k = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip().strip(',') or 0)
    if k != n: c.stop(f"{p.get('id')} : le clip donne {k} images pour {n} demandées. Raccourcir le plan ou reprendre un clip plus long (jamais figer la dernière image).")
    return out


with tempfile.TemporaryDirectory(dir=R) as d:
    with ThreadPoolExecutor(3) as ex: L = list(ex.map(faire, [(i, p, d) for i, p in enumerate(P['plans'])]))
    Path(d, 'l.txt').write_text(''.join(f"file '{f}'\n" for f in L)); N = sum(p['images'] for p in P['plans']); st = (P.get('sous_titres') or {}).get(a.format)
    cmd = ['-f', 'concat', '-safe', 0, '-i', f'{d}/l.txt']; v = '[0:v]'
    if st: cmd += ['-i', R / st]
    if P.get('audio'): cmd += ['-i', R / P['audio']]
    flt = f"{v}[1:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]" if st else f'{v}format=yuv420p[v]'
    son = ['-map', f'{2 if st else 1}:a:0', '-af', f'aresample=48000,apad,atrim=0:{N / 25}', '-c:a', 'aac', '-b:a', '192k', '-ar', 48000] if P.get('audio') else []
    Path(a.sortie).parent.mkdir(parents=True, exist_ok=True)
    c.ff(*cmd, '-filter_complex', flt, '-map', '[v]', *son, '-frames:v', N, '-r', 25, '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast' if a.brouillon else 'slow', '-crf', 24 if a.brouillon else 17, *TAGS, '-movflags', '+faststart', a.sortie)
print(f'{a.sortie} : {N} images, {N / 25:.2f} s, 1080x{H}' + ('' if P.get('audio') else ', SANS SON'))
