# Format : le docu

Une enquête, un dossier, une révélation. Ici, la preuve est le récit : on regarde pour savoir ce qu'on nous a caché, et le produit arrive comme la conclusion logique. De 45 s à 2 min en dossier, de 4 à 10 min en docu-fiction.

Ces règles priment sur les fichiers d'étapes. La mention « histoire vraie » n'est pas demandée ici : le docu prouve, il n'a pas besoin de l'annoncer. Une docu-fiction jouée en famille reprend, elle, les règles de [drama.md](drama.md) pour ses scènes, « histoire vraie » comprise.

## Des formes possibles

| Forme | Qui raconte | Quand |
|---|---|---|
| **Le dossier** (true crime) | un narrateur hors champ ; des mains, des pièces, un être vivant | on a de vrais documents forts |
| **La docu-fiction** | une personne de confiance raconte à un proche ; inserts de reconstitution | l'émotion doit porter la découverte |
| **Le reportage** | un enquêteur, des témoins, des archives | le sujet est un système, un lieu, une industrie |

Il y en a d'autres : le portrait, le journal filmé, l'expérience en direct, le procès, l'archive retrouvée, le documentaire animalier… Choisis celle que le sujet appelle.

## Les fondamentaux

1. **Une vraie question, posée tout de suite**, que le spectateur a besoin de fermer.
2. **La preuve se voit.** Une vraie pièce, un vrai lieu, un vrai essai, filmés avec un geste vivant. Jamais une capture de page web.
3. **La révélation avance par étapes** : chaque élément change ce qu'on croyait, et ouvre la question suivante.
4. **Ça concerne le spectateur** : il se reconnaît vite, par une personne, un animal ou un objet de son quotidien. Trois secondes de papiers seuls attirent les amateurs d'enquêtes, pas les clients.
5. **Quelque chose résiste** : une industrie, une habitude, une croyance, un oubli, ou le doute de celui qui enquête.
6. **Le produit est la réponse que l'enquête appelle.** Il entre quand elle a besoin de lui, souvent tard.
7. **Peu de pièces, vécues à fond.** La lecture fatigue : une ligne par pièce, dite par la voix.

**Des ressorts à choisir selon le sujet** : un titre d'enquête, une date ou une échéance, le « pourquoi maintenant », un sceptique qui pose les objections du spectateur, la mauvaise solution écartée avant la bonne, un essai daté, un tiers qui confirme. Deux ou trois suffisent.

## La matière

**Les faits viennent de la fiche** : études, chiffres, dates, brevets, noms, institutions, citations. Tu ne les inventes pas et tu ne fabriques pas de faux document présenté comme réel. C'est la force du format : le spectateur peut vérifier, et un seul faux détruit tout le reste. Vérifie chaque pièce à sa source avant d'écrire, et note la page.

S'il n'y a pas de vraies pièces, dis-le tout de suite et propose une docu-fiction, un drama, ou une enquête de terrain sur un fait vérifiable.

**La reconstitution** montre ce qu'aucune image n'a gardé. On la distingue des vraies pièces.

## Les voix, le son, l'image

Le traitement se choisit pour ce sujet. Le dossier sous une lampe, avec tic-tac, narrateur grave et cartons tapés à la machine, marche et se voit partout : ne le prends que s'il est le meilleur ici.

- **La voix** : une personne qui sait et que ça touche, jamais une voix de pub. Aucune phrase ne traîne.
- **Le son** raconte aussi : des bruits proches et vrais, un motif qui revient, un silence sur la pièce clé.
- **L'image** : une lumière, un grain et une façon de bouger propres à ce film. La reconstitution a son look à elle.
- **Les cartons**, s'il y en a : une idée à la fois (`carton.py`, effet machine à écrire avec `--machine`).
- **Les sous-titres** : en cartouche, dans le style du film. Ils ne recouvrent jamais la ligne à lire.

## Fabriquer

- **Les documents** : rends les vraies pages en haute définition et anime-les au montage (ffmpeg ou Remotion : perspective, dérive, surligneur calé sur la voix). Un générateur d'images ne recopie pas un document : il en change les mots.
- **Les mains et le décor** : Codex, puis Kling. La main se pose ou tourne une page ; l'objet imprimé bouge peu.
- Un dossier tourné dans un seul lieu garde un budget bas.

## Contrôler

- [ ] Chaque fait a sa source dans la fiche, chaque pièce montrée est réelle, chaque reconstitution se distingue.
- [ ] Chaque ligne surlignée est lisible, dite par la voix, et reste le temps de la lire.
- [ ] Un lecteur neuf dit très vite quelle est la question, et en quoi elle le concerne.
- [ ] À chaque étape, il dit ce qu'il croyait avant et ce qu'il croit maintenant.
- [ ] Le traitement est fait pour ce sujet, pas repris d'un autre docu.
- [ ] Le produit arrive quand l'enquête l'appelle, et il y répond.
- [ ] L'enquête ne sonne jamais comme une pub ; la fin, elle, appelle très fort.
