"""Socle des scripts : clés lues à l'exécution (jamais affichées), appels HTTP, état du projet et enveloppe de budget."""
import contextlib, fcntl, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
# Pas de tiret dans les sous-titres : —, –, ou un - qui n'est pas entre deux lettres (le trait d'union de « peut-être » reste).
TIRET = re.compile(r'[—–‒―]|(?<![^\W\d_])-|-(?![^\W\d_])')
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
