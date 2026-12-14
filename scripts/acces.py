"""Vérifie tous les accès SANS DÉPENSER et sans afficher une clé. À lancer au début de chaque ad : python3 acces.py"""
import json, os, shutil, subprocess
from pathlib import Path
import commun as c

manque = []


def ligne(ok, nom, detail=''):
    print(f"{'OK    ' if ok else 'MANQUE'} {nom}{' : ' + detail if detail else ''}")
    if not ok:
        manque.append(nom)


def js(b):
    try:
        return json.loads(b)
    except ValueError:
        return {}


print(f"— Agent : {c.agent()}")
if os.environ.get('CODEX_SANDBOX') or os.environ.get('CODEX_SANDBOX_NETWORK_DISABLED'):
    ligne(False, 'Codex en accès complet', "ce shell tourne dans le bac à sable de Codex : sans réseau ni droit d'écrire hors du dossier, "
          "les API, Codex et Antigravity échouent. Relancer Codex en accès complet (codex --sandbox danger-full-access).")
print('— Outils locaux')
for nom, chemin in (('Antigravity (textes, images au choix)', c.AGY), ('Codex (images au choix, relecture)', c.CODEX), ('Transcription mlx-whisper', c.ASR)):
    ligne(Path(chemin).exists(), nom, '' if Path(chemin).exists() else chemin + ' absent')
for b in ('ffmpeg', 'ffprobe', 'php', 'node'):
    ligne(bool(shutil.which(b)), b)
try:
    import PIL; ligne(True, 'Pillow', PIL.__version__)
except ImportError:
    ligne(False, 'Pillow', 'pip3 install pillow')
if c.REMOTION and Path(c.REMOTION).is_dir(): ligne(True, 'Remotion', c.REMOTION)
else: print('       Remotion : non réglé (facultatif, REMOTION_KIT)')

print('— API (appels gratuits)')
for k in c.cles('fal')[:1] or [None]:
    if not k: ligne(False, 'fal.ai (Kling)', 'clé introuvable'); break
    code, b, _ = c.http('GET', 'https://rest.alpha.fal.ai/billing/user_balance', {'Authorization': 'Key ' + k['cle']}, delai=30)
    ligne(code == 200, 'fal.ai (Kling)', f"{k['source']}, solde {b.decode(errors='replace').strip()[:12]} $" if code == 200 else f"{k['source']}, HTTP {code}")
for k in c.cles('heygen') or [None]:
    if not k: ligne(False, 'HeyGen', 'clé introuvable'); break
    code, b, _ = c.http('GET', 'https://api.heygen.com/v3/users/me', {'x-api-key': k['cle'], 'Accept': 'application/json'}, delai=30)
    solde = ((js(b).get('data') or {}).get('wallet') or {}).get('remaining_balance')
    ligne(code == 200, f"HeyGen [{k['source']}]", f'solde {solde} $' if code == 200 else f'HTTP {code}')
    if code == 200: break
voix = musique = False
for k in c.cles('elevenlabs') or [None]:
    if not k: ligne(False, 'ElevenLabs', 'clé introuvable'); break
    h = {'xi-api-key': k['cle']}
    v, _, _ = c.http('GET', 'https://api.elevenlabs.io/v1/shared-voices?page_size=1', h, delai=30)
    m, b, _ = c.http('POST', 'https://api.elevenlabs.io/v1/music/plan', h, {'prompt': 'calm piano, 80 BPM, instrumental only', 'music_length_ms': 10000, 'model_id': 'music_v2_5'}, delai=90)
    print(f"       ElevenLabs [{k['source']}] : bibliothèque de voix HTTP {v}, musique HTTP {m}" + (' (permission music_generation absente)' if b'music_generation' in b else ''))
    voix |= v == 200; musique |= m == 200
ligne(voix, 'ElevenLabs, voix')
ligne(musique, 'ElevenLabs, musique', '' if musique else "activer « Music Generation » sur la clé dans le tableau de bord ElevenLabs (geste de l'utilisateur)")
for k in c.cles('openrouter')[:1] or [None]:
    if not k: ligne(False, 'OpenRouter (juges audio)', 'clé introuvable'); break
    code, _, _ = c.http('GET', 'https://openrouter.ai/api/v1/key', {'Authorization': 'Bearer ' + k['cle']}, delai=30)
    ligne(code == 200, 'OpenRouter (juges audio)', k['source'] if code == 200 else f'HTTP {code}')

print('\nTout est prêt.' if not manque else '\nÀ régler avant les étapes concernées : ' + ', '.join(manque))
