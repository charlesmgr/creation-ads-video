"""Planche horodatée d'une vidéo : python3 scripts/planche.py in.mp4 out.jpg [--fps 2] [--w 216] [--cols 10]
Chaque vignette porte son temps (s). Sert aux revues de l'agent ↔ Astra."""
import argparse, os, subprocess, tempfile, glob
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--fps', type=float, default=2); ap.add_argument('--w', type=int, default=216); ap.add_argument('--cols', type=int, default=10)
a = ap.parse_args()
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['ffmpeg', '-v', 'error', '-i', a.inp, '-vf', f'fps={a.fps},scale={a.w}:-2', '-q:v', '3', os.path.join(d, '%04d.jpg')], check=True)
    fr = sorted(glob.glob(os.path.join(d, '*.jpg')))
    ims = [Image.open(f).convert('RGB') for f in fr]
    w, h = ims[0].size; cols = a.cols; pad = 4
    par_feuille = max(cols, (60000 // (h + pad)) * cols)   # un JPEG ne dépasse pas 65 535 px : un film long tient sur plusieurs feuilles
    try: font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 18)
    except Exception: font = ImageFont.load_default()
    for n, k0 in enumerate(range(0, len(ims), par_feuille)):
        lot = ims[k0:k0 + par_feuille]; rows = (len(lot) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * (w + pad) + pad, rows * (h + pad) + pad), (34, 34, 34)); dr = ImageDraw.Draw(sheet)
        for i, im in enumerate(lot):
            x = pad + (i % cols) * (w + pad); y = pad + (i // cols) * (h + pad)
            sheet.paste(im, (x, y)); lab = f'{(k0 + i + 0.5) / a.fps:4.1f}s'
            dr.rectangle([x + 3, y + 3, x + 66, y + 26], fill=(0, 0, 0)); dr.text((x + 7, y + 5), lab, fill=(255, 230, 0), font=font)
        out = a.out if len(ims) <= par_feuille else a.out.replace('.jpg', f'-{n + 1}.jpg')
        sheet.save(out, quality=82); print(out, len(lot), 'vignettes', sheet.size)
