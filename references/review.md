# La review

Le but : que l'utilisateur ne voie que des choses déjà bonnes, et que tu apprennes de chaque défaut qu'il trouve encore.

## La méthode, pour toutes les étapes

1. **Les critères avant la génération**, en oui / non, propres à l'élément. Les listes des fichiers d'étapes sont un socle ; ajoute ce que cette scène a de particulier, et les refus passés (`projet.py etat`).
2. **Un relecteur qui n'a pas fabriqué** : un agent neuf, ou Codex. Donne-lui les éléments, les références et les critères. Ne lui donne ni ton avis, ni le défaut que tu soupçonnes : nommer une faute la fait confirmer à tort.
3. **Chaque signalement se vérifie à 100 %**, par toi, en zoom ou à l'écoute de l'extrait. Réel : corrigé. Faux : noté, avec la preuve. Un doute non tranché reste un défaut.
4. **Après chaque correction, la review complète repasse**, sur l'élément et ses voisins : une retouche casse souvent autre chose.
5. **Pas de note sur 10.** « C'est bon » veut dire : toutes les cases cochées, avec la preuve.
6. Deux tours sans progrès : change l'idée, pas le réglage.
7. Dis tes doutes restants à l'utilisateur. Un doute dit vaut mieux qu'un défaut qu'il trouve.

## Les images

À l'étape 5, la relecture suit la méthode légère de [5-images.md](5-images.md) (« Relire, sans y passer la journée ») : planche par scène, une passe Codex sur les plans à risque, et seulement ce qui se verrait à l'écran. Ce qui suit vaut pour les références (étape 4) et pour les images des plans à risque.

**Une par une, à 100 %**, en zoomant tour à tour sur chaque main, chaque visage, chaque texte, chaque bord :
- les doigts comptés, les articulations, la longueur des bras, l'inclinaison du corps, les pieds au sol ;
- **la bonne main, par la géométrie** : suis le bras depuis l'épaule, dis quelle face tu vois (ongles visibles : le dos), puis où est le pouce. Une main droite vue de dos, doigts vers le haut, a le pouce à gauche de l'image ; vue de la paume, à droite. Tourne ce repère avec les doigts. **Ne crois jamais Codex sur ce point** : il se trompe avec assurance ;
- les objets construits comme en vrai, à leur taille, entiers ;
- la peau ni cireuse ni craquelée ; les yeux, les dents, les cheveux, les reflets.

**Puis la scène entière**, toutes ses images ensemble :
1. **Le registre de la scène** : Codex lit le scénario enrichi (le lieu, la scène et ses plans) et les références, et liste tout ce qui doit rester pareil (meubles et leur orientation, places, mur derrière chacun, âge, coiffure, tenue, bijoux, main qui tient quoi, état de chaque objet plan par plan, lumière). Il n'est pas écrit d'avance : il change à chaque scène.
2. **Tes décisions** : ce qui n'est pas un défaut, ce qui est hors champ.
3. **Deux passes indépendantes** : `python3 $S/relire.py consigne.md validations/scene-2 --images images/P05.png … --passes 2`, par groupes d'une dizaine d'images, dans l'ordre du film.
4. Tu vérifies chaque signalement.

**« Est-ce que ça fait IA ? »** : un agent sans contexte regarde chaque image et répond oui ou non, en montrant l'endroit. Un oui, même sur une image sans faute, se refait : visage plus ordinaire, lumière nommée, cadre moins posé.

## Les voix et le son

- `transcrire.py … --script …` : chaque mot est dit. Whisper invente parfois un petit mot ; on tranche à l'oreille du juge, sur l'extrait isolé.
- `juge_audio.py`, deux passages, questions ouvertes et neutres. Ne traite que ce qui revient dans les deux, puis vérifie sur l'extrait.
- Les juges trouvent des défauts, ils ne notent pas et lisent mal l'âge, l'écho et les niveaux : le niveau se mesure.
- Dans un duel, l'ordre influence : le script inverse la deuxième passe, et un désaccord vaut égalité.

## La vidéo

Planche de chaque plan, puis planche du film à 2 images par seconde sans le son, puis le mixage complet écouté deux fois par le juge. Le détail est dans [7-video.md](7-video.md).

## Le journal

- `projet.py review <étape> "ce que j'ai trouvé et corrigé"` après chaque review.
- `projet.py refuser <étape> "ses mots"` quand l'utilisateur refuse quelque chose ; `--vu` si tu l'avais déjà signalé.
- `projet.py etat` compte, par étape, les refus que la review n'avait pas vus. Le but est zéro.
- Un refus non vu devient un critère pour toute la suite de l'ad.
- **S'il le dit en général** (« toujours », « jamais »), ou si c'est une erreur dans n'importe quelle ad, propose-lui une phrase à ajouter au fichier du skill concerné, et ne l'écris qu'avec son accord. Un choix propre à cette ad reste dans `projet.json`.
- Quand une étape passe trois ads de suite sans refus non vu, dis-le-lui : il pourra choisir de te laisser la valider seul.
