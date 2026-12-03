"""Écoute d'un son par un juge audio (OpenRouter), deux passages séparés. Ne traiter que ce qui revient dans les deux, puis vérifier sur l'extrait isolé.
  juge_audio.py <consigne.md> <sortie.md> <son1> [son2 son3] [--modele google/gemini-4-argon] [--passages 2]
La consigne pose des questions NEUTRES (« transcris phonétiquement ce que tu entends ») : nommer la faute la fait confirmer à tort.
Plusieurs sons = duel : le 2e passage inverse l'ordre, et un désaccord vaut égalité."""
import argparse, base64, json, tempfile
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('consigne'); ap.add_argument('sortie'); ap.add_argument('sons', nargs='+'); ap.add_argument('--modele', default='google/gemini-4-argon'); ap.add_argument('--passages', type=int, default=2)
a = ap.parse_args(); K = c.cle('openrouter'); txt = Path(a.consigne).read_text(encoding='utf-8'); res = []
for p in range(a.passages):
    sons = a.sons if p % 2 == 0 else a.sons[::-1]; contenu = [{'type': 'text', 'text': txt}]
    for s in sons:
        with tempfile.NamedTemporaryFile(suffix='.mp3') as t:
            c.ff('-i', s, '-vn', '-ac', '2', '-b:a', '128k', t.name); b = base64.b64encode(Path(t.name).read_bytes()).decode()
        contenu += [{'type': 'text', 'text': Path(s).name + ' :'}, {'type': 'input_audio', 'input_audio': {'data': b, 'format': 'mp3'}}]
    n = c.reserver('juge audio', f'{Path(a.sortie).stem}-{p + 1}', 0.03)
    code, b, _ = c.http('POST', 'https://openrouter.ai/api/v1/chat/completions', {'Authorization': 'Bearer ' + K}, {'model': a.modele, 'temperature': 0.2, 'usage': {'include': True}, 'messages': [{'role': 'user', 'content': contenu}]})
    if code != 200: c.corriger(n, 0.0, f'HTTP {code}'); c.stop(f'juge audio HTTP {code} : {b[:300].decode(errors="replace")}')
    d = json.loads(b); cout = (d.get('usage') or {}).get('cost')
    if cout is not None: c.corriger(n, cout, 'coût réel')
    res.append(f"## Passage {p + 1} ({', '.join(Path(s).name for s in sons)})\n\n{d['choices'][0]['message'].get('content') or '(vide)'}\n")
Path(a.sortie).write_text('\n'.join(res), encoding='utf-8'); print('\n'.join(res))
