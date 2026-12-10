"""Étape 5 : le prompt de l'image de chaque plan, écrit depuis le scénario enrichi → images/lots/departs.json et arrivees.json,
que image.py fabrique. Le lancer depuis le dossier de l'ad.
  plans.py                      tous les plans ; affiche d'abord le contrôle (ce qui manque au scénario pour un bon prompt)
  plans.py --voir P07-06        le prompt d'un plan (et de son arrivée), sans rien écrire
  plans.py --plans P07-01 …     seulement ces plans ;  --sortie <dossier> : écrire les lots ailleurs
  plans.py --plans P09-05 --candidats 3 --sortie images/lots/x   refaire un plan refusé : 3 candidats dans images/_retouches/
                                (P09-05, P09-05-b, P09-05-c), fabriqués en parallèle, puis juger_images.py choisit (10/12/2026)

Pourquoi ce script (10/12/2026, Soccer Star : 70 images sur 288 à retoucher, « le process déconne ») : neuf défauts sur dix venaient
d'un prompt trop pauvre, pas du modèle. Chaque prompt reçoit donc :
 - la tenue de chacun EN MOTS (tableau des tenues du § 3), qui prime sur l'image de référence ; les détails (numéro, brassard,
   badge, ruban) restent visibles dès que la partie du corps est dans le cadre ;
 - le regard de chacun (champ Cadre), et jamais l'objectif sauf si c'est écrit ;
 - l'instant AVANT l'action : rien de ce que l'action amène n'est déjà là (la chute, le sang, la porte ouverte, celui qui arrive) ;
 - l'axe en mots (§ 2, Axes, et « Qui est où ») : ce qu'on voit au fond ; ce qui est entre la caméra et la personne reste hors champ ;
 - chaque objet et chaque figurant EN MOTS (§ 3 et § 4), avec son état dans la scène, même quand son image n'a pas de place ;
 - les références dans cet ordre : les personnes (4 au plus ; au-delà, la 4e référence est une planche des personnes restantes,
   images/lots/planches/), puis la vue du lieu (plan large ou moyen) ou les objets (plan serré), puis le visage de chacun en plan
   serré ; 5 au plus ;
 - des mains seules (`*-mains`) portent les manches de la tenue que le personnage a dans cette scène.
 - les personnes comptées (« exactement 2 : … »), les corps (le poids posé), les visages (ceux des références), le lieu
   (une perspective, des meubles entiers), les ombres qui suivent la lumière (10/12/2026, « pousse au max les prompts »).
 - les refus du 10/12/2026 (tour 2) : chaque feuille fait face à celui qui s'en sert (un cahier de dessin tourné vers l'enfant
   qui dessine) ; l'image est verticale, une chose large (stade, tribune, but, voiture) est coupée par les bords, jamais
   écrasée ; les objets à leur vraie taille (un but de 7,32 m, une portière accrochée à la voiture) ; chacun garde la peau,
   les cheveux et la carrure de sa référence ; la vue du lieu donne son apparence, pas le cadrage.

Le scénario suit le format de 3-decoupage.md. Réglages propres à l'ad, facultatifs, dans images/plans.json :
  {"alias": {"ecrin": "references/objets/bague-ecrin.png",
             "lucas16-entrainement": {"pluie|orage": "references/personnages/lucas16-entrainement-boue.png", "": "…-sec.png"}},
   "sans_image": ["elena-live"], "ecrans": ["supporters-clip"]}
Un alias à plusieurs choix se décide sur le nom de la vue du lieu du plan (une expression régulière par choix, "" par défaut)."""
import argparse, json, re, sys
from pathlib import Path
import commun as c

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--voir', nargs='*'); ap.add_argument('--plans', nargs='*'); ap.add_argument('--sortie')
ap.add_argument('--candidats', type=int, default=1)
a = ap.parse_args()
R = c.racine()
T = (R / 'decoupage/scenario-enrichi.md').read_text(encoding='utf-8')
CONF = json.loads((R / 'images/plans.json').read_text(encoding='utf-8')) if (R / 'images/plans.json').exists() else {}
SANS_IMAGE_TYPES = ('Reprise', 'Écran', 'Carton')
SERRES = ('très gros plan', 'gros plan', 'plan rapproché', 'insert', 'détail')

COMMUN = ("A film still: the first frame of a shot of a realistic cinematic drama, vertical 9:16. Real people with real faces, natural skin "
          "with visible pores, real fabric and real places; shot on a full-frame cinema camera, the light of the location, fine film grain, "
          "true-to-life colours, exposed so that faces, hands and the place read clearly, even at night (a film night, never black). Real "
          "scale and real proportions (35 mm lens, no wide-angle distortion): people, furniture and objects keep their true sizes relative "
          "to each other. The frame is VERTICAL: a wide subject (a stadium, a pitch, a stand, a goal, a long table, a car, a row of "
          "people) keeps its real width and is CROPPED by the left and right edges of the image, continuing beyond them; the camera "
          "shows only the part that matters, never the whole thing squeezed narrower to fit. Every person has exactly the face, skin "
          "tone, hair colour and body build of their reference image. Nobody looks into the camera lens unless GAZE says so. "
          "Screens show only a plain glow (their images are added later). No readable text, no logos, no brands, no flags. Not a fashion "
          "shoot, not an advertisement, not CGI, not an illustration.")
BANDE = ("Keep the band from 51% to 66% of the image height (measured from the top) free of faces and hands: it carries the subtitles. "
         "Everything that matters sits between 16% and 50% or between 67% and 84% of the height.")
AVANT = ("THE INSTANT: this image is the instant just BEFORE the action below. Nothing the action brings is visible yet: nothing has "
         "fallen, broken, opened, bled or been thrown; nobody has knelt, cried out, turned or touched yet; someone who arrives is only at "
         "the edge of the frame. If WHAT WE SEE describes the result of the action, draw the state just before it.")
TENUE = ("COSTUMES (this text wins over the reference images when they differ; numbers, armbands, badges, ribbons and crests stay "
         "visible whenever that part of the body is in frame). Each garment is built like a real one: its collar, its buttons in a line, "
         "its seams, sleeves ending at the wrists, folds where the body bends, the same on both sides of the body:")
GENS = ("PEOPLE IN THE FRAME: exactly {n}: {noms}, each of them once. Every other part of the frame shows the place itself.")
GENS_FOULE = ("PEOPLE IN THE FRAME: {noms}, each of them once; around them only the extras that WHAT WE SEE and OBJECTS AND EXTRAS describe, each a "
              "distinct person with their own face, build, posture and clothes.")
CORPS = ("BODIES (check each person before finishing): two arms and two legs, at natural angles, with the proportions of a real body "
         "of that age; the weight carried by what carries it: feet flat on the ground, a seated person's thighs on the seat and back "
         "against the backrest, elbows resting on the table when they lean; hair and clothes fall with gravity. Bodies, furniture and "
         "objects each keep their own space and touch only where they meet.")
VISAGES = ("FACES: each face with a reference image is exactly that face, at the age given: the same eyes, nose, mouth, ears, hairline, hair length and "
           "colour, skin, marks, glasses and jewellery. Two eyes looking in the same direction, round irises of the same colour, natural "
           "teeth, two ears at the same height. Each expression is the emotion of this instant, played by a real person.")
LIEU_REEL = ("THE PLACE: one coherent perspective from the camera position, vertical lines straight, one horizon. Every piece of "
             "furniture is complete and stands on the floor (a chair on its four legs, a table on its legs); doors, windows, walls and "
             "furniture are where the camera axis and the place reference put them, with only what they show on surfaces.")

PRES = ("The place reference shows the place along this camera axis. The camera stands at the distance of the framing: behind each "
        "person only what lies behind their position in the place; what stands between the camera and them (a table, a chair) is out "
        "of frame or a soft edge in the foreground, never behind them.")
CADRAGES = [   # la taille de plan, définie pour le modèle (le plus précis d'abord)
 ('très gros plan', "an extreme close-up: one detail (an eye, a hand, an object, a lock of hair) fills the frame"),
 ('gros plan', "a close-up: the face fills the frame, from the top of the head to the top of the shoulders (or one detail, as large)"),
 ('plan rapproché', "a medium close-up: from the top of the head to the middle of the chest"),
 ('plan américain', "a cowboy shot: from the head to mid-thigh"),
 ('plan moyen', "a medium shot: the whole body, or head to knees, with the place around"),
 ('plan large', "a wide shot: the whole place; the people smaller but readable, each at least a quarter of the image height"),
 ("plan d'ensemble", "an establishing shot: the whole place, the people small"),
 ('insert', "an insert: a close detail of hands or an object filling the frame"),
 ('vue subjective', "a point-of-view shot: what the character sees, from their eyes")]
MAINS = ("HANDS (critical, check every hand before finishing): each visible hand has exactly five digits, one thumb and four fingers, "
         "with natural joints, nails and lengths; nothing fused, missing, doubled, twisted or bent backwards. Follow each arm from its "
         "shoulder: every hand belongs to a visible arm of the right person, at a natural angle, wrist and forearm visible or clearly "
         "out of frame. Left and right: a person facing the camera has their LEFT hand on the RIGHT side of the image; seen from behind, on "
         "the LEFT side; in a point-of-view shot or an insert seen from the owner's side (we see their hands as they see them), their LEFT "
         "hand is on the LEFT of the image. A RIGHT hand with the fingers up shows its thumb on the right of the image when we see the palm, on the left when "
         "we see the back of the hand (nails visible); the reverse for a left hand. A hand that holds something wraps its fingers around "
         "it, in contact, never floating or melted into the palm. The hands of two people never merge. A hand with nothing to do rests "
         "relaxed and simple, or stays out of frame.")
MAINS_SUJET = ("THE HANDS ARE THE SUBJECT OF THIS SHOT: large, sharp, anatomically perfect, every finger countable; the skin, nails and "
               "marks exactly as described.")
PAPIERS = ("PAPERS, DRAWINGS, PHOTOS AND CARDS (critical, check their orientation before finishing): each paper faces the person "
           "who uses it. A page, notebook or drawing that a character reads, writes or draws on, or that lies open in front of the "
           "person who drew it, is turned toward that person, the way they would read it: the top of the page on the side away from "
           "them, the bottom of the page toward them. When that person faces the camera, the camera sees that page upside down, and that "
           "is right. A sheet a character holds up to read faces that character, so we see its plain back. A paper that nobody uses, "
           "or that is shown to the camera (a poster on a wall, a photo held out, a badge or ID card worn on the chest), is upright for "
           "the viewer: the people drawn or printed on it have their heads toward the TOP of the image. Writing is only short grey lines, "
           "never letters or numbers; a child's drawing is in coloured pencil.")
MOTS_PAPIER = re.compile(r"\b(feuilles?|papiers?|contrats?|cahiers?|carnets?|dessins?|lettres?|photos?|photomaton|cartes?|badges?|"
                         r"documents?|dossiers?|livres?|enveloppes?|affiches?|journal|journaux|tickets?|pages?|ordonnances?|test|"
                         r"bâtonnet|écriteau|pancarte)\b", re.I)
MOTS_FOULE = re.compile(r"\b(foule|public|supporters?|spectateurs?|passants?|clients?|élèves|joueurs|équipes?|invités|gens|monde)\b", re.I)
MOTS_MAINS = re.compile(r"\bmains?\b|doigts?|paume|poing|poignet|pouce|-mains", re.I)
OBJETS_REELS = [   # (mots du plan, la phrase) : chaque objet construit comme en vrai, à sa vraie taille
 (r"\b(téléphones?|portables?|smartphones?|appareils? photo|caméras|perche|poignée)\b|tel-[\w-]+|caméra de (?:télé|presse)",
  "a phone seen from the back shows its camera module (two or three round lenses and a small flash, in a top corner) and its plain "
  "back, in the colour of its reference; seen from the front, its screen (a plain glow); on a handheld grip, the grip holds the "
  "phone's lower edge and the phone's back faces whoever is in front of the person filming. A camera shows its lens; a TV or a "
  "screen its glass and frame"),
 (r"\b(voitures?|portières?|taxis?|camionnettes?|berlines?)\b|voiture-[\w-]+",
  "a car door, front or rear, hangs on hinges at its FRONT edge, joined to the body of the car; open, it swings outward from that "
  "edge at an angle, its window frame in line with the roof; whoever gets out steps out between the open door and the body. A rear "
  "door sits behind the front door, under the rear side window; a car is about 1.45 m high: its roof reaches an adult's shoulder"),
 (r"\b(buts?|lucarnes?)\b|gardien de but",
  "a football goal is 7.32 m wide and 2.44 m high: a standing adult reaches about three quarters of the crossbar, and a diving "
  "goalkeeper, from fingertips to boots, spans about a third of the goal's width; in this vertical frame the goal is cropped by an "
  "edge unless it is far away"),
 (r"\b(stades?|tribunes?|gradins?|terrain de (?:foot|football))\b",
  "a stadium keeps its real proportions: a pitch is about 105 m long and 68 m wide, a stand rises in long straight tiers; a vertical "
  "frame shows only a slice of it (one stand, one corner, one part of the pitch), cut by the left and right edges"),
]


def planche(id_, fichiers):
    """Plusieurs personnes côte à côte, à la même hauteur, sur une seule image de référence."""
    from PIL import Image
    ims = [Image.open(R / f).convert('RGB') for f in fichiers]
    h = 1400; ims = [im.resize((round(im.width * h / im.height), h)) for im in ims]
    pl = Image.new('RGB', (sum(im.width for im in ims) + 24 * (len(ims) - 1), h), 'white')
    x = 0
    for im in ims: pl.paste(im, (x, 0)); x += im.width + 24
    sortie = Path('images/lots/planches') / f'{id_}.png'
    (R / sortie).parent.mkdir(parents=True, exist_ok=True); pl.save(R / sortie)
    return sortie.as_posix()


def objets_reels(texte):
    phrases = [ph for motif, ph in OBJETS_REELS if re.search(motif, texte, re.I)]
    return ("REAL OBJECTS, built like the real thing, at their real size: " + '; '.join(phrases) + '.') if phrases else ''
CASSE = ("AVOID (the video breaks it), unless WHAT WE SEE asks for it: a small object closed inside a fist, two hands clasped in "
         "close-up, an object in mid-fall, a ring being slipped on a finger, a tiny character, text on an object that moves.")
PLUIE_PARLE = ("No rain drawn in the air in front of the face (the rain is added in the edit; HeyGen would freeze it): the face and the "
               "hair are wet, the background softly out of focus.")
PARLE = ("This face will speak (HeyGen): front or three-quarter view, large enough, the mouth closed or barely open, nothing in front of "
         "the mouth, the hands away from the face or out of frame; the expression of the scene on the face; the eyes toward the person "
         "spoken to, as GAZE says, just off the lens.")


def bloc(motif, texte=T, niveau=3):
    """Le texte sous le titre trouvé, jusqu'au prochain titre de même niveau ou plus haut."""
    m = re.search(motif, texte, re.M)
    if not m: return ''
    reste = texte[m.end():].split('\n', 1)[-1]
    fin = re.search(r'^#{2,%d} ' % niveau, reste, re.M)
    return reste[:fin.start()] if fin else reste


def axes(b):
    """Les axes d'un lieu, en liste (« - **A** : … ») ou en ligne (« **Axes** : **A** … **B** … »)."""
    d = dict(re.findall(r'^- \*\*([A-Z]{1,3}|SDB)\*\* ?:? (.+)$', b, re.M))
    ligne = re.search(r'^\*\*Axes\*\* ?: (.+)$', b, re.M)
    if ligne:
        bouts = re.split(r'\*\*([A-Z]{1,3}|SDB)\*\* ', ligne.group(1))
        d.update({bouts[i]: bouts[i + 1].strip() for i in range(1, len(bouts) - 1, 2)})
    return d


def cellules(texte):
    """Les lignes d'un tableau markdown dont la 1re cellule est un `id` → {id: [cellules suivantes]}."""
    out = {}
    for ligne in texte.splitlines():
        m = re.match(r'^\|\s*`([\w-]+)`([^|]*)\|(.*)\|\s*$', ligne)
        if m: out[m.group(1)] = [x.strip() for x in m.group(3).split('|')] + [m.group(2)]   # la fin de la 1re cellule en dernier
    return out


# § 2 : les lieux, leurs axes en mots, « qui est où », leurs phrases de lumière
LIEUX = {}
for m in re.finditer(r'^### 2\.\d+ `([\w-]+)`', T, re.M):
    b = bloc(r'^### 2\.\d+ `' + re.escape(m.group(1)) + '`')
    LIEUX[m.group(1)] = {
        'axes': axes(b),
        'ou': ' '.join(re.findall(r'^- \*\*Qui est où[^*]*\*\* ?: (.+)$', b, re.M)),
        'lumieres': dict(x for l in b.splitlines() if l.startswith('- `') or 'Lumière' in l
                         for x in re.findall(r'`([\w-]+)`[^«`\n]*« ([^»]+) »', l))}
NOMS_LIEUX = sorted(LIEUX, key=len, reverse=True)

# § 3 : les personnages (nom, âge, silhouette, tenues en mots, scènes de chaque tenue) et les figurants
PERSOS, TENUES, FIGURANTS = {}, {}, {}
p3 = bloc(r'^## 3\. ', niveau=2)
for m in re.finditer(r'^### ([^\n]+)\n', p3, re.M):
    tete = m.group(1).strip(); b = bloc(r'^### ' + re.escape(tete) + r'\n', p3)
    if re.match(r'Les figurants', tete):
        FIGURANTS.update({k: v[0] for k, v in cellules(b).items()}); continue
    nom = re.split(r' \(| —| ·', tete)[0].strip()
    age = re.search(r'\((\d+) ans\)', tete)
    silh = re.search(r'^- \*\*Silhouette\*\* ?: (.+)$', b, re.M)
    traits = re.search(r'^- \*\*Traits\*\*[^:]*: (.+)$', b, re.M)
    taille = re.search(r'\d,\d\d m[^,;)]*', traits.group(1)) if traits else None
    ages = dict(re.findall(r'^- \*\*À [^*]+\*\* \(`([\w-]+)`\) ?: (.+)$', b, re.M))
    PERSOS[nom] = {'age': age.group(1) if age else '', 'silhouette': silh.group(1) if silh else (taille.group(0) if taille else ''),
                   'ages': ages, 'traits': traits.group(1) if traits else ''}
    for t, cel in cellules(b).items():
        TENUES[t] = {'nom': nom, 'quoi': cel[0], 'scenes': ' '.join(cel[1:])}   # « (S01 aussi) » compte
    ligne = re.search(r'^- \*\*Tenues\*\* ?: (`.+)$', b, re.M)   # ou en ligne : « `id` (S01, S16) : quoi. `id2` (S25) : quoi. »
    if ligne:
        for tid, sc, quoi in re.findall(r'`([\w-]+)`\s*(\([^)]*\))?\s*:\s*(.+?)(?=\s*`[\w-]+`\s*(?:\([^)]*\))?\s*:|$)', ligne.group(1)):
            TENUES.setdefault(tid, {'nom': nom, 'quoi': quoi.strip().rstrip('.'), 'scenes': sc})
# § 4 : les objets (description, états par scène)
OBJETS = {k: {'quoi': v[0], 'etats': v[1] if len(v) > 1 else ''} for k, v in cellules(bloc(r'^## 4\. ', niveau=2)).items()}
ECRANS = set(CONF.get('ecrans', [])) | {k for k, v in OBJETS.items() if k.startswith(('ecran', 'tele')) or '(écran)' in v['etats']}


def scenes_de(cellule):
    out = set()
    for d, f in re.findall(r'S(\d\d)(?: à S(\d\d))?', cellule):
        out |= {f'S{n:02d}' for n in range(int(d), int(f or d) + 1)}
    return out


def base(id_, table):
    """L'entrée d'un tableau dont l'id est le plus long préfixe de id_ (`seau-renverse` → `seau`)."""
    for k in sorted(table, key=len, reverse=True):
        if id_ == k or id_.startswith(k + '-'): return k
    return None


def qui(ref):
    """(nom, âge, prefixe) d'une tenue ou de mains, sinon None."""
    t = TENUES.get(ref) or TENUES.get(base(ref, TENUES) or '')
    prefixe = ref.split('-')[0]
    if not t:
        t = next((v for k, v in TENUES.items() if k.split('-')[0] == prefixe), None)
        if not t: return None
    age = re.search(r'\d+$', prefixe)
    return t['nom'], age.group(0) if age else PERSOS[t['nom']]['age'], prefixe


def hauteur(nom, prefixe):
    """La taille d'un personnage à cet âge : la ligne de son âge, sinon sa silhouette, sinon ses traits (« 1,62 m »)."""
    for x in (PERSOS[nom]['ages'].get(prefixe, ''), PERSOS[nom]['silhouette'], PERSOS[nom]['traits']):
        m = re.search(r'\d,\d\d m', x)
        if m: return m.group(0)
    return ''


def tenue_de_scene(prefixe, scene):
    for k, v in TENUES.items():
        if k.split('-')[0] == prefixe and scene in scenes_de(v['scenes']) and not k.endswith('-mains'): return k
    return None


def visage(nom, prefixe):
    """Le visage validé de ce personnage à cet âge : `<prefixe>-visage.png` ; sinon `<nom>-visage.png` (le visage de l'âge principal,
    le plus grand âge de ses tenues) ; sinon celui d'un âge à 2 ans près. Jamais le visage d'un autre âge : il vieillirait ou rajeunirait."""
    r = R / 'references'; n = nom.lower()
    if (r / f'{prefixe}-visage.png').exists(): return f'references/{prefixe}-visage.png'
    age = re.search(r'\d+', prefixe)
    ages = [int(re.search(r'\d+', k.split('-')[0]).group()) for k, v in TENUES.items() if v['nom'] == nom and re.search(r'\d', k.split('-')[0])]
    if (r / f'{n}-visage.png').exists() and (not age or int(age.group()) == max(ages, default=0)): return f'references/{n}-visage.png'
    if age:
        proches = [f for f in r.glob(f'{n}[0-9]*-visage.png') if abs(int(re.search(r'\d+', f.name).group()) - int(age.group())) <= 2]
        if proches: return f'references/{proches[0].name}'
    return None


def resoudre(r, vue):
    al = CONF.get('alias', {}).get(r)
    if isinstance(al, str): return al
    if isinstance(al, dict):
        for motif, f in al.items():
            if motif and re.search(motif, vue or ''): return f
        return al.get('')
    for d in ('lieux/axes', 'personnages', 'objets', 'figurants', 'lieux'):
        if (R / 'references' / d / f'{r}.png').exists(): return f'references/{d}/{r}.png'
    return None


def plans():
    corps = T[T.index('## 7. '):] if '## 7. ' in T else T
    for m in re.finditer(r'^#### (P\d\d-\d\d) · ([^\n]+)\n(.*?)(?=\n#### |\n### |\n## |\Z)', corps, re.M | re.S):
        pid, entete, txt = m.groups()
        champs = {k.lower(): v.strip() for k, v in re.findall(r'^- \*\*([^*]+)\*\*\s*:\s*(.+)$', txt, re.M)}
        bouts = [x.strip() for x in entete.split(' · ')]
        axe = re.search(r'axe ([\w-]+)', entete)
        yield {'id': pid, 'scene': 'S' + pid[1:3], 'type': bouts[0], 'cadrage': bouts[2] if len(bouts) > 2 else '',
               'axe': axe.group(1) if axe else '', 'entete': entete, 'refs': re.findall(r'`([^`]+)`', champs.get('références', '')), **champs}


def vue_du_lieu(refs, axe_entete):
    for r in refs + ([axe_entete] if axe_entete else []):
        for l in NOMS_LIEUX:
            m = re.match(re.escape(l) + r'-([A-Z]{1,3}|SDB)(?:-(.+))?$', r)
            if m: return r, l, m.group(1), m.group(2) or ''
    return None, None, None, None


def regard(cadre):
    bouts = [x.strip().rstrip('.') for x in re.split(r';|\. |, ', cadre) if re.search(r'regard|yeux|tourn|vers (le|la) bord', x)]
    return ' ; '.join(bouts)


def objets_en_mots(champ, scene):
    out = []
    for oid in re.findall(r'`([\w-]+)`', champ):
        b = base(oid, OBJETS)
        if not b or b in ECRANS: continue
        etats = OBJETS[b]['etats']
        etat = next((e for e in etats.split('→') if scene in scenes_de(e)), '') if '→' in etats else ''
        out.append(f"« {oid} » = {OBJETS[b]['quoi']}" + (f" (here: {etat.strip()})" if etat else ''))
    return out


LUM_SCENE = {}   # (scène, lieu) → la lumière qu'y donnent les autres plans
AVANT_PLAN = {}  # plan → le plan d'avant dans la même scène (pour les raccords)


def scene_ou(scene):
    """La ligne « Qui, où » de l'en-tête de la scène."""
    b = bloc(r'^### ' + scene + r' ')
    m = re.search(r'^\*\*Qui, où\*\* ?: (.+)$', b, re.M)
    return m.group(1).strip() if m else ''


def cadrage_en_mots(cadrage):
    c_ = cadrage.lower()
    defi = next((d for k, d in CADRAGES if c_.startswith(k) or k in c_), '')
    angle = ' Seen from below (low angle).' if 'contre-plongée' in c_ else (' Seen from above (high angle).' if 'plongée' in c_ else '')
    return (defi + '.' if defi else '') + angle


def construire(p, avertir):
    vue_ref, lieu, axe, lum = vue_du_lieu(p['refs'], p['axe'])
    if lieu and not lum and (p['scene'], lieu) in LUM_SCENE:   # plan sans vue du lieu : celle de son axe, dans la lumière de la scène
        lum = LUM_SCENE[(p['scene'], lieu)]; vue_ref = f'{lieu}-{axe}-{lum}'
        if not resoudre(vue_ref, vue_ref): avertir(f"{p['id']} : pas de vue `{vue_ref}` (references/lieux/axes/)")
    lumiere = LIEUX[lieu]['lumieres'].get(lum, '') if lieu else ''
    serre = p['cadrage'].lower().startswith(SERRES)
    persos, objets, figur, sans = [], [], [], []
    for r in p['refs']:
        if r == vue_ref or vue_du_lieu([r], '')[0]: continue           # une seule vue du lieu : celle de l'axe du plan
        if r in ECRANS or base(r, OBJETS) in ECRANS or r.startswith('carton'): continue
        f = resoudre(r, vue_ref)
        q = qui(r)
        if q: (persos.append((r, f, q)) if f else sans.append(r)); continue
        if r in FIGURANTS or '/figurants/' in (f or ''): figur.append((r, f)); continue
        objets.append((r, f)) if f else sans.append(r)
    # les tenues en mots (les mains portent la tenue de la scène)
    tenues = []
    for r, f, (nom, age, prefixe) in persos:
        t = r if r in TENUES and not r.endswith('-mains') else (tenue_de_scene(prefixe, p['scene']) or base(r, TENUES))
        quoi = TENUES[t]['quoi'] if t in TENUES else ''
        if not quoi: avertir(f"{p['id']} : pas de tenue en mots pour « {r} » (tableau des tenues du § 3)")
        silh = ' ; '.join(x for x in (PERSOS[nom]['ages'].get(prefixe), PERSOS[nom]['silhouette']) if x)
        tenues.append(f"- {nom}{f' at {age}' if age else ''}" + (f" ({silh})" if silh else '') + f": {quoi}" +
                      (" — only the hands are seen; their sleeves are those of this costume" if r.endswith('-mains') else ''))
    # un personnage nommé dans le plan (ses mains, son dos…) sans image de référence : sa tenue de la scène, en mots
    bouts_plan = [x for x in re.split(r'[;.]', ' ; '.join([p.get('image', ''), p.get('action', '')])) if not re.search(r'hors (?:du )?(?:champ|cadre)', x)]
    deja = {q[0] for _, _, q in persos}
    sans_ref = []   # nommés dans le plan, sans image de référence
    for nom in PERSOS:
        if nom in deja or not any(re.search(r'\b' + re.escape(nom) + r'\b', x) for x in bouts_plan): continue
        sans_ref.append(nom)
        t_ = next((k for k, v in TENUES.items() if v['nom'] == nom and p['scene'] in scenes_de(v['scenes']) and not k.endswith('-mains')), None)
        if t_: tenues.append(f"- {nom} (no reference image in this shot; only what the framing shows): {TENUES[t_]['quoi']}")
    # les références, 5 au plus
    choix = [(r, f, 'perso', q) for r, f, q in persos[:4]]
    if len(persos) > 4:   # image.py prend 5 références au plus : les personnes au-delà de la 3e passent sur une planche
        choix = [(r, f, 'perso', q) for r, f, q in persos[:3]]
        choix.append(('planche', planche(p['id'], [f for _, f, _ in persos[3:]]), 'planche', [q for _, _, q in persos[3:]]))
    lieu_ref = [(vue_ref, resoudre(vue_ref, vue_ref), 'lieu', None)] if vue_ref and resoudre(vue_ref, vue_ref) else []
    objs = [(r, f, 'objet', None) for r, f in objets if f] + [(r, f, 'figurants', None) for r, f in figur if f]
    visages = []
    if serre:
        for r, f, (nom, age, prefixe) in persos[:2]:
            if r.endswith('-mains'): continue
            v = visage(nom, prefixe)
            if v and v != f: visages.append((r, v, 'visage', (nom, age, prefixe)))
    for groupe in ((objs, lieu_ref, visages) if serre else (lieu_ref, objs, visages)):
        for x in groupe:
            if len(choix) < 5 and x[1] not in [y[1] for y in choix]: choix.append(x)
    if lieu_ref and lieu_ref[0] not in choix: avertir(f"{p['id']} : la vue du lieu n'a pas de place (5 références) ; le lieu passe en mots")
    legende = []
    for i, (r, f, genre, q) in enumerate(choix, 1):
        if genre == 'lieu': legende.append(f"reference {i} = the place along this camera axis: keep its architecture, materials, colours "
                                            f"and light; the framing is the one this text gives, often only a part of that view")
        elif genre == 'perso': legende.append(f"reference {i} = {q[0]}{f' at {q[1]}' if q[1] else ''}" + (", the hands only" if r.endswith('-mains') else ", exact face and build"))
        elif genre == 'visage': legende.append(f"reference {i} = the exact face of {q[0]}")
        elif genre == 'planche': legende.append(f"reference {i} = a sheet of {len(q)} people side by side, from left to right: "
                                               + ', '.join(f"{x[0]}{f' at {x[1]}' if x[1] else ''}" for x in q)
                                               + "; exact face, skin tone, hair and build of each (the sheet is not a scene)")
        elif genre == 'figurants': legende.append(f"reference {i} = the extras « {r} »")
        else: legende.append(f"reference {i} = the real prop « {r} »: keep its look (shape, colour, material, size); its state at this "
                             f"instant (whole, open, torn, full…) is the one the text gives")
    cadre = re.split(r'[Aa]rrivée\s*[:,]', p.get('cadre', ''))[0].strip().rstrip(';').strip()   # l'arrivée a son propre prompt
    gaze = regard(cadre)
    parle = p['type'].startswith('HeyGen')
    if parle and not gaze: avertir(f"{p['id']} : plan parlé sans regard écrit dans le Cadre")
    action = re.split(r'[Aa]rrivée\s*[:,]', p.get('action', ''))[0].strip().rstrip(';').strip()
    action = re.sub(r'^[Dd]épart\s*,\s*', '', action)
    axe_mots = LIEUX[lieu]['axes'].get(axe, '') if lieu else ''
    en_mots = objets_en_mots(p.get('objets', ''), p['scene']) + [f"« {r} » = {FIGURANTS[r]}" for r, _ in figur if r in FIGURANTS]
    for r in sans: avertir(f"{p['id']} : « {r} » n'a ni image ni description")
    tout = ' '.join([p.get('image', ''), p.get('action', ''), p.get('objets', ''), cadre] + p['refs'] +
                    [OBJETS[base(o, OBJETS)]['quoi'] for o in re.findall(r'`([\w-]+)`', p.get('objets', '')) if base(o, OBJETS)])
    papiers = bool(MOTS_PAPIER.search(tout))
    mains_sujet = any(r.endswith('-mains') for r in p['refs']) or (p['cadrage'].lower().startswith(('insert', 'très gros plan'))
                                                                    and MOTS_MAINS.search(p.get('image', '') + p.get('action', '')))
    cote = sorted(set(re.findall(r"[^;.,]*\bmain (?:gauche|droite)[^;.,]*", ' ; '.join([p.get('image', ''), action, cadre]))))
    gens = {}
    for r, f_, (nom, age, prefixe) in persos:
        if not r.endswith('-mains'): gens[nom] = (age, hauteur(nom, prefixe))
    for nom in sans_ref: gens.setdefault(nom, (PERSOS[nom]['age'], hauteur(nom, '')))
    mains_de = sorted({q[0] for r, _, q in persos if r.endswith('-mains')} - set(gens))
    foule = bool(figur) or bool(MOTS_FOULE.search(p.get('image', '')))
    if gens:
        noms = ', '.join(gens) + (f", and the hands of {', '.join(mains_de)}" if mains_de else '')
        compte = (GENS_FOULE if foule else GENS).format(n=len(gens) + len(mains_de), noms=noms)
    elif mains_de:
        compte = f"PEOPLE IN THE FRAME: only the hands of {', '.join(mains_de)}" + ('' if foule else '; nobody else is in the frame') + '.'
    else:
        compte = ''
    tailles = ''
    if len(gens) >= 2:
        for nom, (age, h) in gens.items():
            if not h: avertir(f"{p['id']} : pas de taille pour {nom} (ligne Silhouette du § 3)")
        connues = [(nom, age, h) for nom, (age, h) in gens.items() if h]
        if len(connues) >= 2:
            tailles = ("RELATIVE HEIGHTS (keep them exactly, the same as in every other shot): " +
                       ' ; '.join(f"{n}{f' ({a_} years old)' if a_ else ''} {h}" for n, a_, h in connues) +
                       ". Standing side by side, each head is at the height these sizes give: a child of 1,20 m reaches an adult "
                       "woman's chest, not her shoulder.")
    avant = AVANT_PLAN.get(p['id'])
    pluie = parle and re.search(r'\brain|storm|drizzle', lumiere, re.I)
    prompt = '\n'.join(x for x in [
        f"SHOT {p['id']}: {p['cadrage']}" + (f", camera axis {axe}" if axe else '') + '. ' + cadrage_en_mots(p['cadrage']),
        f"THE SCENE, who stands where: {scene_ou(p['scene'])}" if scene_ou(p['scene']) else '',
        f"THE SHOT BEFORE ({avant['id']}), for continuity only: {avant.get('image', '')} Keep the same places, sides, costumes and "
        f"states of objects, unless this shot changes them; do NOT add its people or objects to this image unless WHAT WE SEE names "
        f"them." if avant else '',
        f"WHAT WE SEE: {p.get('image', '')}",
        f"FRAMING: {cadre} {BANDE}",
        f"GAZE: {gaze}. Never into the lens." if gaze else ("GAZE: the eyes look clearly beside the camera, a hand's width off the lens, at "
                                                       "the person spoken to or listened to; never into the lens."),
        f"EMOTION: {p.get('émotion', '')}",
        f"THE ACTION: {action}",
        AVANT,
        (TENUE + '\n' + '\n'.join(tenues)) if tenues else '',
        f"OBJECTS AND EXTRAS: {p.get('objets', '')}" + (' — ' + ' ; '.join(en_mots) if en_mots else ''),
        f"CAMERA AXIS {axe}: {axe_mots}" + (f" Who stands where: {LIEUX[lieu]['ou']}" if LIEUX.get(lieu, {}).get('ou') else '') if axe_mots else '',
        PRES if lieu_ref else '',
        ("REFERENCES: " + '; '.join(legende) + '.') if legende else '',
        PARLE if parle else '',
        PLUIE_PARLE if pluie else '',
        MAINS if (persos or sans_ref or MOTS_MAINS.search(tout)) else '',
        MAINS_SUJET if mains_sujet else '',
        ("LEFT AND RIGHT HANDS IN THIS SHOT (the character's own left and right): " + ' ; '.join(x.strip() for x in cote) + '.') if cote else '',
        tailles,
        compte,
        CORPS if gens else '',
        VISAGES if gens and not p['cadrage'].lower().startswith('insert') else '',
        PAPIERS if papiers else '',
        objets_reels(tout),
        LIEU_REEL if lieu else '',
        CASSE if p['type'].startswith('Kling') else '',
        (f"Light: {lumiere} The shadows fall away from this light; windows, mirrors and glass reflect only what is in the place."
         if lumiere else '')] if x)
    if not lumiere and lieu: avertir(f"{p['id']} : pas de phrase de lumière `{lum}` au § 2 `{lieu}`")
    sortie = f"images/{p['id']}{'-depart' if 'arrivée' in p['type'] else ''}.png"
    return {'id': p['id'], 'sortie': sortie, 'prompt': prompt, 'refs': [f for _, f, _, _ in choix]}


def arrivee(p):
    act = p.get('action', '')
    fin = re.split(r'[Aa]rrivée\s*[:,]', act)
    fin = fin[1].strip() if len(fin) > 1 else f"the action has just ended, at its last instant: {act}"
    cadre = re.split(r'[Aa]rrivée\s*[:,]', p.get('cadre', ''))
    if len(cadre) > 1: fin += f" Framing and gaze at the end: {cadre[1].strip()}"
    return {'id': p['id'] + '-arrivee', 'sortie': f"images/{p['id']}-arrivee.png", 'refs': [f"images/{p['id']}-depart.png"],
            'prompt': ("This is an EDIT of the single reference image. Keep the image IDENTICAL: the same people, faces, costumes, place, light, "
                       f"camera and framing. Change ONLY what the end of the action changes, and make that change clearly visible: {fin} "
                       f"Nobody looks into the lens unless written. {BANDE}\n{MAINS}" +
                       (f"\n{PAPIERS}" if MOTS_PAPIER.search(' '.join([p.get('image', ''), act, p.get('objets', '')] + p['refs'])) else ''))}


if __name__ == '__main__':
    alertes = []
    D, A_ = [], []
    voulus = set(a.voir or a.plans or [])
    precedent = None
    for p in plans():
        _, l, _, lm = vue_du_lieu(p['refs'], '')
        if l and lm: LUM_SCENE.setdefault((p['scene'], l), lm)
        if (precedent and precedent['scene'] == p['scene'] and not precedent['type'].startswith(SANS_IMAGE_TYPES)
                and vue_du_lieu(precedent['refs'], precedent['axe'])[1] == vue_du_lieu(p['refs'], p['axe'])[1]):   # même scène, même lieu
            AVANT_PLAN[p['id']] = precedent
        precedent = p
    for p in plans():
        if voulus and p['id'] not in voulus: continue
        if p['type'].startswith(SANS_IMAGE_TYPES) or set(p['refs']) & set(CONF.get('sans_image', [])): continue
        d = construire(p, alertes.append); D.append(d)
        if 'arrivée' in p['type']: A_.append(arrivee(p))
    if a.voir is not None:
        for x in D + A_: print(f"===== {x['id']}  refs : {x['refs']}\n{x['prompt']}\n")
        sys.exit()
    print('Contrôle :' if alertes else 'Contrôle : rien à signaler.'); [print(' -', x) for x in alertes]
    if a.candidats > 1:   # un plan à refaire : plusieurs candidats à côté, jamais par-dessus l'image en place
        D = [dict(d, id=d['id'] + s_, sortie=f"images/_retouches/{Path(d['sortie']).stem}{s_}.png")
             for d in D for s_ in [''] + [f'-{l}' for l in 'bcdefgh'][:a.candidats - 1]]
    out = Path(a.sortie) if a.sortie else R / 'images/lots'; out.mkdir(parents=True, exist_ok=True)
    for n, im in (('departs', D), ('arrivees', A_)):
        (out / f'{n}.json').write_text(json.dumps({'commun': COMMUN, 'images': im}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"départs {len(D)} · arrivées {len(A_)} → {out}")
