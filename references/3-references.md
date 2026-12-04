# Étape 3. Les références, les voix, la musique

Tout ce qui revient à l'écran ou à l'oreille a sa référence validée avant le premier plan. C'est ce qui tient la cohérence de toute l'ad.

## Le déroulé

1. **La liste**, tirée du texte validé :
   - chaque personnage × chaque tenue × chaque âge ;
   - chaque lieu × chaque lumière ;
   - chaque objet × chaque état (neuf, cassé, ouvert), et chaque écran avec son contenu ;
   - chaque voix, les musiques, les ambiances et les bruitages qui comptent.
2. **Le style de l'ad**, choisi pour elle : la lumière, l'appareil, le grain, la palette. Joue là-dessus, deux ads ne se ressemblent pas.
3. **La fiche de chaque lieu** (`references/lieux.md`) : le plan vu de haut (murs, portes, fenêtres, meubles), la place de chacun scène par scène, les axes de caméra, ce qu'il y a derrière chaque personne. Plus **une phrase de lumière** recopiée mot pour mot dans chaque prompt du lieu : la source, sa couleur, ce qu'elle éclaire, ce qui reste sombre.
4. **Les visages, d'abord et seuls** (« Les visages », plus bas) : un portrait par personnage, par GPT et par Antigravity. Review, puis la page des visages, où l'utilisateur choisit. Rien d'autre ne se génère avant.
5. **Les personnages dans leurs tenues**, depuis les visages validés (« Les personnages »). Review, puis leur page à eux.
6. **Le reste** : les lieux, les objets, les voix (sur les visages validés), la musique et les ambiances. Ils peuvent partir dès que les visages sont validés, en même temps que les tenues. Review, puis la page des assets et celle des voix.

**Valider** : les visages se choisissent ; le reste est validé d'avance, et l'utilisateur n'invalide que ce qui ne va pas.

## Les images de référence

`image.py` prend un lot en JSON et lance plusieurs images à la fois (0 $, 1 à 4 min chacune).

**L'ordre du prompt**, en anglais : l'identité, la tenue, la scène, la composition, la photo (appareil, objectif, lumière, grain), « a real photo, not an advertisement, not CGI », puis « Avoid: … ».

**De vraies gens**
- Décris une personne ordinaire par ses traits : le front, le nez, les dents, la corpulence, les cheveux. Bannis handsome, beautiful, chiseled, strong jaw, elegant, model, actor. C'est ce qui sépare un visage vrai d'un visage « IA ».
- N'insiste pas sur les imperfections : le générateur force et vieillit. Dis « natural skin with visible pores, not retouched, not over-textured ».
- Deux personnages d'une même ad diffèrent par plusieurs traits forts : âge, corpulence, cheveux, forme du visage, couleur de la tenue.

**Le visage tient par ses photos, pas par sa description**
- Le visage validé est la référence d'origine du personnage (« Les visages »). Tout part de lui : « the person in the first reference, keep the exact face and identity ».
- **Toujours depuis la référence d'origine.** Une retouche de retouche fait glisser le visage et perd la netteté.
- **Cinq références au plus par image.** Au-delà, l'outil en ignore sans le dire : assemble le visage et la tenue d'un personnage sur une même planche.

## Les visages

Tout part d'eux : les tenues, les âges, les plans, et la voix qu'on choisit sur la photo. Un visage qui change plus tard oblige à tout refaire. Ils passent donc d'abord, seuls, et l'utilisateur les choisit.

1. **Le même prompt pour les deux outils**, par personnage, dans un même lot (`references/lots/visages.json`). Deux visages par GPT, deux par Antigravity (`"outil": "antigravity"`), écrits dans `references/visages/<id>-gpt1.png`, `-agy1.png`… Le visage est la seule chose qui change :
   - un portrait de face, la tête et les épaules, le regard vers l'objectif, une expression naturelle ;
   - la lumière du jour, douce, sur un fond uni et neutre ; un haut simple et neutre ;
   - **l'ultra-réalisme d'abord** : une vraie photo, une personne ordinaire décrite par ses traits (« De vraies gens » plus haut), l'âge exact, l'origine, la corpulence.
2. `python3 $S/image.py references/lots/visages.json`, en arrière-plan.
   - Antigravity rend du 768 × 1376, GPT du 1088 × 1920.
   - Le quota d'images d'Antigravity est court et revient après quelques heures. Le script le détecte et le dit. Préviens l'utilisateur de l'heure du retour, puis montre les visages GPT tout de suite ou attends, selon ce qu'il préfère.
3. **Ta review, avant de montrer**, chaque visage à 100 % : les yeux, les dents, les oreilles, la peau, les cheveux, la symétrie. Puis un agent sans contexte : « est-ce que ça fait IA ? ». Un visage qui échoue se refait et n'est pas montré. Deux personnages se distinguent par plusieurs traits forts.
4. **La page des visages**, ouverte seule : `validations/visages.json`, puis `python3 $S/valider_visages.py validations/visages.json`. Pour chaque personnage, il valide un visage d'un clic, ou répond « Aucun ne convient » et dit ce qui ne va pas. Rien n'est validé d'avance. Marque ta préférence (`"preferee": true`) et dis en une ligne pourquoi (`note`).
5. **Le visage validé** est copié en `references/<id>-visage.png`. Il devient la référence d'origine du personnage, même s'il vient d'Antigravity. Un « Aucun ne convient » relance ce personnage seul, avec ses mots, dans `visages-2.json`.

## Les personnages

Seulement une fois les visages validés.

- **Chaque personnage × chaque tenue × chaque âge**, plus un trois-quarts, par GPT, chacun depuis son visage validé : « the person in the first reference, keep the exact face and identity ».
- **Ta review** : le même visage partout, comparé au visage validé, en zoom ; les mains, les proportions, la tenue qui va avec l'époque et le métier.
- **Leur page à eux**, dédiée : `validations/personnages.json`, groupée par personnage, chaque image avec le visage validé en `reference`. Puis `python3 $S/valider_assets.py validations/personnages.json`. Tout est validé d'avance : l'utilisateur invalide ce qui ne va pas et écrit pourquoi.

**Les lieux et les objets**
- Une image maîtresse par lieu et par lumière, sans personnage. Les autres axes en partent.
- L'état final d'un objet d'abord, les états d'avant ensuite, avec lui en référence. Sa taille s'écrit en centimètres et se compare à une main ou à un corps. Un animal aussi.
- Le vrai produit vient de ses vraies photos, avec un bloc de description fixe recopié dans chaque prompt.
- Décris ce qu'il y a (« a bare plaster wall from edge to edge »). Ce qu'on nomme pour l'interdire finit souvent dessiné.

## Les voix

1. `eleven.py chercher --langue fr --pays fr-FR --genre female --age middle_aged` : le script ne garde que les **voix natives**.
2. **Trois candidates par personnage, sur sa vraie réplique**, sans balise. Deux personnages ont deux voix nettement distinctes. Toutes sonnent enregistrées au même endroit : écarte l'écho, l'annonceur, la bande étroite.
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

Le choix d'abord : quel morceau rend cette ad unique ? Un genre inattendu, un seul instrument, presque rien, ou un vrai silence peuvent valoir mieux que la nappe émotive habituelle. ElevenLabs `music_v2_5`, instrumentale sous une voix (chantée si l'ad le veut et que personne ne parle : `--chante`), par **plan de composition** : chaque section a sa durée et son émotion, calées sur les moments de l'histoire.

1. Écris le prompt en anglais : le genre, l'humeur, les instruments, le tempo, la tonalité, l'époque, et, sous une voix, « instrumental only, leaves room for the voice ».
2. `eleven.py plan "…" 60 audio/plan.json` (gratuit). Relis le plan et ajuste les sections : `duration_ms`, `positive_styles`, `negative_styles` (3 à 120 s chacune).
3. `eleven.py musique audio/plan.json audio/musique.mp3`.

Ne nomme ni artiste, ni chanson, ni album, ni label : la requête est refusée. Le hook peut avoir son propre morceau, plus puissant. Sous les voix, la musique reste **très bas**.

## Les bruitages et les ambiances

Une ambiance de pièce par lieu, en boucle, et un vrai bruitage par événement qui compte (`eleven.py bruitage`). Le prompt dit l'action, la matière, le lieu, la distance : « heavy wooden door slammed in a small tiled hallway, close, realistic foley ». Écoute et mesure chaque son avant de le garder.

## Les critères de la review

- [ ] Chaque ligne de la liste a sa référence.
- [ ] Les visages : deux par GPT et deux par Antigravity, ultra-réalistes, revus un à un, et aucun qui « fait IA » n'est montré.
- [ ] Même visage dans toutes les tenues et tous les angles, comparé au visage validé.
- [ ] Personne ne ressemble à un acteur, un mannequin ou un visage généré (lecteur sans contexte : « est-ce que ça fait IA ? »).
- [ ] Mains, proportions, échelle des objets, textes lus en zoom.
- [ ] Chaque lieu correspond à son plan et à la phrase du texte qui s'y joue.
- [ ] Chaque voix : native, l'âge du personnage, jamais lente, tous les mots justes, niveau régulier.
- [ ] La musique : propre à cette ad, sans paroles sous une voix, chaque section au bon moment.

## Montrer

Quatre pages, chacune en arrière-plan, dans cet ordre :
1. **Les visages**, seule et d'abord : `valider_visages.py validations/visages.json`. Il choisit.
2. **Les personnages**, dès qu'ils sont prêts : `valider_assets.py validations/personnages.json`. Il invalide.
3. **Les assets** : `validations/assets-references.json`, par groupes : les lieux, les objets, puis la musique et les ambiances. `python3 $S/valider_assets.py validations/assets-references.json`. Il invalide.
4. **Les voix** : `validations/voix.json`, un rôle par personnage (et le narrateur), avec son visage validé en photo, la réplique que disent les candidates, et ta préférée (`"preferee": true`). `python3 $S/valider_voix.py validations/voix.json`. Il choisit.

Les pages 2 à 4 peuvent être ouvertes en même temps. L'étape est validée quand chaque personnage a son visage et sa voix, et que plus rien n'est invalidé. Au tour suivant, un nouveau fichier (`visages-2.json`, `personnages-2.json`…) avec seulement ce qui a été refait.
