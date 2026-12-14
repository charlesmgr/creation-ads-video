"""Mixage rejouable : voix alignées, musique et ambiance qui s'effacent dessous, bruitages. Sort un WAV 48 kHz stéréo pour monter.py.
  mixer.py <mix.json> <sortie.wav>
mix.json : {"duree": 62.4, "plan": "animatique/plan.json", "pistes": [
  {"type": "voix", "fichier": "audio/P01.mp3", "debut": 0.12, "id": "P01", "qui": "marie", "filtre": "aecho=0.8:0.7:12:0.15"},
  {"type": "musique", "fichier": "audio/musique.mp3", "debut": 0, "niveau": -33, "fondu_sortie": 1.5},
  {"type": "ambiance", "fichier": "audio/cuisine.mp3", "debut": 0, "duree": 20, "boucle": true, "fondu_entree": 0.2, "fondu_sortie": 0.3},
  {"type": "bruitage", "fichier": "audio/porte.mp3", "debut": 14.36, "niveau": -20}]}
- niveau : LUFS visés, piste par piste. Par défaut : voix -18, musique -34, ambiance -44, bruitage -24. C'est un point de départ : l'écart juste se règle à l'écoute.
- entree : secondes sautées au début du fichier ; duree : longueur gardée ; filtre : filtres ffmpeg libres (pièce, téléphone, porte fermée…).
- efface (musique et ambiance) : false pour que la piste ne baisse pas sous la voix (intro sans parole).

Les voix sont alignées (Charles, 14/12/2026 : « un vrai alignement audio pour une vraie cohérence globale auditive ») :
- toutes passent par la même chaîne (coupe-bas, compression douce), puis le filtre de leur lieu, puis le même niveau, mesuré en boucle
  pour une réplique courte ; "chaine": false la retire pour une piste ;
- le script compare les personnages (« qui », sinon « role » dans la fiche du son) entre eux : la brillance de chacun, sur sa voix
  d'origine (avant le filtre du lieu) et toutes ses répliques, et signale celui qui sonne enregistré ailleurs ; il signale aussi une réplique dont le niveau d'origine s'écarte de plus de 6 LU de celles du même personnage.

Une voix ne se coupe qu'entre deux phrases (Charles, 14/12/2026 : « uniquement entre les phrases et non en plein milieu ») : chaque
piste de voix est lue avec l'heure de ses mots (audio/x.mots.json de transcrire.py, ou audio/x.json s'il porte des « mots »). Une coupe
dans un mot est refusée ; une piste qui finit en pleine phrase doit être suivie de la suite à moins de 0,6 s (et une piste qui reprend
en pleine phrase, précédée de son début), sinon refus : on a coupé une phrase pour laisser passer l'image. Une piste coupée par
« entree » ou « duree » sans transcription est refusée. "derogation": "raison" seulement si l'utilisateur l'a demandé.

La musique est calée sur les scènes (Charles, 14/12/2026 : « elles ne doivent pas déborder n'importe comment sur les scènes ») :
avec « plan » (le plan de montage de monter.py), un morceau qui finit en pleine scène, ou qui commence juste avant une coupe, est
refusé. Une scène, c'est le numéro du plan (P03-05 → scène 03) ou son champ "scene". "debordement": "raison" pour un débord voulu."""
import argparse, json, re, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import commun as c

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('mix'); ap.add_argument('sortie')
a = ap.parse_args()
R = c.racine(Path(a.mix).resolve().parent)
m = json.loads(Path(a.mix).read_text(encoding='utf-8'))
NIV = {'voix': -18, 'musique': -34, 'ambiance': -44, 'bruitage': -24}
CHAINE_VOIX = 'highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=150'
D = float(m['duree'])


def longueur_de(p):
    src = R / p['fichier']; L = min(float(p.get('duree', 1e9)), D - p['debut'])
    return L if p.get('boucle') else min(L, c.duree(src) - float(p.get('entree', 0)))


def mots_de(src):
    """L'heure de chaque mot d'un son : audio/x.mots.json (transcrire.py), sinon audio/x.json s'il porte des « mots »."""
    for f in (src.with_suffix('.mots.json'), src.with_suffix('.json')):
        if f.is_file():
            d = json.loads(f.read_text(encoding='utf-8'))
            if isinstance(d, dict) and isinstance(d.get('mots'), list) and d['mots']: return d['mots']


def bornes_voix(p):
    """Où la voix de cette piste commence et finit dans le film, et si c'est au début et à la fin d'une phrase. Refuse une coupe dans un mot."""
    src = R / p['fichier']; ent = float(p.get('entree', 0)); sortie = ent + longueur_de(p); nom = p.get('id', p['fichier'])
    coupee = ent > 0.01 or sortie < c.duree(src) - 0.02; mots = mots_de(src)
    if mots is None:
        if coupee: c.stop(f"voix {nom} coupée sans sa transcription : lancer transcrire.py {p['fichier']} {Path(p['fichier']).with_suffix('.mots.json')} "
                          f"pour vérifier que la coupe tombe entre deux phrases.")
        return None
    for t in [x for x in (ent, sortie) if coupee]:
        dans = [x for x in mots if x['d'] + 0.03 < t < x['f'] - 0.03]
        if dans and not p.get('derogation'):
            c.stop(f"voix {nom} coupée dans le mot « {dans[0]['m']} » à {t:.2f} s du fichier : déplace « entree » ou « duree » dans un silence entre deux phrases.")
    # un mot compte dès qu'il commence dans la partie gardée : l'heure de fin d'un alignement déborde parfois après la fin du fichier
    garde = [x for x in mots if ent - 0.03 <= x['d'] < sortie - 0.03]; avant = [x for x in mots if x['d'] < ent - 0.03]
    if not garde: return None
    return {'nom': nom, 'debut': p['debut'] + garde[0]['d'] - ent, 'fin': p['debut'] + garde[-1]['f'] - ent, 'derogation': p.get('derogation'),
            'ouvre': not avant or bool(c.FIN_PHRASE.search(avant[-1]['m'])), 'ferme': bool(c.FIN_PHRASE.search(garde[-1]['m'])),
            'premiers': ' '.join(x['m'] for x in garde[:4]), 'derniers': ' '.join(x['m'] for x in garde[-4:])}


SOUFFLE = 0.6      # au-delà, un blanc dans une phrase s'entend comme une coupe


def phrases_entieres(V):
    """La voix ne s'arrête qu'à la fin d'une phrase : une piste qui finit (ou reprend) en pleine phrase doit être suivie (ou précédée)
    de la suite sans blanc ; sinon on a coupé la phrase pour laisser passer l'image."""
    V = sorted(V, key=lambda v: v['debut'])
    for i, v in enumerate(V):
        prec, suiv = (V[i - 1] if i else None), (V[i + 1] if i + 1 < len(V) else None); motifs = []
        if not v['ferme'] and (not suiv or suiv['debut'] - v['fin'] > SOUFFLE):
            motifs.append(f"s'arrête en pleine phrase (« …{v['derniers']} ») " + (f"et la voix ne reprend que {suiv['debut'] - v['fin']:.2f} s plus tard" if suiv else "et rien ne la suit"))
        if not v['ouvre'] and (not prec or v['debut'] - prec['fin'] > SOUFFLE):
            motifs.append(f"reprend en pleine phrase (« {v['premiers']}… ») " + (f"{v['debut'] - prec['fin']:.2f} s après la voix d'avant" if prec else "sans rien avant"))
        for x in motifs:
            if v['derogation']: print(f"voix {v['nom']} {x}, par dérogation : {v['derogation']}"); continue
            c.stop(f"voix {v['nom']} {x}. On coupe la voix pour laisser respirer l'image seulement entre deux phrases, jamais au milieu : "
                   f"recolle la phrase, ou déplace la coupe après son point.")


def scenes(plan):
    """Les coupes entre deux scènes, en secondes, et la scène de chaque intervalle."""
    P = json.loads((R / plan).read_text(encoding='utf-8'))['plans']; t, prec, bornes = 0.0, None, []
    for x in P:
        s = x.get('scene') or (re.match(r'P(\d+)-', x.get('id', '')) or [None, x.get('id')])[1]
        if prec is not None and s != prec: bornes.append((round(t, 3), prec, s))
        prec = s; t += x['images'] / 25
    return bornes, t


def musique_calee(p, bornes):
    """Refuse un morceau qui déborde sur une scène : il finit sur une coupe (ou à la fin du film), et ne commence pas juste avant une coupe."""
    deb, fin = p['debut'], p['debut'] + longueur_de(p); nom = p['fichier']; motifs = []
    if fin < D - 0.05 and bornes:
        b = min(bornes, key=lambda x: abs(x[0] - fin))
        if abs(b[0] - fin) > 0.25:
            dedans = [x for x in bornes if x[0] < fin]
            ou = f"en pleine scène {dedans[-1][2]}, {fin - dedans[-1][0]:.2f} s après sa coupe" if dedans else 'en pleine première scène'
            motifs.append(f"finit à {fin:.2f} s, {ou} ; la coupe la plus proche est à {b[0]:.2f} s ({b[1]} → {b[2]})")
    for b in bornes:
        if 0.25 < b[0] - deb < 2.0: motifs.append(f"commence à {deb:.2f} s, {b[0] - deb:.2f} s avant la coupe {b[1]} → {b[2]} : elle déborde sur la scène {b[1]}")
    for x in motifs:
        if p.get('debordement'): print(f"musique {nom} : {x}, voulu : {p['debordement']}"); continue
        c.stop(f"musique {nom} : {x}. Cale-la sur la coupe (« debut », « duree », « fondu_sortie » qui finit sur la coupe), "
               f"ou donne « debordement » avec la raison si ce débord est voulu.")


for i, p in enumerate(m['pistes']):
    if p.get('type') not in NIV: c.stop(f"piste {i} : type inconnu {p.get('type')}")
    if not (R / p['fichier']).is_file(): c.stop(f"fichier absent : {R / p['fichier']}")
    if p['debut'] >= D: c.stop(f"piste {i} ({p['fichier']}) commence après la fin du mixage")
    if longueur_de(p) <= 0: c.stop(f"piste {i} ({p['fichier']}) : rien à garder après l'entrée à {p.get('entree')} s")
    if p['type'] == 'voix' and c.duree(R / p['fichier']) - float(p.get('entree', 0)) > longueur_de(p) + 0.02 and 'duree' not in p:
        c.stop(f"voix {p.get('id', i)} coupée par la fin du mixage : allonger « duree » (la voix finit à {p['debut'] + c.duree(R / p['fichier']) - float(p.get('entree', 0)):.2f} s)")
phrases_entieres([b for b in (bornes_voix(p) for p in m['pistes'] if p['type'] == 'voix') if b])
musiques = [p for p in m['pistes'] if p['type'] == 'musique']
if musiques:
    if m.get('plan'):
        BORNES, fin_plan = scenes(m['plan'])
        if abs(fin_plan - D) > 0.1: print(f"attention : le plan dure {fin_plan:.2f} s, le mixage {D:.2f} s")
        for p in musiques: musique_calee(p, BORNES)
    else:
        print("musique : donne « plan » (le plan de montage) dans mix.json : sans lui, rien ne vérifie qu'elle tombe sur les scènes.")


def qui_de(p):
    """Le personnage d'une voix : « qui » dans mix.json, sinon « role » ou « qui » dans la fiche du son (audio/x.json)."""
    if p.get('qui'): return p['qui']
    f = (R / p['fichier']).with_suffix('.json')
    if f.is_file():
        d = json.loads(f.read_text(encoding='utf-8'))
        if isinstance(d, dict): return d.get('qui') or d.get('role')


def preparer(x):
    i, p, t = x; src = R / p['fichier']; net = f'{t}/{i}.wav'; longueur = longueur_de(p)
    filtres = ([CHAINE_VOIX] if p['type'] == 'voix' and p.get('chaine', True) else []) + ([p['filtre']] if p.get('filtre') else [])
    c.ff(*(['-stream_loop', '-1'] if p.get('boucle') else []), '-ss', p.get('entree', 0), '-i', src, '-t', f'{longueur:.4f}', '-vn',
         *(['-af', ','.join(filtres)] if filtres else []), '-ar', 48000, '-ac', 2, '-c:a', 'pcm_f32le', net)
    s = c.sonie(net)
    if s is None: c.stop(f"piste {i} ({p['fichier']}) est muette")
    return net, s, longueur, (c.brillance(src) if p['type'] == 'voix' and qui_de(p) else None)      # la voix d'origine, avant le filtre du lieu


with tempfile.TemporaryDirectory() as t:
    with ThreadPoolExecutor(6) as ex: prets = list(ex.map(preparer, [(i, p, t) for i, p in enumerate(m['pistes'])]))
    bus = {'voix': [], 'fond': [], 'libre': []}; voix = []
    for p, (net, s, longueur, bri) in zip(m['pistes'], prets):
        g = float(p.get('niveau', NIV[p['type']])) - s
        if p['type'] == 'voix': voix.append({'nom': p.get('id', p['fichier']), 'qui': qui_de(p), 'lufs': s, 'brillance': bri, 'duree': longueur})
        fe, fs = float(p.get('fondu_entree', 0.01)), float(p.get('fondu_sortie', 0.01))
        ch = f"volume={g:.2f}dB,afade=t=in:d={fe},afade=t=out:st={max(0, longueur - fs):.4f}:d={fs},adelay={round(p['debut'] * 1000)}:all=1"
        bus['voix' if p['type'] == 'voix' else 'fond' if p['type'] in ('musique', 'ambiance') and p.get('efface', True) else 'libre'].append((net, ch))
    entrees, g, noms = [], [], {}
    for b, l in bus.items():
        for k, (f, ch) in enumerate(l):
            g.append(f"[{len(entrees) // 2}:a]{ch}[{b}{k}]"); entrees += ['-i', f]
        if l:
            g.append(''.join(f'[{b}{k}]' for k in range(len(l))) + f"amix=inputs={len(l)}:normalize=0:duration=longest,apad=whole_dur={D:.4f},atrim=0:{D:.4f}[{b}]"); noms[b] = f'[{b}]'
    if 'voix' in noms and 'fond' in noms:
        g.append('[voix]asplit[v1][cle]'); g.append('[fond][cle]sidechaincompress=threshold=0.02:ratio=4:attack=60:release=450[f2]'); noms['voix'], noms['fond'] = '[v1]', '[f2]'
    g.append(''.join(noms.values()) + f'amix=inputs={len(noms)}:normalize=0:duration=longest,alimiter=limit=0.89:level=0,atrim=0:{D:.4f}[s]')
    c.ff(*entrees, '-filter_complex', ';'.join(g), '-map', '[s]', '-ar', 48000, '-ac', 2, '-c:a', 'pcm_s24le', a.sortie)

if voix:      # l'alignement des voix : ce qui sonne à part se réécoute, puis s'égalise (« filtre ») ou se reprend
    med = lambda l: sorted(l)[len(l) // 2] if l else None
    qui = {}
    for v in voix: qui.setdefault(v['qui'], []).append(v)
    if None in qui: print(f"{len(qui[None])} voix sans personnage : donne-leur « qui » dans mix.json pour comparer les personnages entre eux.")
    qui.pop(None, None)
    for n, l in qui.items():
        m_l = med([v['lufs'] for v in l])
        for v in l:
            if len(l) > 2 and abs(v['lufs'] - m_l) > 6: print(f"voix {v['nom']} ({n}) : niveau d'origine à {v['lufs'] - m_l:+.1f} LU de ses autres répliques   ← à réécouter")
    bri = {n: sum(v['brillance'] * v['duree'] for v in l if v['brillance'] is not None) / max(1e-9, sum(v['duree'] for v in l if v['brillance'] is not None))
           for n, l in qui.items() if any(v['brillance'] is not None for v in l)}
    m_b = med(list(bri.values()))
    for n, b in bri.items():
        ecart = b - m_b; part = len(bri) > 1 and abs(ecart) > 6
        print(f"voix de {n} : {len(qui[n])} réplique(s), {sum(v['duree'] for v in qui[n]):.0f} s, brillance {b:.1f} dB"
              + (f"   ← sonne à part : {'plus brillante' if ecart > 0 else 'plus sourde'} de {abs(ecart):.0f} dB que les autres voix. Réécoute-la à côté "
                 f"d'elles ; égalise-la (« filtre » : equalizer=f=4000:t=q:w=1:g={-ecart:+.0f}) ou reprends-la." if part else ''))
print(f'{a.sortie} : {c.duree(a.sortie):.2f} s, {len(m["pistes"])} pistes')
