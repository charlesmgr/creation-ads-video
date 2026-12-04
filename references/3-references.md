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
4. Les images, puis les voix, puis la musique et les ambiances. Review. Page de validation.

## Les images de référence

`image.py` prend un lot en JSON et lance plusieurs images à la fois (0 $, 1 à 4 min chacune).

**L'ordre du prompt**, en anglais : l'identité, la tenue, la scène, la composition, la photo (appareil, objectif, lumière, grain), « a real photo, not an advertisement, not CGI », puis « Avoid: … ».

**De vraies gens**
- Décris une personne ordinaire par ses traits : le front, le nez, les dents, la corpulence, les cheveux. Bannis handsome, beautiful, chiseled, strong jaw, elegant, model, actor. C'est ce qui sépare un visage vrai d'un visage « IA ».
- N'insiste pas sur les imperfections : le générateur force et vieillit. Dis « natural skin with visible pores, not retouched, not over-textured ».
- Deux personnages d'une même ad diffèrent par plusieurs traits forts : âge, corpulence, cheveux, forme du visage, couleur de la tenue.

**Le visage tient par ses photos, pas par sa description**
- Un portrait et un trois-quarts validés d'abord. Les tenues ensuite, chacune depuis le portrait : « the person in the first reference, keep the exact face and identity ».
- **Toujours depuis la référence d'origine.** Une retouche de retouche fait glisser le visage et perd la netteté.
- **Cinq références au plus par image.** Au-delà, l'outil en ignore sans le dire : assemble le visage et la tenue d'un personnage sur une même planche.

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
- [ ] Même visage dans toutes les tenues et tous les angles, comparé au portrait.
- [ ] Personne ne ressemble à un acteur, un mannequin ou un visage généré (lecteur sans contexte : « est-ce que ça fait IA ? »).
- [ ] Mains, proportions, échelle des objets, textes lus en zoom.
- [ ] Chaque lieu correspond à son plan et à la phrase du texte qui s'y joue.
- [ ] Chaque voix : native, l'âge du personnage, jamais lente, tous les mots justes, niveau régulier.
- [ ] La musique : propre à cette ad, sans paroles sous une voix, chaque section au bon moment.

## Montrer

Deux pages, ouvertes en même temps, chacune en arrière-plan :
- **Les voix** : `validations/voix.json`, un rôle par personnage (et le narrateur), avec sa photo, la réplique que disent les candidates, et ta préférée (`"preferee": true`). `python3 $S/valider_voix.py validations/voix.json`.
- **Les assets** : `validations/assets-references.json`, par groupes : les personnages, les lieux, les objets, puis la musique et les ambiances. Chaque tenue a le portrait en `reference`. `python3 $S/valider_assets.py validations/assets-references.json`.

L'étape est validée quand chaque rôle a sa voix et que plus rien n'est invalidé. Au tour suivant, un nouveau fichier (`voix-2.json`, `assets-references-2.json`) avec seulement ce qui a été refait.
