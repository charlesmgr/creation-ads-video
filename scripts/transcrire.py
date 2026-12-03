"""Transcription mot à mot en local (0 $) : contrôle des prises et calage des sous-titres.
  transcrire.py <audio ou vidéo> <sortie.json> --langue fr [--script texte.txt]    --script : compare au texte voulu"""
import argparse, difflib, json, re, subprocess
from pathlib import Path
import commun as c
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('entree'); ap.add_argument('sortie'); ap.add_argument('--langue', required=True); ap.add_argument('--script'); a = ap.parse_args()
code = ("import sys,json,mlx_whisper\nr=mlx_whisper.transcribe(sys.argv[1],path_or_hf_repo='mlx-community/whisper-large-v3-turbo',word_timestamps=True,language=sys.argv[3])\n"
        "json.dump({'texte':r['text'].strip(),'mots':[{'m':w['word'],'d':round(w['start'],3),'f':round(w['end'],3)} for s in r['segments'] for w in s['words']]},open(sys.argv[2],'w'),ensure_ascii=False,indent=1)")
wav = Path(a.sortie).with_suffix('.16k.wav'); Path(a.sortie).parent.mkdir(parents=True, exist_ok=True); c.ff('-i', a.entree, '-ac', '1', '-ar', '16000', wav)
r = subprocess.run([c.ASR, '-c', code, str(wav), a.sortie, a.langue], capture_output=True, text=True); wav.unlink()
if r.returncode: c.stop(r.stderr[-600:])
d = json.loads(Path(a.sortie).read_text(encoding='utf-8')); mots = []
for w in d['mots']:      # un morceau sans espace devant (« 'ai », « -vous ») ou sans lettre (« ? ») appartient au mot d'avant
    m = w['m'].strip()
    if not m: continue
    if mots and (not w['m'].startswith(' ') or not re.search(r'\w', m)):
        mots[-1]['m'] += ('\u00a0' if m in '?!:;»' else '') + m; mots[-1]['f'] = w['f']
    else: mots.append({**w, 'm': m})
d['mots'] = mots; Path(a.sortie).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8'); print(d['texte'])
if a.script:
    n = lambda t: re.findall(r"[\w']+", re.sub(r'\[[^\]]*\]', ' ', t).replace('’', "'").lower())
    v, e = n(Path(a.script).read_text(encoding='utf-8')), n(d['texte']); s = difflib.SequenceMatcher(None, v, e, autojunk=False)
    ec = [(' '.join(v[i:j]), ' '.join(e[k:l])) for t, i, j, k, l in s.get_opcodes() if t != 'equal']
    print(f'concordance {s.ratio():.0%}'); [print(f'  voulu « {x} » / entendu « {y} »') for x, y in ec]
