"""Plan PARLÉ : HeyGen Avatar 6. Une image (UNE seule personne) + sa tranche de voix → un clip 1080×1920 (l'Avatar 6 n'accepte pas moins que 1080p).
  heygen.py <id> --image a.png --audio voix.wav --prompt "…" --sortie video/P04.mp4 [--expression default|less] [--derogation "raison"] [--a-blanc] [--mesurer]
  heygen.py solde"""
import argparse, base64, json, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image
import commun as c
A = 'https://api.heygen.com'


def appel(m, chemin, corps=None):
    code, b, _ = c.http(m, A + chemin, {'x-api-key': K, 'Accept': 'application/json'}, corps)
    return code, (json.loads(b) if b[:1] == b'{' else {'brut': b[:400].decode(errors='replace')})


def solde(): return float(appel('GET', '/v3/users/me')[1]['data']['wallet']['remaining_balance'])


if sys.argv[1:] == ['solde']:
    K = c.cle('heygen'); print(solde(), '$'); raise SystemExit
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('id'); ap.add_argument('--image', required=True); ap.add_argument('--audio', required=True); ap.add_argument('--prompt', default=''); ap.add_argument('--sortie', required=True)
ap.add_argument('--expression', choices=['default', 'less'], default='default'); ap.add_argument('--derogation'); ap.add_argument('--a-blanc', action='store_true'); ap.add_argument('--mesurer', action='store_true')
a = ap.parse_args()
if Path(a.sortie).exists(): c.stop(f'{a.sortie} existe déjà : donner un autre nom (v2)')
for f in (a.image, a.audio):
    if not Path(f).exists(): c.stop(f'fichier absent : {f}')
sec = c.duree(a.audio); cout = sec * c.TARIFS['heygen_avatar6_s']
corps = {'model': 'heygen-avatar-6', 'resolution': '1080p', 'output_width': 1080, 'output_height': 1920, 'motion_expressiveness': a.expression}
if a.prompt: corps['motion_prompt'] = a.prompt[:1200]
if a.a_blanc: print(json.dumps(corps, ensure_ascii=False), f'{sec:.2f} s ≈ {cout:.2f} $'); c.a_blanc(cout, True, a.derogation); raise SystemExit
K = c.cle('heygen'); b64 = lambda f: base64.b64encode(Path(f).read_bytes()).decode()
with tempfile.TemporaryDirectory() as d:
    Image.open(a.image).convert('RGB').save(f'{d}/i.png'); c.ff('-i', a.audio, '-ac', '1', '-ar', '48000', f'{d}/v.wav')
    corps['reference_images'] = [{'type': 'base64', 'media_type': 'image/png', 'data': b64(f'{d}/i.png')}]
    corps['audio'] = {'type': 'base64', 'media_type': 'audio/wav', 'data': b64(f'{d}/v.wav')}
avant = solde() if a.mesurer else None
n = c.reserver('heygen avatar 6', a.id, cout, video=True, derogation=a.derogation, secondes=round(sec, 2))
code, r = appel('POST', '/v3/models/avatars', corps)
if code not in (200, 201, 202):
    if 400 <= code < 500: c.corriger(n, 0.0, f'refus HTTP {code}')
    c.stop(f'HeyGen HTTP {code} : {json.dumps(r, ensure_ascii=False)[:500]}')
vid = r['data']['video_id']; print('soumis', vid, flush=True); t0 = time.time()
while True:
    time.sleep(10); code, r = appel('GET', f'/v3/models/videos/{vid}'); d = r.get('data') or {}
    if d.get('status') == 'completed': break
    if d.get('status') in ('failed', 'cancelled'): c.corriger(n, 0.0, 'échec'); c.stop(f"HeyGen {d.get('failure_code')} : {d.get('failure_message')}")
    if time.time() - t0 > 1800: c.stop(f"30 min sans réponse ; vidéo {vid} à relever plus tard, ne pas relancer à l'aveugle")
out = Path(a.sortie); out.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(['curl', '-sL', '--fail', '--retry', '5', '--max-time', '900', '-o', str(out), d['video_url']], check=True)
out.with_suffix('.json').write_text(json.dumps({'id': a.id, 'video_id': vid, 'image': a.image, 'audio': a.audio, 'prompt': a.prompt}, ensure_ascii=False, indent=1))
if a.mesurer: time.sleep(6); reel = avant - solde(); c.corriger(n, reel, 'solde mesuré'); print(f'coût réel {reel:.3f} $, soit {reel / sec:.4f} $/s')
print(f'{out} : {c.duree(out):.2f} s pour {sec:.2f} s de voix, en {time.time() - t0:.0f} s')
