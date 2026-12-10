# Étape 5. Les images de chaque plan

On livre l'image de départ de chaque plan, hook compris, et l'image d'arrivée quand le geste l'exige. Tout est à 0 $ : c'est ici qu'on prend le temps, parce qu'un défaut d'image se paie ensuite en vidéo.

## Une image par plan du scénario enrichi

Les plans sont écrits et validés à l'étape 3 (`decoupage/scenario-enrichi.md`) : une image par plan, hook compris, dans l'ordre du film. Tu n'ajoutes ni ne retires de plan en silence : un plan qui change s'écrit d'abord dans le scénario enrichi, et tu le dis.

## Écrire les prompts : `plans.py`

**Toujours** : les prompts sortent de `plans.py`, jamais d'un script écrit pour l'ad. Soccer Star (10/12/2026) : 70 images sur 288 à retoucher, et neuf défauts sur dix venaient d'un prompt trop pauvre, pas du modèle. Charles : « on ne peut pas passer autant de temps à relire et modifier les images ».

```bash
python3 $S/plans.py --voir P07-06     # le prompt d'un plan, sans rien écrire
python3 $S/plans.py                   # tous les plans → images/lots/departs.json et arrivees.json
```

Chaque prompt reçoit, en plus du plan (image, cadre, émotion, action, objets) :
- **la tenue de chacun en mots**, tirée du tableau des tenues du § 3 : elle prime sur l'image de référence (une référence de mains en pull ne met pas de pull sur un polo) ; les détails (numéro, brassard, badge, ruban) restent visibles dès que la partie du corps est dans le cadre ;
- **le regard de chacun**, tiré du champ Cadre ; personne ne regarde l'objectif si ce n'est pas écrit ;
- **l'instant d'avant l'action** : rien de ce que l'action amène n'est déjà là. Une image qui doit montrer l'avant et l'après passe en départ + arrivée ;
- **l'axe en mots** (§ 2) et « qui est où » : en plan serré, ce qui est entre la caméra et la personne reste hors champ, jamais derrière elle ;
- **chaque objet et chaque figurant en mots**, avec son état dans la scène, même quand son image n'a pas de place ;
- **les mains, en vigilance renforcée** : cinq doigts, chaque main au bout du bon bras, la gauche et la droite situées dans l'image (face caméra, de dos, ou vues par leur propriétaire), une prise réelle ; « les mains sont le sujet » pour un insert sur des mains ; la main gauche ou droite que le plan nomme ;
- **chaque feuille tournée vers celui qui s'en sert** : un cahier, une page, un dessin qu'un personnage lit, écrit ou dessine lui fait face, même posé devant lui (vu de la caméra, il est alors la tête en bas, et c'est juste) ; une feuille que personne n'utilise, ou montrée à la caméra (affiche, photo tendue, badge porté), est à l'endroit pour le spectateur. Charles, 10/12/2026 : « il devrait être orienté vers la petite fille car c'est elle qui dessine ». Le scénario dit à qui est la feuille ;
- **les tailles relatives** (ligne Silhouette du § 3) dès que deux personnes sont dans le plan : une enfant de 1,20 m arrive à la poitrine de sa mère, pas à son épaule ;
- **les personnes à l'image, comptées** : « exactement 2 : Rosa, Lucinda, chacune une fois », et le reste du cadre montre le lieu ; dans une foule, les figurants décrits, chacun avec son visage ;
- **les corps, les visages et le lieu, en vigilance** : deux bras, deux jambes, le poids posé (les pieds au sol, l'assise sur la chaise) ; chaque visage celui de sa référence, les deux yeux dans la même direction ; une seule perspective, les verticales droites, chaque meuble entier et posé au sol ; les ombres qui suivent la lumière ; chaque vêtement construit comme un vrai (col, boutons alignés, coutures) ;
- **les objets réels construits comme en vrai, à leur vraie taille** : un téléphone vu de dos montre ses objectifs, dans la couleur de sa référence (Charles, 10/12/2026 : « montre-le de dos, avec les objectifs appareil photo », 9 images refusées) ; une portière tient à la voiture par ses charnières, à son bord avant ; un but mesure 7,32 × 2,44 m, et un gardien en extension en couvre un tiers ;
- **l'image est verticale** : une chose large (un stade, un terrain, une tribune, un but, une voiture) garde sa vraie largeur et sort par les bords ; on n'en voit qu'une partie, jamais le tout resserré pour tenir dans le cadre (Charles, 10/12/2026 : « on peut pas faire apparaître tout le terrain sur une photo verticale, il faut tronquer les côtés ») ;
- **la taille de plan définie en anglais** (« a medium close-up: from the top of the head to the middle of the chest »), la mise en place de la scène (« Qui, où »), et le plan d'avant dans le même lieu, pour les raccords ;
- **les références dans cet ordre** : les personnes (4 au plus ; à 5 personnes ou plus, la 4e référence est une planche des personnes restantes, côte à côte, pour que chacune ait sa référence) ; puis la vue du lieu en plan large ou moyen, ou les objets en plan serré ; puis, en plan serré, le visage validé de chacun, au bon âge. 5 au plus. La vue du lieu donne son apparence (architecture, matières, couleurs, lumière), pas le cadrage : le texte du plan le donne ;
- **chacun garde la peau, les cheveux et la carrure de sa référence** : une retouche qui garde un mauvais visage le garde à chaque nouvelle retouche ; vérifie chaque personne contre sa référence avant la première retouche (Charles, 10/12/2026 : Dolores « blanche », « incohérente avec les autres », Caroline « trop grosse »).

**Le modèle reçoit le prompt entier, mot pour mot**, et vérifie l'image avant de l'enregistrer : les personnes, les corps, les objets, le lieu, les papiers, le cadre. Il la refait jusqu'à trois fois si un point manque (`image.py`, pour les deux moteurs). Un prompt long n'est pas un défaut : chaque ligne y empêche une erreur qu'on a vue.

**Avant de générer**, lis le « Contrôle » que `plans.py` affiche : un plan parlé sans regard écrit, un lieu sans phrase de lumière, une tenue sans description. Corrige le scénario enrichi, pas le prompt. Relis aussi la tenue et les objets de chaque plan à refaire contre leurs références validées : si le texte et l'image validée diffèrent, c'est le texte qui s'aligne sur ce que l'utilisateur a validé (10/12/2026 : le tableau disait « chemise blanche », la référence et toute la scène montraient un tee-shirt ; le juge a imposé la chemise, et le raccord cassait). Les choix propres à l'ad (alias de références, écrans, ce qui n'a pas d'image) vont dans `images/plans.json` (voir l'en-tête du script).

**Une scène d'essai d'abord** : la plus difficile (contrechamps, départ + arrivée, un visage qui parle). Le juge la relit, puis tu lances tout le reste (`image.py images/lots/departs.json`, puis les arrivées).

**20 images à la fois**, avec le moteur choisi pour l'ad (GPT ou Antigravity, `projet.py images`) : dès qu'une finit, la suivante part, et chacune s'affiche dès qu'elle est faite. Le juge les relit dès qu'un lot est fini. Un quota épuisé arrête les envois à ce moteur : relance le même lot à son retour, ou avec l'autre moteur (`--moteur`) ; les images faites sont sautées.

## Fabriquer les images

- **9:16**, l'essentiel dans la zone du 4:5 (les 285 px du haut et du bas tombent à la coupe), et la **bande des sous-titres libre** : de 51 à 66 % de la hauteur en partant du haut, les deux formats confondus. Ce qui compte tient donc entre 16 et 50 %, ou entre 67 et 84 %.
- **L'image d'arrivée est une retouche de l'image de départ**, seule en entrée (`plans.py` l'écrit ainsi). Demandée comme une image neuve, elle revient recadrée. Elle se fait avec le même moteur que le départ : Antigravity rend des images plus petites (756 × 1344) que GPT (1088 × 1920), et un départ et une arrivée de tailles différentes ne s'enchaînent pas dans Kling.
- Plusieurs plans dans le même axe : retouche de l'image validée de cet axe, pour garder le décor. Un plan se cherche d'abord dans un recadrage d'une image validée.
- **Un visage qui parlera** : de face ou de trois quarts, assez grand, la bouche fermée ou à peine ouverte, l'expression de la scène (HeyGen la garde), rien devant la bouche, les mains loin du visage ou hors champ, le regard vers celui à qui il parle, juste à côté de l'objectif.
- À éviter dès l'image, parce que la vidéo le casse : une main refermée sur de petits objets, deux mains qui se tiennent, un volant en gros plan, un personnage minuscule, un outil qui touche le visage, un texte à lire sur un objet qui bouge.

## La relecture : GPT juge

**Toujours** : chaque image passe devant le juge GPT, et son verdict décide. Tu ne re-juges pas : pas de retouche de ton propre chef sur une image qu'il valide, pas de veto sur une correction qu'il demande. Charles, 10/12/2026 : « la relecture des images sera dorénavant faite par gpt ».

```bash
python3 $S/juger_images.py images/lots/departs.json --corriger --placer    # juge, corrige (1 tour, 3 candidats), met en place
python3 $S/juger_images.py images/lots/arrivees.json --corriger --placer
```

1. **Le juge reçoit** l'image, ses références, la demande qui l'a faite (et le prompt du plan pour une retouche), l'image du plan d'avant pour les raccords, les mots de l'utilisateur sur la version refusée (`--remarques` : il vérifie d'abord ce point, et ne rouvre pas ce que l'utilisateur a déjà vu et accepté), et ses critères (dans le script, les mêmes que plus bas).
2. **Seul un défaut bloquant renvoie une image en correction** (Charles, 10/12/2026 : « il n'invalide pas une image pour des détails »). Chaque défaut porte le numéro de son critère bloquant ; le reste (quelques pourcents de cadrage, une main qui touche la bande des sous-titres, une larme peu lisible) va dans ses `details`, et l'image est « ok ». Le script l'impose : un défaut sans numéro devient un détail.
3. **`--corriger`** : la retouche qu'il écrit (ou l'image refaite depuis le plan quand la composition entière est fausse) part en 3 candidats à la fois (`--candidats 3`), par `image.py`, puis il les juge et garde le meilleur ; un tour (`--tours 1`). Trois candidats en parallèle coûtent la même attente qu'un seul ; des tours en série, non (10/12/2026 : 25 min pour une image refaite en série, « c un vrai problème »).
4. **Plusieurs candidats d'un plan** (`-b`, `-c`) : il juge chacun et choisit le meilleur ; les autres vont dans `rebuts/`.
5. **Ce qu'il n'a pas validé** après le tour part quand même sur la page, avec sa note, et tu le signales à l'utilisateur.
6. **Un défaut qui revient** sur plusieurs plans se corrige à la source (le scénario enrichi, `plans.py` ou une référence), puis ces plans se refont ensemble. Plus d'une image sur dix à corriger : arrête-toi, cherche la cause, et dis-le à l'utilisateur.
7. **Un refus de l'utilisateur que le juge avait laissé passer** devient un critère de plus dans `juger_images.py` (`CRITERES`), et une règle de `plans.py` si le prompt en est la cause. Une image que le juge refuse et que l'utilisateur valide est un détail de plus dans « ce qui ne bloque pas ».

**Refaire un plan refusé par l'utilisateur** : corrige d'abord sa cause dans le scénario enrichi, puis trois candidats d'un coup, jugés avec ses mots :

```bash
python3 $S/plans.py --plans P09-05 --candidats 3 --sortie images/lots/tour4    # P09-05, -b, -c dans images/_retouches/
python3 $S/image.py images/lots/tour4/departs.json --par 3
python3 $S/juger_images.py images/lots/tour4/departs.json --plans images/lots/tour4/departs.json \
        --remarques validations/<page>.reponses.json --corriger --placer
```

Le même objet raté deux fois (une portière qui flotte, un écrin pris pour un téléphone) : ne retouche plus, change le cadrage pour qu'il ne pose plus problème (la voiture vue de face, portières fermées). Charles, 10/12/2026 : « change completement l'image tu n'y arrive pas ».

Une retouche est une EDIT de l'image (« Keep the image IDENTICAL… Change ONLY this: … »). Elle sort dans `images/_retouches/`, puis prend sa place quand le juge la valide (`--placer`) ; l'ancienne va dans `images/archives/`, et le `.refs.json` de la nouvelle pointe vers elle.

## Les critères du juge

`juger_images.py` les donne au juge ; une ligne ajoutée ici s'ajoute aussi dans ses `CRITERES`. **Ce qui bloque** (un seul point suffit pour la correction) :


- [ ] Chaque main : cinq doigts, la bonne main au bout du bon bras (vérifiée par la géométrie, voir review.md).
- [ ] Le nombre de personnes est celui du plan : aucun double, aucun inconnu au fond, dans un miroir ou une vitre.
- [ ] Chaque corps : proportions justes, personne ne flotte, chaque assise et chaque pied portent leur poids ; l'échelle de chaque personne, objet et meuble est la même d'un plan à l'autre.
- [ ] Même visage, même âge, même tenue (manches, numéro, brassard, badge, ruban), mêmes bijoux d'un plan à l'autre de la scène.
- [ ] Chaque regard va où le plan le dit ; personne ne regarde l'objectif sans que ce soit écrit.
- [ ] L'image montre l'instant d'avant l'action, pas son résultat.
- [ ] Une seule perspective, les verticales droites, chaque meuble entier et posé au sol ; les ombres suivent la lumière.
- [ ] Le lieu suit son plan : mêmes meubles, mêmes murs derrière les mêmes personnes, même lumière ; en contrechamp, rien ne passe derrière quelqu'un qui était devant lui.
- [ ] Chaque feuille, cahier ou dessin fait face à celui qui s'en sert (vu de la caméra, il peut être la tête en bas) ; celle que personne n'utilise, ou montrée à la caméra, est à l'endroit pour le spectateur.
- [ ] Un téléphone vu de dos montre ses objectifs, dans sa couleur ; chaque objet est construit comme en vrai, à sa vraie taille (une portière accrochée, un but de 7,32 m).
- [ ] Une chose large (stade, terrain, but) sort par les bords de l'image verticale ; rien n'est resserré pour tenir en entier.
- [ ] Une enfant à côté d'un adulte a sa vraie taille (la même d'un plan à l'autre).
- [ ] Textes lus lettre à lettre en zoom ; aucun texte parasite.
- [ ] Aucun visage dans la bande des sous-titres ; l'essentiel tient dans le 4:5.
- [ ] Ça ne fait pas IA au premier regard : peau naturelle, visage de vraie personne, lumière qui vient du lieu.

**Ce qui ne bloque pas** (une phrase dans les détails, jamais une correction) : un cadrage décalé de quelques pourcents, une main ou un bras qui entre dans la bande des sous-titres, une personne effleurée par un bord, une larme ou un reflet peu lisible, le contact un peu confus de deux mains qui se tiennent (chacune avec ses cinq doigts), une expression un peu moins forte que demandé. Dans le doute, ce n'est pas bloquant.

**Toi, après le juge** : les images de suite, sans le son, racontent l'histoire ; celles du hook arrêtent le pouce, vues une seconde.

## Montrer

`valider_assets.py`, dans l'ordre du film, un groupe par scène : chaque image avec la vue de son lieu en incrustation, la phrase du plan en note, l'image d'arrivée juste après celle de départ. On ne refait que les invalidées, puis on remontre seulement celles-là, avec `avant` et `remarque`.
