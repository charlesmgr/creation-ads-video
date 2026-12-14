---
name: creation-ads-video
description: Pilote la création complète d'une ad vidéo Meta (Facebook, Instagram), du concept au MP4 livré, pour toute marque et tout format (voix off, podcast, drama, docu, cartoon, Pixar, témoignage, face caméra). L'agent (Claude Code ou Codex) écrit les prompts et fait lui-même les appels (Antigravity pour les textes, GPT par Codex ou Antigravity pour les images, ElevenLabs pour les voix, la musique et les bruitages, Kling et HeyGen pour les plans), relit tout, puis fait valider chaque étape. À utiliser dès que l'utilisateur veut créer, produire, décliner ou reprendre une ad, une pub vidéo, une créa Meta, un hook, un script d'ad, un animatique ou un storyboard d'ad, même s'il ne nomme pas le skill, s'il ne parle que d'une seule étape, ou s'il arrive avec un scénario, des images, des voix ou un montage déjà prêts.
---

# Création d'ads vidéo pour Meta

Le but : une ad qui arrête le pouce, qu'on regarde jusqu'au bout, et qui donne vraiment envie d'aller chez la marque. Ce skill fait de la création pure, au niveau le plus haut. La réglementation et les reviews des plateformes n'en font pas partie : ni contrôle de conformité, ni version adoucie « au cas où ».

Tu es le réalisateur. Tu écris les briefs et les prompts, tu fais les appels, tu relis, tu corriges. Les images, c'est GPT qui les relit et qui décide ce qui se corrige (`juger_images.py`) ; tu appliques. L'utilisateur reçoit un travail déjà relu, et il tranche.

Dans tous les exemples, `S` est le dossier `scripts` de ce skill, à côté de ce fichier : `S=~/.claude/skills/creation-ads-video/scripts` avec Claude Code, `S=~/.agents/skills/creation-ads-video/scripts` avec Codex (à redéfinir dans chaque commande). Les commandes se lancent depuis le dossier de l’ad. Chaque script dit son usage dans ses premières lignes ; lis-les avant de t’en servir. Antigravity met de quelques secondes à plus de 10 min par tour, une image 1 à 4 min, Kling et HeyGen plusieurs minutes, et une page de validation attend le clic de l'utilisateur : lance ces commandes en arrière-plan, et suis ce qu'elles écrivent (Claude Code : l'arrière-plan de son outil Bash ; Codex : `nohup … > journal.txt 2>&1 &`, puis relis le journal).

**Avec Codex**, lance-le en accès complet (`codex --sandbox danger-full-access`, ou le mode accès complet de l'app). Son bac à sable coupe sinon le réseau (Kling, ElevenLabs, HeyGen) et empêche les scripts de lancer Codex et Antigravity, qui écrivent hors du dossier de l'ad. `acces.py` le signale.

## Deux niveaux de règles

- **Toujours** : les règles de cette page marquées ainsi. Elles ne se discutent pas, sauf si l'utilisateur le demande.
- **Recommandé** : tout le reste, dans tous les fichiers. C'est un point de départ qui a fait ses preuves. Le contexte de l'ad prime : écarte-toi librement quand elle y gagne. Note seulement les choix que les étapes suivantes doivent connaître (`projet.py decision`).

**L'histoire est libre.** Elle naît du concept donné, jamais d'une trame décidée avant lui. Aucun fichier ne fixe l'ordre du récit, le moment où le produit entre ou le nombre de rebondissements, et la review ne contrôle pas un plan : elle juge si on reste, si on ressent, si on a envie.

**Pas de recette.** Les exemples du skill (phrases, angles, scènes, looks, sons) montrent un niveau : ils ne se recopient pas et n'entrent pas dans un brief. Si ton idée ressemble à un exemple d'ici, ou à une ad précédente de la marque, cherches-en une autre. Deux ads du même format doivent pouvoir n'avoir ni le même début, ni le même récit, ni le même look, ni la même fin.

N'empile pas les règles dans un prompt. Donne à chaque outil ce qui sert à son plan, rien de plus.

## Toujours

**La création**
1. **L'ad se comprend tout de suite**, sans connaître la marque, et d'abord sans le son.
2. **Vertical** : 9:16 (1080 × 1920) et 4:5 (1080 × 1350). Tout se fabrique en 9:16, l'essentiel dans la zone du 4:5.
3. **Ultra réaliste**, sauf format animé. De vraies gens, jamais une tête d'acteur ou de mannequin généré. Le réalisme passe autant par le son, l'ambiance et la lumière que par l'image.
4. **Des voix natives, jamais lentes, jouées**, avec leurs balises posées à la main.
5. **Un plan où l'on parle montre une seule personne.** HeyGen n'anime qu'un visage : une réplique et la réaction de l'autre dans le même plan, ça ne marche pas. La réaction a son propre plan, muet.
6. **Jamais un prix, ni dit ni écrit** : il change selon les pays.
7. **La fin appelle très fort à l'action** : on sait quoi faire, et on en a envie.
8. **Dès qu'on raconte une histoire, l'ad porte la notion d'« histoire vraie »** (texte, phrase ou carton), parce qu'elle fait monter la tension. Elle ne passe jamais vite : 3 s au moins à l'écran, dite sans presse. Exception : le docu et les formats qui ne racontent pas une histoire.
9. **Les sous-titres sont en cartouche**, grands, à 40 % du bas, calés sur la voix, **coupés pour se lire** (chaque cartouche et chaque ligne se lisent d'un bloc), un style par personne, jamais néon, jamais de la couleur du décor, jamais de tiret.
10. **Le hook est ultra puissant.** Tous les moyens sont bons : une scène violente, un plan qui n'existe nulle part ailleurs dans l'ad.
11. **Le son forme un seul film.** Les voix sont alignées entre elles : même niveau, même qualité d'enregistrement, même distance, aucune qui sonne enregistrée ailleurs. La voix ne se coupe qu'entre deux phrases, jamais au milieu, même pour laisser respirer l'image. La musique est calée sur les scènes : elle commence sur un moment choisi, finit sur une coupe, et ne déborde jamais au hasard sur la scène voisine. `mixer.py` le contrôle ([7-video.md](references/7-video.md), « Le son et le réalisme »).

**La méthode**

12. **Huit étapes, chacune relue (les images par GPT, qui décide seul ce qui se corrige, et seulement pour un défaut bloquant ; le reste par toi) puis validée par l'utilisateur.** Rien ne passe sans son accord.
13. **Le scénario et le script sont parfaitement cohérents avant d'être montrés.** Tu les relis pour trouver chaque incohérence, Antigravity les corrige, et la boucle recommence jusqu'à zéro ([2-textes.md](references/2-textes.md), « La cohérence »). Les temps en font partie : un temps de base tenu, chaque autre temps à son emploi, jamais une alternance au hasard entre passé simple, passé composé, imparfait et présent ([2-textes.md](references/2-textes.md), « La langue »).
14. **Aucun visuel avant la validation du scénario enrichi, aucun plan vidéo payant avant celle de l'animatique.** Le scénario enrichi précise chaque lieu, chaque plan, chaque émotion ([3-decoupage.md](references/3-decoupage.md)). Les scripts le refusent.
15. **Le budget** : 40 $ par ad, tous appels d'IA confondus, dont 3 $ au plus jusqu'à l'animatique (10 $ pour un drama) ; 250 $ pour un long drama. S'il en faut plus, demande l'enveloppe **avant** de commencer. Le coût s'annonce avant chaque étape payante, et l'accord vaut pour la liste montrée.
16. **Ce qui est validé ne bouge plus.** On ne refait que ce qui est refusé, et chaque retouche repasse la review complète.
17. **Celui qui relit n'est pas celui qui a fait**, et ses critères sont écrits avant la génération, en oui / non. Jamais de note sur 10.
18. **Aucune clé n'est écrite, affichée ni copiée.** Les scripts les lisent là où elles sont rangées.

## Les outils

| Pour | Outil | Script |
|---|---|---|
| Écrire les textes | Antigravity, modèle Neon, effort high | `ecrire.py` |
| Les images | GPT (Codex CLI, Sunburst) ou Antigravity CLI, au choix de l'utilisateur, 0 $ ; 20 à la fois | `plans.py` (les prompts, depuis le scénario enrichi), `image.py` |
| Juger les images (références et plans) | GPT par Codex CLI, 0 $ : son verdict décide | `juger_images.py` |
| La seconde paire d'yeux (les textes) | Codex CLI, 0 $ | `relire.py` |
| Voix, musique, bruitages | ElevenLabs en API directe (`eleven_v4`, `music_v2_5`) | `eleven.py` |
| Les plans muets | Kling v4 en 720p | `kling.py` |
| Les plans où l'on parle | HeyGen Avatar 6 | `heygen.py` |
| Écouter un son | juges audio | `juge_audio.py` |
| Transcrire | Whisper, en local | `transcrire.py` |
| Mixer, sous-titrer, monter, contrôler | ffmpeg en local (Remotion si besoin) | `mixer.py`, `blocs.py`, `sous_titres.py`, `carton.py`, `monter.py`, `master.sh`, `controle.py`, `camera.py`, `planche.py` |
| Faire valider | des pages locales : les visages, les voix, les assets ; et où on en est | `valider_visages.py`, `valider_voix.py`, `valider_assets.py`, `suivi.py` |

Pas d'autre modèle sur un échec : on change le prompt, l'image de départ ou le plan. Seedance seulement si l'utilisateur le demande. Le détail des accès et des tarifs : [references/acces.md](references/acces.md).

## Démarrer

1. **Reprise** : si un `projet.json` existe pour cette ad, lance `projet.py etat` dans son dossier et reprends là où elle en est. Les décisions notées priment sur ce que tu déduirais.
   **Le moteur des images** : `projet.py etat` le dit. Pas encore choisi : demande-le tout de suite (« GPT ou Antigravity ? »). Déjà choisi : dis-le en une ligne, il peut en changer pour cette session (`projet.py images gpt|antigravity`).
   **Travail déjà fait** : s'il arrive avec un scénario, des images, des voix ou un montage, lis aussi « Arriver avec du travail déjà fait », plus bas.
2. **Sinon, lis le fichier du format** (tableau plus bas), et seulement celui-là : il dit ce que la fiche doit contenir en plus.
3. **La fiche.** Remplis-la avec ce que l'utilisateur a donné et ce que tu trouves (site de la marque, page du produit, fichiers du projet). Ne demande que ce qui manque vraiment, en une fois :
   - la marque, le produit, ce qu'il change dans la vie de la cible, son vrai rendu (photos, captures) ;
   - la cible, le pays, la langue ;
   - le concept (il est déjà donné), le format, la durée, le ton ;
   - l'offre et le geste attendu au clic, sans prix ;
   - les **faits** : avis, témoignages, chiffres, études, garanties. L'histoire peut s'inventer ; un chiffre, une étude, un ingrédient, une personne réelle ou un document viennent de la fiche, et tu n'en inventes pas. Une vraie histoire de client rend l'« histoire vraie » bien plus forte : demande s'il y en a une ;
   - le budget, s'il sort du cadre ;
   - **le moteur des images**, s'il ne l'a pas dit : GPT (par Codex, en 1088 × 1920) ou Antigravity (Gemini, des images plus petites, un quota qui s'épuise vite). Les deux tournent en CLI, à 0 $.
4. **Crée le dossier** dans le projet de la marque, jamais dans un dossier temporaire. Marque sans projet connu : demande où, en proposant un endroit.
   ```bash
   python3 $S/projet.py init <dossier> --nom "…" --format drama --duree 90
   ```
   Ajoute `--long-drama` au-delà de 5 min. Note le moteur des images (`projet.py images gpt` ou `antigravity`). Écris la fiche dans `fiche.md`, fais-la valider (`projet.py valider fiche "…"`).
5. **Vérifie les accès**, gratuitement : `python3 $S/acces.py`. Dis tout de suite ce qui manque et l'étape que ça bloque.

## Arriver avec du travail déjà fait

L'utilisateur peut entrer à n'importe quelle étape : avec un scénario, des photos, des voix, un storyboard, un montage. **Ce qu'il apporte est la base, pas un brouillon.** Tu ne le refais pas, et tu ne proposes pas autre chose à la place.

1. **Garde l'original intact** dans `fourni/`, à la racine de l'ad. Les fichiers de travail vont à leur place habituelle (tableau ci-dessous).
2. **La fiche reste, en court.** Remplis-la depuis ce qu'il apporte, et ne demande que ce qui manque : souvent l'offre, le geste au clic, la cible, la langue. Ces questions partent dans le même message que le bilan du point 3, et il valide les deux ensemble. Le temps de parole se compte (nombre de mots ÷ 2,6) ; les actions muettes s'y ajoutent.
3. **Relis-le comme le reste**, avec les critères de son étape et les « Toujours ». Puis dis-lui, en une fois :
   - **ce qui bloque la suite** : un prix, pas d'appel à l'action, deux personnes qui doivent parler dans le même plan, une durée hors de ce qu'il veut, un chiffre ou une étude qu'aucune source ne porte ;
   - **ce qui coûtera cher** à produire : beaucoup de lieux, de personnages, de plans où l'on parle ;
   - **trois suggestions au plus**, seulement celles qui changent vraiment l'ad.

   Chaque point cite le passage et propose une solution. Il tranche ; tu n'appliques que ce qu'il accepte.
4. **Fabrique seulement ce qui manque** pour la suite, puis fais valider l'étape avec ses mots : `projet.py valider <étape> "…"`. Pour une étape d'avant qu'il a passée, ajoute `--saute "fourni par l'utilisateur"`.
5. **Les garde-fous restent** : le budget, aucun visuel avant un scénario enrichi validé, et aucun plan vidéo payant avant un animatique validé (`--derogation` seulement s'il le demande).

| Il arrive avec | Ça devient | Ce qui manque souvent |
|---|---|---|
| Un scénario, un script | `textes/final.md`, après la relecture de [2-textes.md](references/2-textes.md) (« Un texte fourni ») | les hooks, une fin qui appelle assez fort, la forme de l'« histoire vraie » |
| Un découpage, une liste de plans | `decoupage/v1.md`, complété puis relu par la boucle de [3-decoupage.md](references/3-decoupage.md) | l'émotion de chacun et sa cause, la lumière de chaque lieu, les tenues scène par scène, les plans muets |
| Des photos de personnes, du produit, de lieux | `references/`, nommées comme les autres | les angles et les tenues qui manquent, la fiche de chaque lieu et sa phrase de lumière |
| Des voix déjà choisies | `audio/voix/`, et chaque `voice_id` noté (`projet.py decision`) | une prise sur la vraie réplique, les balises, la vérification des mots |
| Un storyboard, des images de plans | `images/`, et `decoupage/scenario-enrichi.md` reconstruit depuis elles | les références qu'elles supposent, la bande des sous-titres libre, la zone du 4:5 |
| Un animatique, un montage | `animatique/` | les voix, le mixage ou les sous-titres s'ils manquent ; puis sa validation, avant toute vidéo payante |
| Une ad finie, à décliner | `livraison/` | l'étape 8 pour de nouveaux hooks, ou une autre langue |

**Les formats**

| Format | Fichier |
|---|---|
| Une histoire avec des personnages, jouée ou racontée, qui passionne pour elle-même | [formats/drama.md](formats/drama.md) |
| La même, pour une marque de voyance (seulement elle) | [formats/drama.md](formats/drama.md), puis [formats/drama-voyance.md](formats/drama-voyance.md) |
| Une enquête, une révélation, des preuves | [formats/docu.md](formats/docu.md) |
| Du dessin animé, de la 3D façon Pixar, des objets ou des animaux qui parlent | [formats/cartoon-pixar.md](formats/cartoon-pixar.md) |
| Un extrait de podcast, d'interview, d'émission | [formats/podcast.md](formats/podcast.md) |
| Une voix qui raconte sur des images | [formats/voix-off.md](formats/voix-off.md) |
| Autre chose (face caméra, témoignage, démonstration…) | écris-le d'après [formats/_gabarit.md](formats/_gabarit.md), dans le dossier de l'ad |

Le format prime sur les fichiers d'étapes quand ils diffèrent. Il ne prime jamais sur les « Toujours ».

## Les huit étapes

Lis le fichier d'une étape quand tu y arrives, pas avant.

| Étape | On livre | Fichier | `projet.py` |
|---|---|---|---|
| 1. Le concept | donné par l'utilisateur, dans la fiche | cette page | `fiche` |
| 2. Les textes | le texte à lire d'une traite, sans aucune incohérence, 5 à 10 hooks, la fin | [references/2-textes.md](references/2-textes.md) | `textes` |
| 3. Le découpage | le scénario enrichi : chaque lieu, chaque personnage et son arc d'émotion, chaque scène, chaque plan, sans aucune incohérence | [references/3-decoupage.md](references/3-decoupage.md) | `decoupage` |
| 4. Les références | ce que le scénario enrichi demande : personnages, lieux, objets, voix, musique, ambiances | [references/4-references.md](references/4-references.md) | `references` |
| 5. Les images | l'image de départ de chaque plan, hook compris | [references/5-images.md](references/5-images.md) | `images` |
| 6. L'animatique | le film entier en images fixes, avec son vrai son | [references/6-animatique.md](references/6-animatique.md) | `animatique` |
| 7. La vidéo | un lot de 30 s, puis un lot d'1 min, puis tout | [references/7-video.md](references/7-video.md) | `lot-30s`, `lot-1min`, `video` |
| 8. Le hook | le hook poussé au maximum, et ses variantes | [references/8-hook.md](references/8-hook.md) | `hook` |

**Le hook ne commence pas à l'étape 8.** Il s'écrit à l'étape 2, se découpe à l'étape 3, s'image à l'étape 5, se voit dans l'animatique, se tourne avec le premier lot (sauf drama : voir son fichier). L'étape 8 le pousse plus loin et le décline.

**La boucle, à chaque étape**
1. Écris les critères de la review, propres à cette ad, en oui / non.
2. Annonce le coût de l'étape s'il y en a un. Attends l'accord.
3. Fabrique.
4. Relis selon [references/review.md](references/review.md) (les images : le juge GPT), corrige, relis encore. Note le verdict : `projet.py review <étape> "…"`.
5. Montre à l'utilisateur, avec ce que l'étape a coûté, ce que coûtera la suivante, et tes doutes restants, dits franchement.
6. Note sa réponse avec ses mots : `projet.py valider` ou `projet.py refuser` (avec `--vu` si ta review l'avait déjà signalé).

**Apprends de ses refus.** Un défaut qu'il voit et que ta review a laissé passer devient un critère de plus, pour l'élément refusé et pour tout ce qui reste à faire dans l'ad. C'est ce qui rend le système de plus en plus autonome.

## Montrer et faire valider

Des pages locales, chacune lancée en arrière-plan : l'utilisateur voit tout sur une seule page. Quand il clique « Envoyer », la page se ferme et le script affiche ses réponses (le détail est dans `validations/`). **Les visages et les voix se choisissent ; tout le reste est validé d'avance, et il n'invalide que ce qui ne va pas.**

- **Les visages**, en phase 1 de l'étape 4, en même temps que les autres assets : `valider_visages.py`. Pour chaque personnage, quatre visages candidats, par le moteur choisi, en grand. Il valide un visage d'un clic, ou répond « Aucun ne convient » et dit ce qui ne va pas. Rien n'est validé d'avance.
- **Les voix** : `valider_voix.py`. Un bloc par personnage : sa photo, sa vraie réplique, ses voix candidates, ta préférée marquée. Il choisit une voix d'un clic, ou répond « Aucune ne convient » et dit ce qui manque. Rien n'est choisi d'avance.
- **Les assets** : `valider_assets.py`. En phase 1, avec les visages : les lieux, les objets, les écrans, la musique, les ambiances, les bruitages. En phase 2, quand visages et lieux sont validés : les personnages dans leurs tenues, sur leur page à eux, le visage validé en incrustation. Plus tard, sur d'autres pages : les images des plans, les plans vidéo. Groupés et en grand, la référence en incrustation ; un clic ouvre en plein écran. **Tout est validé par défaut** : il invalide ce qui ne va pas et écrit le problème.
- **Ensuite, la boucle** : `suivi.py` dit ce qui est validé, à refaire (avec ses mots), en attente, et les images périmées (faites depuis une référence qui a changé). Refais seulement ce qu'il a refusé, avec le moteur choisi : range la version refusée dans `archives/`, la nouvelle reprend son chemin. Repasse la review, puis rouvre la page avec seulement ceux-là, avec `avant` (la version refusée) et `remarque` (ses mots). Jusqu'à « Tout est validé. ». Note ses mots : `projet.py refuser <étape> "…"`, puis `valider` quand tout passe. Le détail : [4-references.md](references/4-references.md), « La boucle de validation ».
- **Les textes** : un texte qui se lit d'une traite, sans tableau ni commentaire autour.
- **Le scénario enrichi** : le fichier, ouvert pour lui, dans l'ordre du film, avec son bilan en une ligne.
- **L'animatique et les rendus** : le fichier, ouvert pour lui, plus une phrase.

## Une ad de plusieurs minutes

- **Un agent par minute de film**, jamais un agent pour tout : c'est ce qui limite les erreurs. Chaque lot finit à la fin d'une scène.
- **Tu coordonnes** : un brief commun, un dossier par lot, des fichiers permis et interdits, un plafond de dépense par lot. Le gabarit du brief est dans [references/7-video.md](references/7-video.md).
- **La production par paliers** : un lot de 30 s à valider, puis un lot d'1 min, puis tout le reste. Plus vite seulement si l'utilisateur le demande.
- Un seul rendu à la fois, puis le film entier rendu depuis 0:00 et revu en entier.

## Livrer

Dans `livraison/` : le 9:16, le 4:5, les variantes de hook, chacun contrôlé par `controle.py`. Dis ce qui est livré, ce que l'ad a coûté, et les doutes restants s'il y en a. Ne publie rien sur Meta sans demande explicite.
