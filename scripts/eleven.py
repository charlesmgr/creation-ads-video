"""ElevenLabs en API directe : voix v4, musique v2.5, bruitages.
  eleven.py chercher --langue fr [--pays fr-FR] [--genre female] [--age middle_aged] [--mots "raspy"] [--extraits]    voix NATIVES de la bibliothèque (gratuit)
  eleven.py voix <voice_id> <texte.txt> <sortie.mp3> [--avant f] [--apres f] [--graine N] [--stabilite 0.4] [--langue fr]
  eleven.py bruitage "<description en anglais>" <secondes> <sortie.mp3> [--influence 0.6] [--boucle]
  eleven.py plan "<prompt en anglais>" <secondes> <plan.json>                                    plan de composition (gratuit)
  eleven.py musique <plan.json> <sortie.mp3>       ou   eleven.py musique --prompt "…" --secondes 30 <sortie.mp3> [--chante]   (instrumentale par défaut)"""
import argparse, base64, json, urllib.parse
from pathlib import Path
import commun as c
B = 'https://api.elevenlabs.io/v1'
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='cmd', required=True)
x = s.add_parser('chercher'); x.add_argument('--langue', required=True); x.add_argument('--genre'); x.add_argument('--age'); x.add_argument('--mots'); x.add_argument('--pays'); x.add_argument('--extraits', action='store_true'); x.add_argument('--n', type=int, default=100)
x = s.add_parser('voix'); x.add_argument('voice'); x.add_argument('texte'); x.add_argument('sortie'); x.add_argument('--avant'); x.add_argument('--apres')
x.add_argument('--graine', type=int); x.add_argument('--stabilite', type=float); x.add_argument('--langue')
x = s.add_parser('bruitage'); x.add_argument('texte'); x.add_argument('secondes', type=float); x.add_argument('sortie'); x.add_argument('--influence', type=float, default=0.6); x.add_argument('--boucle', action='store_true')
x = s.add_parser('plan'); x.add_argument('texte'); x.add_argument('secondes', type=float); x.add_argument('sortie')
x = s.add_parser('musique'); x.add_argument('plan', nargs='?'); x.add_argument('sortie'); x.add_argument('--prompt'); x.add_argument('--secondes', type=float); x.add_argument('--chante', action='store_true')
a = ap.parse_args()


def appel(methode, chemin, corps=None, delai=600, n=None):
    """Essaie les clés dans l'ordre tant qu'il s'agit d'une permission manquante (rien n'est facturé sur un 401)."""
    ks = c.cles('elevenlabs') or c.stop('aucune clé ElevenLabs (acces.py)')
    for i, k in enumerate(ks):
        code, b, h = c.http(methode, B + chemin, {'xi-api-key': k['cle']}, corps, delai=delai)
        if code in (200, 201): return b, h
        if code != 401: break
    if n: c.corriger(n, 0.0, f'échec HTTP {code}')
    c.stop(f'ElevenLabs HTTP {code} : {b[:500].decode(errors="replace")}')


def ecrire(p, octets):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(octets)


if a.cmd == 'chercher':
    q = {'page_size': a.n, 'language': a.langue, **({'gender': a.genre} if a.genre else {}), **({'age': a.age} if a.age else {}), **({'search': a.mots} if a.mots else {})}
    b, _ = appel('GET', '/shared-voices?' + urllib.parse.urlencode(q))
    for v in json.loads(b)['voices']:
        if v.get('language') != a.langue or (a.pays and v.get('locale') != a.pays): continue   # l'API renvoie aussi des voix d'une autre langue maternelle
        # même propriétaire : parfois le même comédien, à vérifier à l’oreille entre deux personnages d’un film
        print(v['voice_id'], '|', v['name'], '|', v.get('locale'), v.get('accent'), '|', v.get('age'), '|', v.get('descriptive'), '|', v.get('use_case'), '| propriétaire', (v.get('public_owner_id') or '')[:6])
        if a.extraits: print('   ', v.get('preview_url'))
elif a.cmd == 'voix':
    t = Path(a.texte).read_text(encoding='utf-8').strip()
    if len(t) > 10000: c.stop('plus de 10 000 caractères : découper par scène')
    corps = {'text': t, 'model_id': 'eleven_v4', **({'seed': a.graine} if a.graine is not None else {}), **({'language_code': a.langue} if a.langue else {}),
             **({'voice_settings': {'stability': a.stabilite}} if a.stabilite is not None else {})}
    if a.avant: corps['previous_text'] = Path(a.avant).read_text(encoding='utf-8').strip()[-600:]
    if a.apres: corps['next_text'] = Path(a.apres).read_text(encoding='utf-8').strip()[:600]
    n = c.reserver('voix eleven_v4', Path(a.sortie).stem, len(t) / 1000 * c.TARIFS['voix_v4_1000car'])
    b, _ = appel('POST', f'/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128', corps, n=n)
    d = json.loads(b); ecrire(a.sortie, base64.b64decode(d.pop('audio_base64')))
    Path(a.sortie).with_suffix('.json').write_text(json.dumps({'voice_id': a.voice, 'graine': a.graine, 'texte': t, 'alignement': d.get('alignment')}, ensure_ascii=False))
    print(a.sortie, f'{c.duree(a.sortie):.2f} s')
elif a.cmd == 'bruitage':
    n = c.reserver('bruitage', Path(a.sortie).stem, a.secondes / 60 * c.TARIFS['bruitage_min'])
    b, _ = appel('POST', '/sound-generation?output_format=mp3_44100_128', {'text': a.texte, 'duration_seconds': a.secondes, 'prompt_influence': a.influence, **({'loop': True} if a.boucle else {})}, n=n)
    ecrire(a.sortie, b); print(a.sortie, f'{c.duree(a.sortie):.2f} s')
elif a.cmd == 'plan':
    b, _ = appel('POST', '/music/plan', {'prompt': a.texte, 'music_length_ms': int(a.secondes * 1000), 'model_id': 'music_v2_5'})
    ecrire(a.sortie, json.dumps(json.loads(b), ensure_ascii=False, indent=1).encode()); print(a.sortie)
elif a.cmd == 'musique':
    if a.plan:
        plan = json.loads(Path(a.plan).read_text(encoding='utf-8')); sec = sum(k['duration_ms'] for k in plan['chunks']) / 1000
        corps = {'composition_plan': plan, 'model_id': 'music_v2_5', 'store_for_inpainting': True}
    elif a.prompt and a.secondes:
        sec = a.secondes; corps = {'prompt': a.prompt, 'music_length_ms': int(sec * 1000), 'model_id': 'music_v2_5', 'force_instrumental': not a.chante, 'store_for_inpainting': True}
    else: c.stop('donner un plan.json, ou --prompt et --secondes')
    n = c.reserver('musique v2.5', Path(a.sortie).stem, sec / 60 * c.TARIFS['musique_min'])
    b, h = appel('POST', '/music', corps, delai=900, n=n); ecrire(a.sortie, b)
    sid = next((v for k, v in h.items() if k.lower() == 'song-id'), None)
    Path(a.sortie).with_suffix('.json').write_text(json.dumps({'song_id': sid, 'demande': corps}, ensure_ascii=False, indent=1)); print(a.sortie, f'{c.duree(a.sortie):.2f} s', sid or '')
