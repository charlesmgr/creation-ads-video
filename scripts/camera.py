"""Le mouvement de caméra de chaque clip d'un lot, mesuré sur la partie montée (de « entree » à la coupe).
Charles, 14/12/2026 : « j'ai l'impression que toutes les vidéos font du zoom in […] 18min de zoom in ca risque d'être très mauvais a regarder ».
  python3 $S/camera.py video/lot-1/plan.json [video/lot-2/plan.json …]   (depuis le dossier de l'ad)
Par paire d'images (toutes les 0,25 s), une similitude estimée sur les points du décor (ORB + RANSAC), chaînée : zoom total (> 1 : on avance),
déplacement horizontal et vertical en part de la largeur. Verdict : « avance », « recule », « glisse », « monte/descend », « fixe »."""
import json, sys
from pathlib import Path
try: import cv2, numpy as np
except ImportError: sys.exit('camera.py demande OpenCV : python3 -m pip install opencv-python-headless')

R = Path.cwd()    # le dossier de l'ad, comme les autres scripts
orb = cv2.ORB_create(1500)


def images(f, t0, t1, pas=0.25):
    v = cv2.VideoCapture(str(R / f)); fps = v.get(cv2.CAP_PROP_FPS) or 25; out = []
    for t in np.arange(t0, t1 + 1e-6, pas):
        v.set(cv2.CAP_PROP_POS_FRAMES, round(t * fps)); ok, im = v.read()
        if ok: out.append(cv2.cvtColor(cv2.resize(im, (360, 640)), cv2.COLOR_BGR2GRAY))
    return out


def similitude(a, b):
    ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 20 or len(kb) < 20: return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(m) < 15: return None
    pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3)
    return np.vstack([M, [0, 0, 1]]) if M is not None and inl.sum() >= 12 else None


def mesure(f, t0, t1):
    ims = images(f, t0, t1); T = np.eye(3); trous = 0
    for a, b in zip(ims, ims[1:]):
        M = similitude(a, b)
        if M is None: trous += 1; continue
        T = M @ T
    s = float(np.hypot(T[0, 0], T[1, 0]))
    c = np.array([180, 320, 1.0]); d = T @ c       # où va le centre de l'image (sans le zoom)
    return s, (d[0] - 180) / 360, (d[1] - 320) / 640, trous, len(ims) - 1


def verdict(s, dx, dy):
    v = []
    if s > 1.04: v.append(f'avance ×{s:.2f}')
    elif s < 0.96: v.append(f'recule ×{s:.2f}')
    if abs(dx) > 0.06: v.append(f'glisse {abs(dx) * 100:.0f} %')
    if abs(dy) > 0.06: v.append(f'monte/descend {abs(dy) * 100:.0f} %')
    return ', '.join(v) or 'fixe'


if __name__ == '__main__':
    tous = []
    for p in sys.argv[1:]:
        for e in json.loads((R / p).read_text())['plans']:
            if not e.get('source', '').startswith('video/') or e.get('parle'): continue
            t0 = e.get('entree', 0); t1 = t0 + e['images'] / 25
            s, dx, dy, trous, n = mesure(e['source'], t0, t1); v = verdict(s, dx, dy); tous.append(v)
            print(f"{e['id']:8} {t1 - t0:4.1f} s  zoom {s:4.2f}  x {dx * 100:+4.0f} %  y {dy * 100:+4.0f} %  {v}" + (f'  ({trous}/{n} paires sans mesure)' if trous else ''))
    n = len(tous); av = sum(v.startswith('avance') for v in tous)
    print(f'\n{av}/{n} clips avancent, {sum(v.startswith("recule") for v in tous)} reculent, {sum(v == "fixe" for v in tous)} fixes')
    suite = max((len(x) for x in ''.join('a' if v.startswith('avance') else '.' for v in tous).split('.')), default=0)
    if n and (av > n / 3 or suite >= 3):   # Kling avance quand le prompt ne dit pas ce que fait la caméra (7-video.md)
        print(f'À REVOIR : trop d\'avancées ({av}/{n}, jusqu\'à {suite} de suite) : écrire la caméra de chaque prompt et varier')
