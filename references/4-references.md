# Étape 4. Les références, les voix, la musique

Tout ce qui revient à l'écran ou à l'oreille a sa référence validée avant le premier plan. C'est ce qui tient la cohérence de toute l'ad. Tout part du scénario enrichi validé (`decoupage/scenario-enrichi.md`, [3-decoupage.md](3-decoupage.md)) : on ne fabrique que ce que ses plans demandent.

## Le déroulé

1. **La liste** : celle du bilan du scénario enrichi, recopiée telle quelle :
   - chaque personnage × chaque tenue × chaque âge ;
   - chaque lieu × chaque axe × chaque lumière ;
   - chaque objet × chaque état (neuf, cassé, ouvert), et chaque écran avec son contenu ;
   - chaque voix, les musiques, les ambiances et les bruitages qui comptent.
2. **Le style de l'ad**, choisi pour elle : la lumière, l'appareil, le grain, la palette. Joue là-dessus, deux ads ne se ressemblent pas.
3. **Les lieux** sont décrits dans le scénario enrichi : le plan vu de haut, les axes, la place de chacun scène par scène, ce qu'il y a derrière chaque personne, et **la phrase de lumière** de chaque moment, recopiée mot pour mot dans chaque prompt du lieu. Les tenues, les âges et l'état des objets aussi : ne les réinvente pas dans un prompt.
4. **Phase 1 : les visages et les autres assets**, en même temps, tous par le moteur choisi (GPT ou Antigravity) :
   - les visages, plusieurs par personnage (« Les visages ») ;
   - les lieux, les objets et les écrans, sans personnage ; la musique, les ambiances et les bruitages ;
   - les voix, dès que les visages sont validés : la page des voix montre le visage choisi.
5. **Phase 2 : les personnages dans leurs tenues**, seulement quand les visages et les lieux sont validés, chacun depuis son visage et, s'il est dans un décor, depuis ce lieu (« Les personnages »).

Chaque phase passe par la boucle de validation (plus bas) : les pages s'ouvrent dans le navigateur, l'utilisateur envoie, tu refais avec le moteur choisi ce qu'il a refusé, puis tu rouvres la page avec seulement ce qui a changé. Jusqu'à ce que tout soit validé.

**Valider** : les visages et les voix se choisissent ; tout le reste est validé d'avance, et l'utilisateur n'invalide que ce qui ne va pas.

## Les images de référence

`image.py` prend un lot en JSON et lance plusieurs images à la fois (0 $, 1 à 4 min chacune).

**L'ordre du prompt**, en anglais : l'identité, la tenue, la scène, la composition, la photo (appareil, objectif, lumière, grain), « a real photo, not an advertisement, not CGI », puis « Avoid: … ».

**Tout décrire.** Une référence sert à des dizaines de plans : un détail qu'elle invente se recopie partout. Le prompt décrit chaque chose qui sera dans l'image, avec sa matière, sa couleur, sa taille et sa place, tirées du scénario enrichi :
- un lieu : le sol, les murs, le plafond, chaque meuble et sa place sur le plan du lieu, ce qui est posé sur chaque surface, chaque porte et chaque fenêtre, ce qu'on voit derrière ; la phrase de lumière ; une seule perspective, les verticales droites, chaque meuble entier et posé au sol ;
- une personne : ses traits, sa taille en mètres, sa corpulence, sa coiffure, chaque pièce de sa tenue (col, boutons, matière, couleur), ses accessoires, ses mains ;
- un objet : ses dimensions en centimètres, ses matières, comment il est construit en vrai (un téléphone vu de dos montre ses objectifs), son état.

`image.py` donne le prompt entier au modèle, mot pour mot, et lui fait vérifier l'image avant de l'enregistrer.

**De vraies gens**
- Décris une personne ordinaire par ses traits : le front, le nez, les dents, la corpulence, les cheveux. Bannis handsome, beautiful, chiseled, strong jaw, elegant, model, actor. C'est ce qui sépare un visage vrai d'un visage « IA ».
- N'insiste pas sur les imperfections : le générateur force et vieillit. Dis « natural skin with visible pores, not retouched, not over-textured ».
- Deux personnages d'une même ad diffèrent par plusieurs traits forts : âge, corpulence, cheveux, forme du visage, couleur de la tenue.

**Le visage tient par ses photos, pas par sa description**
- Le visage validé est la référence d'origine du personnage (« Les visages »). Tout part de lui : « the person in the first reference, keep the exact face and identity ».
- **Toujours depuis la référence d'origine.** Une retouche de retouche fait glisser le visage et perd la netteté.
- **Cinq références au plus par image.** Au-delà, l'outil en ignore sans le dire : assemble le visage et la tenue d'un personnage sur une même planche.

**Les lieux et les objets**
- Une image maîtresse par lieu et par lumière, sans personnage. Les autres axes en partent.
- L'état final d'un objet d'abord, les états d'avant ensuite, avec lui en référence. Sa taille s'écrit en centimètres et se compare à une main ou à un corps. Un animal aussi.
- Le vrai produit vient de ses vraies photos, avec un bloc de description fixe recopié dans chaque prompt.
- Décris ce qu'il y a (« a bare plaster wall from edge to edge »). Ce qu'on nomme pour l'interdire finit souvent dessiné.

## Les visages

Tout part d'eux : les tenues, les âges, les plans, et la voix qu'on choisit sur la photo. Un visage qui change plus tard oblige à tout refaire. L'utilisateur les choisit donc d'abord, parmi plusieurs.

1. **Quatre visages par personnage**, par le moteur choisi, depuis la même description, dans un même lot (`references/lots/visages.json`), écrits dans `references/visages/<id>-1.png` à `-4.png`. Le visage est la seule chose qui change :
   - un portrait de face, la tête et les épaules, le regard vers l'objectif, une expression naturelle ;
   - la lumière du jour, douce, sur un fond uni et neutre ; un haut simple et neutre ;
   - **l'ultra-réalisme d'abord** : une vraie photo, une personne ordinaire décrite par ses traits (« De vraies gens » plus haut), l'âge exact, l'origine, la corpulence.
2. `python3 $S/image.py references/lots/visages.json`, en arrière-plan.
3. **La review par le juge GPT, avant de montrer** (`juger_images.py`, son verdict décide), chaque visage à 100 % : les yeux, les dents, les oreilles, la peau, les cheveux, la symétrie. Puis un agent sans contexte : « est-ce que ça fait IA ? ». Un visage qui échoue se refait et n'est pas montré. Deux personnages se distinguent par plusieurs traits forts.
4. **La page des visages** (`validations/visages.json`, `valider_visages.py`) : il valide un visage par personnage, ou répond « Aucun ne convient » et dit ce qui ne va pas. Rien n'est validé d'avance. Marque ta préférence (`"preferee": true`) et dis en une ligne pourquoi (`note`).
5. **Le visage validé** est copié en `references/<id>-visage.png`. C'est la référence d'origine du personnage : tout ce qui le montre part de ce fichier.

## Les personnages

Phase 2 : seulement quand `suivi.py` dit « Phase 1 validée » (les visages, les lieux, les objets).

- **Chaque personnage × chaque tenue × chaque âge** que demande le scénario enrichi, plus un trois-quarts, chacun depuis son visage validé (`references/<id>-visage.png`) : « the person in the first reference, keep the exact face and identity ». Lot `references/lots/personnages.json`, sorties `references/personnages/<id>-<tenue>.png`.
- **Un personnage dans un décor** part aussi de ce lieu, dans sa version validée la plus récente : le visage en première référence, le lieu en deuxième (`"refs": ["references/<id>-visage.png", "references/lieux/<lieu>.png"]` : c'est ce qui permet à `suivi.py` de voir qu'un lieu a changé), et la phrase de lumière du lieu recopiée mot pour mot. Même mur, mêmes meubles, même lumière, même échelle.
- **Un lieu refait** (à n'importe quel tour, même après la phase 2) rend périmées les images de personnages faites depuis son ancienne version. `suivi.py` les liste : refais-les depuis la nouvelle, puis remontre-les. Pareil pour un visage rechoisi.
- **La review par le juge GPT** (`juger_images.py`) : le même visage partout, comparé au visage validé, en zoom ; le personnage posé dans le lieu tel qu'il est validé (le décor, la lumière, la taille) ; les mains, les proportions, la tenue qui va avec l'époque et le métier.
- **Leur page à eux** (`validations/personnages.json`, `valider_assets.py`), groupée par personnage, chaque image avec le visage validé en `reference`, et le lieu dit dans `note`. Tout est validé d'avance : il invalide ce qui ne va pas.

## Les voix

1. `eleven.py chercher --langue fr --pays fr-FR --genre female --age middle_aged` : le script ne garde que les **voix natives**.
2. **Trois candidates par personnage, sur sa vraie réplique**, sans balise. Deux personnages ont deux voix nettement distinctes. **Les voix choisies forment un ensemble** (Charles, 14/12/2026 : « toutes les voix choisies doivent être alignées en termes audio ») : même qualité d'enregistrement, même distance au micro, même pièce sèche, même brillance. Écarte l'écho, l'annonceur, la bande étroite, et la candidate qui sonne à part, même belle seule. La page des voix les fait toutes entendre au même niveau ; avant de la montrer, écoute à la suite une réplique de chaque personnage.
3. Le premier appel d'une voix neuve l'ajoute au compte : une requête à la fois pour chaque voix. Juge-les avec la photo du personnage et sa scène (`juge_audio.py`, questions neutres), vérifie les mots (`transcrire.py --script`), puis présente-les sur la page des voix.
4. Une fois la voix choisie, pose les **balises à la main**, sur les moments forts seulement : une émotion, un souffle, un mot appuyé. Trop de balises font deux voix différentes.

**Ce que font les balises en `eleven_v4`**
- Sûres : `[sighs]`, `[nervous]`, `[short pause]`, `[emphatic]`, `[laughing]` (collé aux mots), `[out of breath]`, `[fast-paced]`.
- À surveiller : `[softly]` et `[gently]` chuchotent (une phrase a perdu 13 dB) ; `[shaky]` rend la voix artificielle ; `[gasps]` surjoue ; `[dramatic]` et `[serious]` soufflent la voix.
- Un cri s'écrit : le mot en majuscules, « ! », une balise. Il se vérifie au niveau mesuré.
- **La ponctuation règle le ton plus que tout le reste.** « … » n'allonge pas une pause. Un mot en capitales peut être épelé.

**Le débit** : 2,5 à 2,7 mots par seconde. Une voix trop lente se reprend par les balises de débit, une stabilité vers 0,35, et des silences ramenés vers 0,30 s. Pas d'étirement.

**Une prise par scène**, avec le texte d'avant et d'après (`--avant`, `--apres`), même voix, mêmes réglages. Mesure chaque phrase : `mixer.py` affiche les écarts de niveau.

## La musique

Le choix d'abord : quel morceau rend cette ad unique ? Un genre inattendu, un seul instrument, presque rien, ou un vrai silence peuvent valoir mieux que la nappe émotive habituelle. ElevenLabs `music_v2_5`, instrumentale sous une voix (chantée si l'ad le veut et que personne ne parle : `--chante`), par **plan de composition** : chaque section a sa durée et son émotion, calées sur les moments de l'histoire. Les durées viennent des scènes du scénario enrichi (la somme de leurs plans), puis se recalent sur l'animatique : un morceau finit sur une coupe de scène, jamais quelques secondes dans la scène suivante.

1. Écris le prompt en anglais : le genre, l'humeur, les instruments, le tempo, la tonalité, l'époque, et, sous une voix, « instrumental only, leaves room for the voice ».
2. `eleven.py plan "…" 60 audio/plan.json` (gratuit). Relis le plan et ajuste les sections : `duration_ms`, `positive_styles`, `negative_styles` (3 à 120 s chacune).
3. `eleven.py musique audio/plan.json audio/musique.mp3`.

Ne nomme ni artiste, ni chanson, ni album, ni label : la requête est refusée. Le hook peut avoir son propre morceau, plus puissant. Sous les voix, la musique reste **très bas**.

## Les bruitages et les ambiances

Une ambiance de pièce par lieu, en boucle, et un vrai bruitage par événement qui compte (`eleven.py bruitage`). Le prompt dit l'action, la matière, le lieu, la distance : « heavy wooden door slammed in a small tiled hallway, close, realistic foley ». Écoute et mesure chaque son avant de le garder.

## Les critères de la review

- [ ] Chaque ligne de la liste du scénario enrichi a sa référence, et rien n'est fait en plus.
- [ ] Les visages : quatre par personnage, ultra-réalistes, revus un à un, et aucun qui « fait IA » n'est montré.
- [ ] Même visage dans toutes les tenues et tous les angles, comparé au visage validé.
- [ ] Personne ne ressemble à un acteur, un mannequin ou un visage généré (lecteur sans contexte : « est-ce que ça fait IA ? »).
- [ ] Mains, proportions, échelle des objets, textes lus en zoom.
- [ ] Chaque lieu correspond à sa description dans le scénario enrichi : son plan, son axe, sa lumière.
- [ ] Un personnage dans un décor : le lieu dans sa version validée, sa lumière, son échelle. Aucune image périmée (`suivi.py`).
- [ ] Chaque voix : native, l'âge du personnage, jamais lente, tous les mots justes, niveau régulier.
- [ ] Les voix choisies sonnent ensemble : même qualité, même distance, même pièce ; aucune ne sonne enregistrée ailleurs.
- [ ] La musique : propre à cette ad, sans paroles sous une voix, chaque section calée sur sa scène.

## La boucle de validation

Les pages s'ouvrent dans le navigateur, chacune lancée en arrière-plan. Les fichiers d'une page et de ses tours : `validations/visages.json`, puis `visages-2.json`, `visages-3.json`… Chaque tour ne contient que ce qui a été refait.

| Page | Phase | Fichier | Script | Il… |
|---|---|---|---|---|
| Les visages | 1 | `visages.json` | `valider_visages.py` | choisit |
| Les assets : lieux, objets, écrans, musique, ambiances, bruitages | 1 | `assets.json` | `valider_assets.py` | invalide |
| Les voix, dès que les visages sont validés | 1 | `voix.json` | `valider_voix.py` | choisit |
| Les personnages dans leurs tenues | 2 | `personnages.json` | `valider_assets.py` | invalide |

1. **Ouvre la page** quand tout ce qu'elle montre est prêt et relu. Les pages d'une même phase peuvent être ouvertes en même temps.
2. **Quand il envoie**, `python3 $S/suivi.py` : ce qui est validé, ce qui est à refaire avec ses mots, ce qui attend encore, et les images périmées.
3. **Refais avec le moteur choisi**, sans attendre les autres pages :
   - range la version refusée dans `archives/`, à côté d'elle (`references/lieux/archives/bistrot-v1.png`) : la nouvelle reprend son chemin ;
   - réécris son prompt depuis ses mots, puis `image.py lot.json --seulement <ids>` ;
   - pour un visage refusé, quatre nouveaux candidats, avec de nouveaux noms (`-5.png` à `-8.png`) ;
   - pour un son, la même chose avec `eleven.py` ;
   - une image périmée se refait de la même façon, depuis la nouvelle référence, et repasse sur sa page au tour suivant, avec en `remarque` ce qui a changé (« le bistrot a été refait »).
4. **Le juge GPT relit** ce qui a été refait, avec les mêmes critères, et ses voisins : une retouche en casse souvent une autre.
5. **Rouvre la page**, au tour suivant (`assets-2.json`) : seulement ce qui a été refait, avec `remarque` (ses mots) et, sur une page d'assets, `avant` (la version refusée) : il compare d'un coup d'œil.
6. **Recommence** jusqu'à ce que `suivi.py` dise « Tout est validé. ». Note ses mots en chemin (`projet.py refuser references "…"`).

La phase 2 commence quand la phase 1 est entièrement validée (les visages, les lieux, les objets). L'étape est validée (`projet.py valider references`) quand chaque personnage a son visage et sa voix, et que `suivi.py` ne signale plus rien.
