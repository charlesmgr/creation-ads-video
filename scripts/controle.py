"""Contrôle technique d'un MP4 et planche horodatée à regarder SANS LE SON. Les mesures éliminent une mauvaise vidéo, elles ne valident pas une bonne.
  controle.py <video.mp4> [--format 9x16|4x5] [--fige 1.5] [--planche 2]"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('video'); ap.add_argument('--format', choices=['9x16', '4x5']); ap.add_argument('--fige', type=float, default=1.5); ap.add_argument('--planche', type=float, default=2); a = ap.parse_args()
ko = []


def t(ok, nom, v):
    print(('ok     ' if ok else 'ÉCHEC  ') + f'{nom} : {v}')
    if not ok: ko.append(nom)


j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', a.video], capture_output=True, text=True).stdout or '{}')
V = next((s for s in j.get('streams', []) if s['codec_type'] == 'video'), None); A = next((s for s in j.get('streams', []) if s['codec_type'] == 'audio'), None)
if not V: c.stop('pas de piste vidéo')
w, h = V['width'], V['height']; attendu = {'9x16': [(1080, 1920)], '4x5': [(1080, 1350)]}.get(a.format, [(1080, 1920), (1080, 1350)])
t((w, h) in attendu, 'taille', f'{w}x{h}'); t(V['r_frame_rate'] == '25/1', 'cadence', V['r_frame_rate']); t(V['codec_name'] == 'h264' and V['pix_fmt'] == 'yuv420p', 'codec', f"{V['codec_name']} {V.get('profile')} {V['pix_fmt']}")
t(V.get('color_space') == 'bt709', 'couleur', V.get('color_space')); dv = int(V['nb_read_frames']) / 25; t(abs(dv - float(j['format']['duration'])) < .1, 'durée', f"{V['nb_read_frames']} images décodées = {dv:.2f} s, fichier {float(j['format']['duration']):.2f} s")
flt = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', a.video, '-vf', f'scale=270:-2,blackdetect=d=0.08:pix_th=0.08,freezedetect=n=0.002:d={a.fige}', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
t(not re.findall('black_start', flt), 'images noires', re.findall(r'black_start:([\d.]+)', flt) or 'aucune'); g = re.findall(r'freeze_start: ([\d.]+)', flt); t(not g, f'image figée plus de {a.fige} s', g or 'aucune')
if not A: t(False, 'son', 'aucune piste')
else:
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', a.video, '-vn', '-af', 'silencedetect=n=-50dB:d=0.5,loudnorm=I=-16:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(e[e.rindex('{'):e.rindex('}') + 1]); i, tp = float(m['input_i']), float(m['input_tp'])
    t(-17.5 <= i <= -15.5, 'niveau', f'{i} LUFS (cible −16,5)'); t(tp <= -1.4, 'crête vraie', f'{tp} dBTP'); s = re.findall(r'silence_start: ([\d.-]+)', e); t(not s, 'silence total de plus de 0,5 s', s or 'aucun')
    t(A['codec_name'] == 'aac' and A['sample_rate'] == '48000', 'codec son', f"{A['codec_name']} {A['sample_rate']}")
pl = Path(a.video).with_suffix('.planche.jpg'); subprocess.run([sys.executable, str(c.ICI / 'planche.py'), a.video, str(pl), '--fps', str(a.planche)])
print('\nÀ corriger ou à justifier : ' + ', '.join(ko) if ko else '\nTechnique correcte. Reste le plus important : regarder la planche, puis le film entier.')
sys.exit(1 if ko else 0)
