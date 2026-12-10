# Étape 3. Le découpage : le scénario enrichi

Le texte est validé, mot pour mot. Avant le moindre visuel, on en fait un film écrit : chaque lieu, chaque personnage, chaque scène, chaque plan, chaque émotion, précisés et cohérents. On livre **le scénario enrichi** (`decoupage/scenario-enrichi.md`). Toute la suite part de lui : la liste des références, les images, l'animatique, les prompts vidéo.

Tout est à 0 $. C'est un travail de réalisateur, et tu l'écris toi-même : il faut connaître les outils (un seul visage qui parle par plan, ce que la vidéo casse). Codex et un lecteur à froid le relisent.

## Ce qu'il contient

Il se lit dans l'ordre : les lieux, les personnages, les objets, puis le film scène par scène et plan par plan, puis le bilan.

**1. Les lieux.** Pour chacun :
- ce qu'il dit des gens qui y vivent : le pays, l'époque, le milieu, l'argent, l'usure ;
- son plan vu de haut : murs, portes, fenêtres, meubles ; les axes de caméra, nommés (A, B, C…), et ce qu'on voit au fond de chacun ;
- chaque moment où l'on y revient (l'heure, la saison, le temps qu'il fait), avec **sa phrase de lumière** : la source, sa couleur, ce qu'elle éclaire, ce qui reste sombre. Elle sera recopiée mot pour mot dans chaque prompt du lieu ;
- son ambiance sonore.

**2. Les personnages.** Pour chacun :
- l'âge, l'origine, la corpulence, l'allure, décrits par des traits (jamais « beau » ni « élégant ») ; ce que son corps et ses vêtements disent de lui ;
- **sa tenue dans chaque scène**, coiffure et objets portés compris (bague, montre, sac). Un changement a sa raison et sa scène ;
- **son arc d'émotion** : ce qu'il ressent en entrant dans chaque scène, ce qu'il ressent en sortant, et ce qui le fait basculer. C'est ce qui empêche un visage de jouer la même chose d'un bout à l'autre, ou de sauter d'une émotion à l'autre sans cause.

**3. Les objets et les écrans qui comptent** : leur état scène par scène (neuf, cassé, ouvert, rendu), qui les a, leur taille comparée à une main ; le contenu exact de chaque écran et de chaque document qu'on lit.

**4. Le film.** Les hooks retenus d'abord, chacun découpé comme une scène, puis les scènes dans l'ordre. Chaque scène s'ouvre sur son en-tête :
- le lieu, le moment et sa lumière ;
- qui est là, où sur le plan du lieu, dans quelle tenue ;
- ce que chacun sait en entrant, ce qu'il veut, ce qu'il ressent ; ce qui a changé à la fin de la scène ;
- le son : l'ambiance, la musique qui entre, monte ou se tait.

Puis ses plans, numérotés dans l'ordre du film (P01, P02…). Pour chacun :
- **le texte** : la phrase dite, mot pour mot, et qui la dit, ou « muet » ; la durée (les mots ÷ 2,6, plus les silences et les gestes) ;
- **l'image** : la taille de plan, l'axe sur le plan du lieu, ce qu'il y a au fond ;
- **qui est dans le cadre**, où, et vers quel bord de l'image il regarde ;
- **l'émotion de chacun**, précise et jouable (pas « triste » : « elle retient ses larmes pour ne pas inquiéter sa fille »), et sa cause : ce qu'il sait à cet instant, ce qu'il vient d'entendre ou de voir ;
- **l'action** : un geste qui commence et finit dans le plan ;
- **les objets** à l'image, et leur état ;
- **le son** : un bruitage, un silence, la musique ;
- **l'outil** : HeyGen si on y parle (un seul visage dans l'image), Kling sinon, ou le recadrage d'un autre plan ;
- **les références** qu'il demande : le lieu avec son axe et sa lumière, chaque personnage dans sa tenue, chaque objet dans son état.

## Le format, que `plans.py` lit à l'étape 5

**Toujours** ce format : les prompts des images en sortent tels quels (10/12/2026). Ce qui n'y est pas écrit manque au prompt. Les exemples montrent un niveau de précision, pas un contenu à reprendre.

**Un plan** (scènes `### S03 · titre`, plans `#### P03-05`, champs dans cet ordre) :

```
#### P03-05 · Kling (départ + arrivée) · 4 s · plan moyen · axe bureau-B
- **Texte** : muet
- **Image** : Marc assis à droite, devant l'écran ; Claire debout dans l'encadrement, à gauche ; au fond, la fenêtre et la pluie.
- **Cadre** : Marc entre 25 et 48 %, regard vers le bord gauche (Claire) ; Claire entre 20 et 50 %, regard vers Marc, bord droit.
- **Émotion** : Marc, surpris puis sur ses gardes : il ne l'attendait pas ce soir. Claire, calme et décidée : les relevés sont dans son sac.
- **Action** : départ, l'écran ouvert, sa main sur le capot ; arrivée, l'écran rabattu à moitié.
- **Objets** : `ordinateur-ouvert`, `sac-claire`.
- **Son** : la pluie sur la vitre ; la musique se tait.
- **Références** : `bureau-B-nuit`, `marc-costume`, `claire-manteau`, `ordinateur-ouvert`.
```

- L'en-tête : l'outil (`HeyGen`, `Kling`, `Kling (départ + arrivée)`, `Reprise Pss-nn`, `Image fixe`, `Écran`, `Carton`), la durée, la taille de plan, `axe <lieu>-<axe>`.
- **Le Cadre dit où regarde chaque visage** (« regard vers le bord gauche », « vers le bas »), toujours pour un plan parlé ; sinon le prompt dit « personne ne regarde l'objectif ».
- **L'Image dit quelle main tient quoi** (« l'écrin dans sa main gauche ») et, pour une feuille, un cahier, un dessin ou une photo, à qui il est, qui le tient, le lit ou y dessine (il lui fait face), et si on doit en voir le contenu.
- **Une chose plus large que l'image verticale** (un stade, un terrain, une tribune, un but, une voiture de profil) : l'Image dit la partie qu'on en voit (« la moitié droite du but, coupée par le bord gauche »), jamais le tout.
- **L'Image décrit l'instant de départ.** Quand l'avant et l'après comptent tous les deux (quelqu'un entre, tombe, saigne, une porte s'ouvre), c'est un plan départ + arrivée, et l'Action dit « départ, … ; arrivée, … ».
- Les références : `<lieu>-<axe>-<lumière>`, `<perso><âge>-<tenue>` (`<perso><âge>-mains` pour des mains seules), `<objet>-<état>`.

**Un lieu** (``### 2.1 `bureau` : …``) : son plan vu de haut ; ses axes, un par ligne (`- **A** : depuis la porte (sud) vers le nord : le bureau, la fenêtre au fond.`) ; `- **Qui est où** : …` ; ses lumières, une par ligne (`` - `nuit` (S03, S07) : « Night, a single desk lamp… » ``), en anglais, mot pour mot.

**Un personnage** (`### Claire (34 ans)`) : `- **Traits** : …` ; `- **Silhouette** : 1,68 m, mince, …` (toujours avec la taille : le prompt s'en sert pour les tailles relatives) ; une ligne par âge s'il en change (`` - **À 16 ans** (`claire16`) : … ``) ; le tableau des tenues, en mots, avec les scènes :

```
| Tenue | Quoi | Scènes |
|---|---|---|
| `claire-manteau` | manteau camel long, pull noir à col roulé, jean brut, bottines noires | S03, S05 à S07 |
```

**Les figurants** (`### Les figurants`) et **les objets** (`## 4.`) : un tableau ``| `id` | description | … |`` ; pour un objet, ses états reliés par → avec leur scène (« fermé (S03) → ouvert, vide (S05) »).

**5. Le bilan**, à la fin :
- la durée totale, comparée à la cible ;
- **la liste des références** que les plans demandent : chaque personnage × chaque tenue × chaque âge ; chaque lieu × chaque axe × chaque lumière ; chaque objet × chaque état ; chaque écran ; chaque voix, les musiques, les ambiances, les bruitages. L'étape 4 fabrique cette liste, rien de plus, rien de moins ;
- le compte des plans : combien en HeyGen, combien en Kling, leurs secondes, et le coût estimé de la vidéo, plus 25 % de reprises.

## Imaginer les plans

Le découpage ne recopie pas les phrases en plans : il cherche ce que l'image raconte en plus. Pour chaque scène, demande-toi :
- **quelle image on garderait** si on n'en gardait qu'une. Elle doit exister, et frapper ;
- **comment on entre dans le lieu** : un plan qui le pose, ou directement au cœur de l'action ;
- **ce qui se dit sans mots** : une main, un objet, un écran, un détail du décor qui en dit plus qu'une réplique ;
- **qui réagit** : chaque réaction a son plan, muet, sur le visage de celui qui écoute ;
- **où l'on respire** : un silence après le coup, un plan vide, un regard qui dure.

Ces questions servent à chercher, pas à remplir : une scène n'a pas besoin de tous ces plans. Aucun temps mort : une phrase longue reçoit plusieurs plans. Varie les tailles de plan. Une réplique se joue sur le visage qui la dit. Le test : lu sans les répliques, plan après plan, le découpage raconte déjà l'histoire.

## Le déroulé

1. **Lis tout ce qui est validé** : `textes/final.md`, la fiche, le fichier du format, le registre de cohérence des textes (`textes/coherence.md`) et, dans un drama, la bible (`textes/bible.md`). Les âges, les heures, les lieux, qui sait quoi y sont déjà : le découpage les reprend, il ne les réinvente pas.
2. **Écris dans l'ordre** (`decoupage/v1.md`) : les lieux, les personnages, les objets, puis les scènes et leurs plans, puis le bilan. Au-delà de 3 min, découpe acte par acte, les lieux, les personnages et les objets restant en tête, communs à tous.
3. **Fidèle au texte validé** : chaque mot dit est dans un plan, dans l'ordre, sans en changer un. Les plans muets montrent ; ils n'ajoutent à l'histoire ni événement ni information. Si un plan demande de toucher au texte, demande-le à l'utilisateur.
4. **La cohérence, jusqu'à zéro** (plus bas).
5. `python3 $S/projet.py review decoupage "…"`, puis montre.

## La cohérence, jusqu'à zéro

La même boucle que pour le texte ([2-textes.md](2-textes.md), « La cohérence »), avec son registre (`decoupage/registre.md`) et ses fichiers par tour : `decoupage/v2.md` → `validations/decoupage-v2.md` (les lectures et le tri) → `decoupage/v3.md`.

**Ce que le registre suit**, plan par plan :
- **L'espace** : chacun est là où le plan du lieu le met, et n'en bouge que par un geste montré. Les regards se répondent : si elle regarde vers la gauche de l'image, il regarde vers la droite. Entre deux personnes qui se parlent, la caméra reste du même côté de la ligne qui les relie.
- **Le temps et la lumière** : chaque scène a son moment, et la lumière le suit. Le temps passé entre deux scènes se voit (une tenue, une lumière, une saison).
- **Les tenues et ce qu'on porte** : les mêmes dans toute une scène ; chaque changement a sa raison.
- **Les objets** : leur état suit l'histoire (cassé reste cassé, ce qui est rendu n'est plus là).
- **Les émotions** : chacune vient de ce que le personnage sait à ce plan. Elle monte, bascule ou retombe avec une cause. Personne ne réagit à ce qu'il n'a pas encore appris. Deux plans voisins ne se contredisent pas sans raison.
- **La fidélité au texte** : chaque mot, dans l'ordre ; aucun événement ajouté.
- **Ce que les outils permettent** : un seul visage par plan parlé, assez grand pour HeyGen ; aucun geste que la vidéo casse ([5-images.md](5-images.md), « À éviter dès l'image »).

**Trois lectures séparées**
- **La tienne**, scène par scène, contre le registre.
- **Celle de Codex**, deux passes : `python3 $S/relire.py decoupage/consigne-coherence.md validations/codex-decoupage-v2 --texte textes/final.md decoupage/v2.md`. La consigne donne les familles ci-dessus, sans exemple tiré de cette ad, et demande pour chaque incohérence le plan et la phrase exacts. Ne lui donne ni ton registre, ni ce que tu as trouvé.
- **Un lecteur à froid neuf**, le découpage collé dans son message, sans chemin de fichier. D'abord les plans sans les répliques (l'image, l'action, l'émotion) : il raconte l'histoire. Puis le découpage entier : où il ne voit pas le plan, où une émotion le surprend, où il se perd dans l'espace ou dans le temps.

**Le tri et la correction** : chaque signalement vérifié, puis retenu, écarté (avec la preuve) ou hors cohérence. Tu corriges les points retenus, et rien d'autre ne bouge. Puis les trois lectures repassent sur le découpage entier, avec un lecteur à froid neuf : une correction en casse souvent une autre. La boucle s'arrête quand un tour complet ne retient plus rien. Note chaque tour : `projet.py review decoupage "cohérence v2 → v3 : 5 retenues, 5 corrigées"`.

## Les critères de la review

- [ ] Chaque mot du texte validé est dans un plan, dans l'ordre, inchangé ; aucun événement ajouté.
- [ ] Chaque lieu a son plan vu de haut, ses axes, et une phrase de lumière par moment.
- [ ] Chaque personnage a sa tenue dans chaque scène, et son arc d'émotion.
- [ ] Chaque plan dit le texte, la durée, l'image, qui et où, l'émotion de chacun et sa cause, l'action, le son, l'outil, les références.
- [ ] Zéro incohérence : un tour complet n'a rien trouvé (l'espace, le temps et la lumière, les tenues, les objets, les émotions, la fidélité, les outils).
- [ ] Lu sans les répliques, le lecteur à froid raconte l'histoire.
- [ ] Chaque scène a son image forte ; aucun temps mort ; les tailles de plan varient ; chaque réaction a son plan muet.
- [ ] La durée totale tient dans la cible, à 5 % près.
- [ ] La liste des références est complète : chaque plan trouve les siennes.

## Montrer

Le scénario enrichi, ouvert pour lui, dans l'ordre du film. Une ligne dessous : le nombre de scènes et de plans, la durée, ce que l'étape 4 fabriquera (lieux et axes, tenues, objets), les tours de cohérence et ce qu'ils ont corrigé, le coût estimé de la vidéo.

Il valide avec ses mots (`projet.py valider decoupage "…"`), ou dit ce qui ne va pas : tu corriges, la cohérence repasse, et tu lui remontres les plans qui ont changé.

Une fois validé, la dernière version devient **`decoupage/scenario-enrichi.md`**, et elle fait foi pour toute la suite. Aucun visuel ne se génère avant : `image.py` refuse. Un plan qui change plus tard (à l'animatique, au montage) s'écrit d'abord ici, puis ce qu'il touche se refait.
