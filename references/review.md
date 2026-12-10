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

**GPT juge les images, et son verdict décide** : les références de l'étape 4 comme les images des plans de l'étape 5. Charles, 10/12/2026 : « la relecture des images sera dorénavant faite par gpt ». `juger_images.py <lot.json> --corriger --placer` : la méthode et les critères sont dans [5-images.md](5-images.md) (« La relecture : GPT juge »).

- Ton rôle : donner au juge le bon dossier (les références, le plan, les remarques de l'utilisateur), appliquer ses corrections, montrer. Tu ne re-juges pas une image qu'il valide, et tu ne refuses pas une correction qu'il demande.
- Ses critères sont dans le script (`CRITERES`), écrits avant la génération, en oui / non ; « est-ce que ça fait IA ? » en fait partie.
- **Il n'invalide pas une image pour des détails** (Charles, 10/12/2026) : seul un défaut bloquant, numéroté d'après ses critères, la renvoie en correction ; le reste va dans ses détails. Une correction part en 3 candidats à la fois, sur un seul tour.
- Il voit le plan d'avant pour les raccords, image par image. Une incohérence que seule la scène entière montre (une tenue qui change d'un plan à l'autre) et que l'utilisateur relève devient un critère de plus. Il juge contre le texte : avant de lancer, vérifie que le texte (tenues, objets) dit la même chose que les références validées, sinon il fait respecter le texte et casse le raccord.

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
