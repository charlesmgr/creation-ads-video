# Format : cartoon et Pixar

De l'animation assumée, dans n'importe quel style : 2D, 3D, pâte à modeler, papier découpé, marionnettes… Elle montre l'impossible, fait rire ou pleurer, et rend un mécanisme limpide. De 35 s à 3 min, plus si l'histoire est un vrai drama (lis alors aussi [drama.md](drama.md)).

Ces règles priment sur les fichiers d'étapes. **L'ultra-réalisme ne s'applique pas à l'image**, mais il reste pour les voix, les ambiances et les bruitages : c'est ce qui donne de la chair au dessin.

## Les fondamentaux

1. **Profite de l'impossible.** Si la scène peut se filmer en vrai à l'identique, l'animation ne sert à rien : change d'échelle, de monde, de point de vue.
2. **Un personnage qui veut quelque chose et qui a un défaut.** Un objet ou un animal devient attachant par ce qu'il désire et ce qu'il rate, pas par ses grands yeux.
3. **Une règle du monde, claire et drôle ou cruelle**, qu'on comprend en une image et qui se retourne à la fin.
4. **Le spectateur est concerné vite.** Il aime son chat, pas la vitamine E : le vrai bénéficiaire n'est jamais loin.
5. **L'émotion est vraie**, même quand le monde est absurde. Les meilleurs moments se jouent sans un mot.
6. **Le produit a sa place dans ce monde**, et on le voit en vrai au moins une fois.

**Des façons de raconter, parmi d'autres** : un objet, un ingrédient ou un méchant qui parle de lui ; un petit film muet ; une aventure, une enquête, une casse ; une chanson ; un faux documentaire ; un conte qui tourne mal. « Je suis ton X, et… » marche, et se voit partout : ne le prends que s'il sert vraiment ce concept.

**Des ressorts à choisir** : le méchant qui raconte et supplie de ne pas cliquer ; des ingrédients qui échouent seuls puis font équipe ; la rupture de style, où l'image devient réelle quand le fait est réel. Les faits viennent de la fiche, et une vraie personne de la marque se montre en vrai.

**« Histoire vraie »** : si l'ad raconte une histoire, la notion y est, sous la forme qui va avec ce monde (une rupture de style, une phrase, un texte).

**Le rythme** suit l'histoire : une idée par plan, des plans souvent courts, et un gag ou une émotion qui a sa seconde de silence.

## Dessiner le monde

1. **Pense toute la scène dans ce style.** On ne décalque pas une version réaliste, et on ne donne jamais une photo en référence : elle tire tout vers la photo. Le spectateur doit voir une vraie différence.
2. **Les fiches d'abord**, validées à l'étape 4 : chaque personnage (face, trois quarts, profil, dos, quatre expressions, échelle à côté des autres), chaque lieu, chaque objet. Formes, couleurs, matières, lumière propres à cette ad.
3. **La fiche « canon » du visage** (yeux, nez, bouche, sourcils, proportions, marques) se vérifie plan après plan : le même visage du début à la fin.
4. **Un style net et nommable par ses qualités** : volumes, matières, palette, lumière de cinéma. Ne cite ni studio, ni film, ni artiste dans les prompts, et ne copie aucun personnage connu : le style s'écrit en mots, et le nôtre doit se reconnaître.
5. **Chaque lieu et chaque objet à deux faces** (une porte, une boîte) se fixe des deux côtés dans la même fiche.
6. Les mains se vérifient par la géométrie, comme ailleurs ; trois ou quatre doigts, c'est un choix du style, le même partout.

## Faire parler

- **Le plus sûr à fabriquer** : une voix off sur l'action, bouche fermée, et une parole à l'image seulement aux moments clés. Un film joué en répliques, ou sans un mot, est possible aussi.
- **Une réplique se joue sur le personnage qui la dit**, seul dans son plan.
- **HeyGen refuse souvent un visage d'adulte stylisé.** La méthode qui marche : un clip Kling du personnage, avec l'expression de la scène et la bouche au repos, puis la synchro des lèvres sur ce clip (`fal-ai/sync-lipsync/v3`, environ 8 $ la minute). Elle ne refait que la bouche. Il n'y a pas de script pour elle : annonce le coût, inscris la dépense, lis la clé par `commun.py`, et teste-la sur le plan le plus court.
- Un objet ou un animal peut aussi parler sans lèvres : sourcils, corps, rythme. Décide-le dans la fiche du personnage.

## Animer

- Kling v4 aime ces images, mais **fait disparaître les petites silhouettes** et déforme les objets qu'on ouvre : cadre plus grand, montre l'objet déjà ouvert.
- Des gestes francs, une anticipation, une réaction. Un personnage immobile redevient une image.
- La caméra vit : travelling, plongée, contre-plongée. C'est l'avantage du format.

## La musique et le son

Une musique choisie pour ce monde, chantée si l'ad le veut. Des bruitages précis et proches, posés sur les gestes. Une voix de caractère, jamais une voix de pub.

## Penser en série

Le format s'use vite. Prévois dès le départ deux ou trois épisodes qui partagent le monde et changent de narrateur, de hook et de couleur.

## Contrôler

- [ ] Cette histoire n'aurait pas la même force en images réelles.
- [ ] Un lecteur neuf dit ce que veut le personnage, la règle du monde, et en quoi ça le concerne.
- [ ] Chaque visage est comparé à sa fiche canon, plan après plan.
- [ ] Aucune référence photo n'a servi aux plans animés ; aucun personnage ou style de studio reconnaissable.
- [ ] S'il y a une rupture de style, elle tombe sur un vrai fait de la fiche et se comprend sans explication.
- [ ] Le produit réel est montré en vrai.
- [ ] Chaque réplique est sur le bon personnage, seul dans son plan.
- [ ] Sans le son, on comprend l'histoire, ce qui change, et quoi faire à la fin.
