"""Socle des scripts : clés lues à l'exécution (jamais affichées), appels HTTP, état du projet et enveloppe de budget."""
import contextlib, fcntl, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
# Pas de tiret dans les sous-titres : —, –, ou un - qui n'est pas entre deux lettres (le trait d'union de « peut-être » reste).
TIRET = re.compile(r'[—–‒―]|(?<![^\W\d_])-|-(?![^\W\d_])')
# Les coupes de lecture (sous-titres) : ce qui se lit d'un bloc reste ensemble (Charles, 14/12/2026 : « les cuts des ST doivent être
# cohérents pour la lecture »). cout_coupe dit le prix d'une coupe entre deux mots : 0 à la fin d'une phrase, plus c'est haut, plus elle casse la lecture.
FIN_PHRASE = re.compile(r'[.!?…]["»”)]*$')
_PONCT = re.compile(r'[,;:]["»”)]*$')
# Les petits mots, par langue : mêlées, les deux listes se trompent (« un an de », « en or de » lus comme l'article et la conjonction
# anglais ; « the car is », « my son and » comme le français). langue_de dit la langue d'un texte ; sans langue sûre, les deux listes jouent.
_MOTS = {
    'fr': dict(
        colles="""le la les l de des du d un une au aux à a en y ne n se s me m te t ce c cet cette ces qu que qui dont où
mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs
avec sans chez par pour sur sous dans vers entre contre comme mais donc et ou si quand car puis très trop plus moins""",
        sujets='je j tu il elle on ils elles tout tous',     # un sujet et son verbe : moins grave qu'un article
        aux="""ai as a avons avez ont suis es est sommes êtes sont avais avait avions aviez avaient étais était étions étiez étaient aurai auras aura
été eu serai seras sera vais vas va allons allez vont allais allait allaient peux peut pouvons pouvez peuvent pouvait veux veut voulait dois doit devait faut fallait""",
        negation='pas plus jamais rien personne guère point aucun aucune',
        liens="""et mais ou donc car ni puis alors parce puisque lorsque quand si comme qui que qu où dont pour afin sans avant après pendant tandis jusqu""",
        prep='à au aux de d des du dans sur sous chez avec par vers contre entre depuis en'),
    'en': dict(
        colles='the a an of to in on at by for from with my your his her its our their and or but if very',
        sujets='i you he she we they',
        aux='have has had am are was were will would can could must should',
        negation='',
        liens='and but or so because when if who that which where while until',
        prep='to in on at with from for of by'),
}
_LISTES = {lg: {k: set(v.split()) for k, v in m.items()} for lg, m in _MOTS.items()}
_LISTES[None] = {k: _LISTES['fr'][k] | _LISTES['en'][k] for k in _LISTES['fr']}
# des mots qui ne se trouvent que dans une langue (ni l'espagnol, ni l'italien, ni le portugais, ni l'allemand ne les partagent)
_REPERES = {'fr': set('et est je elle nous vous pas dans pour avec sur cette était avait une au aux ils elles très être fait tout sont'.split()),
            'en': set('the and is are you she we they not with this that were have had my your his of it what would been there'.split())}


def langue_de(textes):
    """« fr », « en », ou None si le texte ne le dit pas assez sûrement (une autre langue : les deux listes, comme avant)."""
    n = {lg: 0 for lg in _REPERES}
    for t in textes:
        for m in (t or '').split():
            b = _base(m)
            for lg, r in _REPERES.items(): n[lg] += b in r
    for lg, autre in (('fr', 'en'), ('en', 'fr')):
        if n[lg] >= 3 and n[lg] >= 3 * n[autre]: return lg
    return None

# La mention « histoire vraie » ne passe jamais vite (Charles, 14/12/2026 : « attention à ce que le "ceci est une histoire vraie" n'aille
# pas trop vite ») : 3 s au moins à l'écran, en carton comme en texte. sous_titres.py, carton.py et monter.py la contrôlent.
HISTOIRE_VRAIE = re.compile(r'histoire vraie|histoire vécue|true story|historia real|hist[oó]ria real|storia vera|wahre geschichte', re.I)
DUREE_HISTOIRE_VRAIE = 3.0


def _base(m):
    m = re.sub(r"[^\w'’]", '', m.lower()).replace('’', "'")
    return m.rsplit("'", 1)[-1] if re.match(r"(l|d|j|n|m|t|s|c|qu|jusqu|lorsqu|puisqu)'", m) else m.strip("'")


def cout_coupe(avant, apres, langue=None):
    """Prix d'une coupe de lecture entre le mot « avant » et le mot « apres ». 0 : fin de phrase ; 1 : virgule ; 4 : avant « et, mais, qui,
    parce que… » ; 8 : avant une préposition ; 14 : ailleurs ; 60 : entre un nombre et son unité, un prénom et un nom ;
    80 : après un pronom sujet ou un auxiliaire ; 100 : après un article, une préposition, une conjonction, avant « pas ».
    À partir de 80, la coupe casse la lecture. langue : « fr » ou « en » (langue_de sur tout le texte) ; None : les deux listes."""
    W = _LISTES.get(langue, _LISTES[None])
    if FIN_PHRASE.search(avant): return 0
    if _PONCT.search(avant): return 1
    a = _base(avant); e = re.match(r"(l|d|j|n|m|t|s|c|qu|jusqu|lorsqu|puisqu)['’]", apres.lower())
    b = e[1] if e else _base(apres)      # « qu'elle » commence par « que », « d'un » par « de »
    if re.search(r"['’]$", avant) or a in W['colles']: return 100
    if a in W['sujets'] or a in W['aux']: return 80
    if b in W['negation']: return 100
    if re.search(r'\d$', avant) and not re.match(r'\d', apres): return 60
    if avant[:1].isupper() and apres[:1].isupper(): return 60
    return 4 if b in W['liens'] else 8 if b in W['prep'] else 14


CONF = Path(os.environ.get('CREA_ADS_CONF') or Path.home() / '.config/creation-ads-video')


def reglage(nom, defaut=''):
    """Un chemin propre au poste : variable d'environnement, sinon reglages.env, sinon la valeur habituelle. Les clés ne passent pas par ici (voir cle.php)."""
    v = os.environ.get(nom)
    if not v and (CONF / 'reglages.env').is_file():
        for l in (CONF / 'reglages.env').read_text(encoding='utf-8').splitlines():
            k, _, w = l.partition('=')
            if k.strip() == nom and w.strip(): v = w.strip().strip('"\'')
    return os.path.expanduser(v or defaut)


AGY = reglage('AGY_BIN', '~/.local/bin/agy')
CODEX = reglage('CODEX_BIN', '/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex')
ASR = reglage('ASR_PYTHON', '~/.venvs/mlx-asr/bin/python')
REMOTION = reglage('REMOTION_KIT')


def agent():
    """Le nom de l'agent qui pilote le skill, pour les pages de validation : réglage AGENT_NOM, sinon d'après le shell qui lance
    le script (Claude Code pose CLAUDECODE, Codex CODEX_THREAD_ID, relevé le 14/12/2026), sinon « l'agent »."""
    nom = reglage('AGENT_NOM')
    if nom: return nom
    if os.environ.get('CLAUDECODE'): return 'Claude'
    if any(os.environ.get(k) for k in ('CODEX_THREAD_ID', 'CODEX_SESSION_ID', 'CODEX_SANDBOX')): return 'Codex'
    return "l'agent"

# Tarifs de référence en $ (relevés le 03/12/2026, sauf Kling le 05/11 et HeyGen le 25/11). À recaler sur les soldes réels.
TARIFS = {'kling_720p_s': 0.157, 'heygen_avatar6_s': 0.10, 'voix_v4_1000car': 0.08, 'musique_min': 0.15, 'bruitage_min': 0.12}

ETAPES = ['fiche', 'textes', 'decoupage', 'references', 'images', 'animatique', 'lot-30s', 'lot-1min', 'video', 'hook']


def stop(msg):
    sys.exit('ARRÊT : ' + msg)


# ---------------------------------------------------------------- clés
def cles(service):
    r = subprocess.run(['php', str(ICI / 'cle.php'), service], capture_output=True, text=True, env={**os.environ, 'CREA_ADS_INTERNE': '1'})
    try:
        return json.loads(r.stdout)
    except ValueError:
        return []


def cle(service):
    c = cles(service)
    if not c:
        stop(f"aucune clé {service} trouvée (voir references/acces.md, puis lancer acces.py)")
    return c[0]['cle']


def http(methode, url, entetes=None, corps=None, brut=None, delai=300, essais=3):
    """Renvoie (code, octets, en-têtes). Réessaie seulement les 429 (la requête n'a pas été exécutée) et les GET en erreur serveur :
    rejouer un POST ambigu pourrait payer deux fois."""
    data = brut if brut is not None else (json.dumps(corps).encode() if corps is not None else None)
    h = dict(entetes or {})
    if corps is not None:
        h.setdefault('Content-Type', 'application/json')
    for n in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=methode, headers=h), timeout=delai) as f:
                return f.status, f.read(), dict(f.headers)
        except urllib.error.HTTPError as e:
            rejouable = e.code == 429 or (e.code >= 500 and methode == 'GET')
            if rejouable and n < essais - 1:
                time.sleep(8 * (n + 1)); continue
            return e.code, e.read(), dict(e.headers)
        except OSError as e:
            if methode == 'GET' and n < essais - 1:
                time.sleep(4 * (n + 1)); continue
            return 0, str(e).encode(), {}


# ---------------------------------------------------------------- projet
def racine(depart=None):
    p = Path(depart or os.environ.get('AD_PROJET') or os.getcwd()).resolve()
    for d in [p, *p.parents]:
        if (d / 'projet.json').is_file():
            return d
    stop("aucun projet.json ici ni au-dessus : lancer « projet.py init », ou se placer dans le dossier de l'ad (ou AD_PROJET=<dossier>)")


@contextlib.contextmanager
def ouvrir_projet(depart=None):
    """Lecture-écriture verrouillée : plusieurs agents peuvent dépenser en même temps sans se marcher dessus."""
    r = racine(depart)
    with open(r / '.projet.lock', 'w') as v:
        fcntl.flock(v, fcntl.LOCK_EX)
        p = json.loads((r / 'projet.json').read_text(encoding='utf-8'))
        yield p
        tmp = r / '.projet.tmp'
        tmp.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding='utf-8')
        os.replace(tmp, r / 'projet.json')


def lire_projet(depart=None):
    return json.loads((racine(depart) / 'projet.json').read_text(encoding='utf-8'))


def validee(p, etape):
    return p['etapes'].get(etape, {}).get('statut') == 'validée'


def depense(p, phase=None):
    return round(sum(d['montant'] for d in p['depenses'] if phase in (None, d['phase'])), 4)


def verifier(p, montant, video=False, derogation=None):
    """La raison d'un refus, ou None. Sert à la vraie dépense et à l'essai à blanc."""
    phase = 'production' if validee(p, 'animatique') else 'preproduction'
    if video and phase == 'preproduction' and not derogation:
        return ("plan vidéo payant avant la validation de l'animatique. Faire valider l'animatique, ou passer --derogation \"raison\" si l'utilisateur l'a demandé.")
    total, pre = depense(p), depense(p, 'preproduction')
    if phase == 'preproduction' and pre + montant > p['plafond_animatique'] + 1e-9:
        return (f"préproduction : {pre:.2f} $ engagés + {montant:.2f} $ dépassent {p['plafond_animatique']:.2f} $. Demander l'accord de l'utilisateur.")
    if total + montant > p['budget'] + 1e-9:
        return (f"budget : {total:.2f} $ engagés + {montant:.2f} $ dépassent l'enveloppe de {p['budget']:.2f} $. Demander à l'utilisateur combien il ajoute.")


def a_blanc(montant, video=False, derogation=None):
    print('budget et validations : ' + (verifier(lire_projet(), montant, video, derogation) or "l'envoi serait accepté"))


def reserver(service, ident, montant, video=False, derogation=None, **details):
    """Inscrit la dépense AVANT l'appel. Refuse si l'enveloppe est dépassée. Renvoie le numéro de la dépense."""
    with ouvrir_projet() as p:
        refus = verifier(p, montant, video, derogation)
        if refus: stop(refus)
        phase = 'production' if validee(p, 'animatique') else 'preproduction'; total = depense(p)
        n = len(p['depenses']) + 1
        p['depenses'].append({'n': n, 'quand': time.strftime('%Y-%m-%d %H:%M:%S'), 'service': service, 'id': ident, 'montant': round(montant, 4),
                              'phase': phase, **({'derogation': derogation} if derogation else {}), **details})
        print(f"[budget] {service} {ident} : {montant:.3f} $ ; total {total + montant:.2f} / {p['budget']:.2f} $", file=sys.stderr)
        return n


def corriger(n, montant, note=''):
    with ouvrir_projet() as p:
        for d in p['depenses']:
            if d['n'] == n:
                d['montant'] = round(montant, 4); d['note'] = note


# ---------------------------------------------------------------- média
def duree(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        stop(f'durée illisible : {f}')


def ff(*args):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        stop('ffmpeg : ' + r.stderr[-900:])


def sonie(f):
    """Sonie intégrée (LUFS) d'un son. Un son de moins de 3 s est mesuré en boucle : la mesure en LUFS a besoin de durée, et une
    crête ne dit rien du niveau perçu."""
    d = duree(f); boucle = ['-stream_loop', str(int(3 / max(d, 0.05)) + 1)] if d < 3 else []
    r = subprocess.run(['ffmpeg', '-hide_banner', *boucle, '-i', str(f), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    v = re.search(r'"input_i"\s*:\s*"(-?[\d.]+|-inf)"', r)
    return float(v[1]) if v and v[1] != '-inf' and float(v[1]) > -69 else None


def brillance(f):
    """Le niveau d'un son au-dessus de 3 kHz, comparé au tout, en dB : une voix plus sourde ou plus brillante que les autres sonne
    enregistrée ailleurs. Dépend des mots dits : se compare sur plusieurs répliques, pas sur une seule."""
    def rms(af):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', af + 'astats=metadata=0', '-f', 'null', '-'], capture_output=True, text=True).stderr
        v = re.findall(r'RMS level dB: (-?[\d.]+|-inf)', r)
        return float(v[-1]) if v and v[-1] != '-inf' else None
    tout, haut = rms(''), rms('highpass=f=3000:poles=2,')
    return round(haut - tout, 1) if tout is not None and haut is not None else None
