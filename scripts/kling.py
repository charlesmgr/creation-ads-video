"""Plan MUET : Kling v4 par fal.ai, en 720p. Image de départ (et de fin si besoin) → clip sans son.
  kling.py <id> --depart a.png [--fin b.png] --prompt "…" --duree 5 --sortie video/P03.mp4 [--derogation "raison"] [--a-blanc]
Durée : entier de 3 à 30 s. La v4 n'a ni negative_prompt, ni cfg, ni réglage audio. Elle sort toujours avec du son (retiré ici) et en BT.709 (aucune conversion)."""
import argparse, json, subprocess, tempfile, time
from pathlib import Path
from PIL import Image
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('id'); ap.add_argument('--depart', required=True); ap.add_argument('--fin'); ap.add_argument('--prompt', required=True); ap.add_argument('--duree', type=int, default=5)
ap.add_argument('--sortie', required=True); ap.add_argument('--derogation'); ap.add_argument('--a-blanc', action='store_true', help='montre la demande et le coût, ne dépense rien')
a = ap.parse_args()
if not 3 <= a.duree <= 30: c.stop('Kling v4 : durée de 3 à 30 s')
if Path(a.sortie).exists(): c.stop(f'{a.sortie} existe déjà : donner un autre nom (v2)')
corps = {'prompt': a.prompt, 'duration': a.duree, 'resolution': '720p'}; cout = a.duree * c.TARIFS['kling_720p_s']
for f in filter(None, (a.depart, a.fin)):
    if not Path(f).exists(): c.stop(f'image absente : {f}')
if a.a_blanc: print(json.dumps(corps, ensure_ascii=False), f'≈ {cout:.2f} $'); c.a_blanc(cout, True, a.derogation); raise SystemExit
H = {'Authorization': 'Key ' + c.cle('fal')}
refus = c.verifier(c.lire_projet(), cout, True, a.derogation)      # avant d'envoyer les images
if refus: c.stop(refus)


def envoyer(f):
    with tempfile.NamedTemporaryFile(suffix='.jpg') as t:       # JPEG q95 : envois plus légers et plus sûrs que le PNG
        Image.open(f).convert('RGB').save(t.name, quality=95, subsampling=0); brut = Path(t.name).read_bytes()
    code, b, _ = c.http('POST', 'https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3', H, {'content_type': 'image/jpeg', 'file_name': Path(f).stem + '.jpg'})
    if code != 200: c.stop(f'envoi fal HTTP {code}')
    d = json.loads(b); code, _, _ = c.http('PUT', d['upload_url'], {'Content-Type': 'image/jpeg'}, brut=brut)
    if code not in (200, 201, 204): c.stop(f'envoi fal HTTP {code}')
    return d['file_url']


corps['start_image_url'] = envoyer(a.depart)
if a.fin: corps['end_image_url'] = envoyer(a.fin)
n = c.reserver('kling v4 720p', a.id, cout, video=True, derogation=a.derogation, secondes=a.duree)
code, b, _ = c.http('POST', 'https://queue.fal.run/kling/v4/image-to-video', H, corps)
if code not in (200, 201, 202):
    if 400 <= code < 500: c.corriger(n, 0.0, f'refus HTTP {code}')
    c.stop(f"Kling HTTP {code} : {b[:400].decode(errors='replace')}. Si la réponse est ambiguë, vérifier l'historique fal avant de relancer.")
sub = json.loads(b); print('soumis', sub.get('request_id'), flush=True); t0 = time.time()
while True:
    time.sleep(6); code, b, _ = c.http('GET', sub['status_url'], H); s = json.loads(b).get('status') if code in (200, 202) else None
    if s == 'COMPLETED': break
    if s in ('FAILED', 'CANCELLED', 'ERROR'): c.corriger(n, 0.0, f'échec {s}'); c.stop(f'Kling {s} : {b[:400].decode(errors="replace")}')
    if time.time() - t0 > 1800: c.stop(f"30 min sans réponse ; demande {sub.get('request_id')} à relever plus tard, ne pas relancer à l'aveugle")
code, b, _ = c.http('GET', sub['response_url'], H); d = json.loads(b) if code == 200 else {}
if 'video' not in d: c.stop(f'Kling sans vidéo (HTTP {code}) : {b[:400].decode(errors="replace")}')
out = Path(a.sortie); out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix('.brut.mp4')
subprocess.run(['curl', '-sL', '--fail', '--retry', '5', '--max-time', '900', '-o', str(tmp), d['video']['url']], check=True)
c.ff('-i', tmp, '-map', '0:v:0', '-c:v', 'copy', '-an', out); tmp.unlink()
out.with_suffix('.json').write_text(json.dumps({'id': a.id, 'request_id': sub.get('request_id'), 'depart': a.depart, 'fin': a.fin, 'prompt': a.prompt, 'duree': a.duree}, ensure_ascii=False, indent=1))
print(f'{out} : {c.duree(out):.2f} s, en {time.time() - t0:.0f} s')
