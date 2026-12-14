# Étape 7. La vidéo

L'animatique est validé : le film existe déjà, il reste à l'animer. On produit par paliers, pour que chaque remarque serve au palier suivant.

## Les paliers

1. **`lot-30s`** : 30 s de film finies, plans, son, musique et sous-titres compris. Par défaut les 30 premières secondes, hook retenu compris. Le lot fixe le look, les voix, le mixage, les sous-titres.
2. **`lot-1min`** : la minute suivante.
3. **`video`** : tout le reste, un agent par minute.

Une ad de moins de 45 s se livre en un seul lot. L'utilisateur peut demander d'aller plus vite. Chaque lot repasse la review complète, et ses remarques entrent dans le brief des lots suivants.

## Les plans muets : Kling v4, 720p

```bash
python3 $S/kling.py P03 --depart images/P03.png --fin images/P03-fin.png --prompt "…" --duree 4 --sortie video/P03.mp4
```

**Le prompt**, en anglais, en 2 à 5 phrases, tiré du plan du scénario enrichi : qui fait quoi, l'émotion sur le visage, ce que fait la caméra, ce qui vit autour.
- **Une action par plan**, qui commence et finit. Des verbes actifs, à vitesse naturelle. N'empile pas « slowly », « subtle », « gently » : tout se fige. « Static camera » et « nothing else moves » aussi.
- **La caméra, toujours écrite, en dernière phrase.** Sans elle, Kling avance vers le sujet : 22 clips sur 29 d'un long drama avançaient, jusqu'à ×1,5, et Charles l'a vu tout de suite (14/12/2026 : « 18min de zoom in ca risque d'être très mauvais a regarder »). Une minute de film varie : surtout fixe ou à l'épaule, parfois une glissade, une bascule, un recul ; une avancée seulement quand le plan la demande, jamais deux de suite. Ces phrases tiennent la caméra sans figer l'action (11 clips sur 11, avec un verbe d'action avant) : « Fixed camera, locked off on a tripod. », « Handheld camera that stays in place, with a light natural sway. », « The camera glides sideways to the right. », « The camera tilts down to follow her. », « The camera tracks backward in front of her as she walks. ». Après chaque lot : `camera.py video/lot-N/plan.json` mesure chaque clip et signale trop d'avancées.
- L'image de fin quand un visage se tourne, qu'un objet change de main, ou que l'état final compte. Sinon, l'image de départ seule.
- Plusieurs personnes dans un plan muet, c'est possible : chacune a son action et son émotion.
- **Durée : celle de la phrase plus 0,5 à 1 s.** Kling démarre souvent figé : entre à 0,2 s (`"entree": 0.2`) et coupe avant la fin.
- Le son de Kling est retiré par le script. Aucune conversion de couleur.

**Ce que Kling rate, et la parade**

| Il rate | À la place |
|---|---|
| Une main qui touche ou serre un objet (elle passe à travers) | l'objet déjà en main, ou la main qui s'en approche et la coupe |
| Un outil sur un visage, un bijou qu'on enfile | montrer l'avant, puis l'après |
| Un objet qui tombe | couper avant le sol, puis le visage de celui qui le voit tomber |
| Un personnage minuscule (il disparaît) | le cadrer plus grand |
| Un plan large à petits gestes (il fait photo) | une caméra qui glisse sur le côté |
| Une direction de regard | la fixer dans l'image de départ et l'image de fin |
| Un texte | l'avoir déjà dans l'image, net, sur un objet qui bouge peu ; ou le poser au montage |
| Bagues, bijoux, langue, silhouettes ajoutés | les chercher à l'image, plan par plan |

**Sur un échec** : regarde ce qui a cassé, change l'image de départ, l'action ou le cadrage. Deux échecs sur un même plan : change l'idée du plan. Jamais un troisième essai identique, jamais un autre modèle.

## Les plans parlés : HeyGen Avatar 6

```bash
python3 $S/heygen.py P04 --image images/P04.png --audio audio/P04.wav --prompt "…" --sortie video/P04.mp4
```

- **Une seule personne dans l'image, une seule bouche visible.** Pas de portrait au mur avec un enfant : refus.
- **La voix d'abord**, finie, coupée à la réplique, avec 0,4 s de silence à la fin. Un blanc trop long se raccourcit dans la voix avant de générer, jamais au montage.
- **Le prompt décrit le jeu en gestes concrets**, dans l'ordre du texte : « leans in, taps the table once, then looks down ». Ni la réplique entre guillemets, ni bijou nommé. Pour une personne calme ou une tête qui bondit : `--expression less`.
- Le personnage garde l'expression de l'image : une scène triste part d'un visage triste.
- **Au montage** : `"parle": true` (la cadence est gardée). Entre 0,04 s avant le premier mot, sors environ 0,06 s après le dernier. Un plan par idée : change de plan quand la personne a fini.
- Les mains se vérifient une à une ; si elles ratent, resserre le cadre.
- Un visage d'adulte stylisé (Pixar) est souvent refusé : voir `formats/cartoon-pixar.md`.

## Contrôler chaque plan, avant de le monter

`python3 $S/planche.py video/P03.mp4 validations/P03.jpg --fps 6 --w 320 --cols 6`, puis regarde chaque vignette : mains, visage contre la référence, objets qui se dédoublent, fond qui glisse, bouche qui parle dans un plan muet, début et fin figés. Le lip-sync se vérifie sur chaque réplique.

## Le son et le réalisme

- **`mixer.py`** : les voix alignées, la musique très bas, l'ambiance du lieu sous chaque scène, un bruitage par événement. Le même lieu garde la même acoustique d'un plan à l'autre.
- **Les voix alignées** (Charles, 14/12/2026 : « un vrai alignement audio pour une vraie cohérence globale auditive ») : toutes passent par la même chaîne (coupe-bas, compression douce), puis le filtre de leur lieu, puis le même niveau (±2 LU entre les phrases). Donne à chaque piste son personnage (`"qui"`) : `mixer.py` compare les personnages entre eux et signale celui qui sonne enregistré ailleurs, plus sourd ou plus brillant. Réécoute-le à côté des autres, égalise-le ou reprends-le. Une voix qui ne sonne pas comme les autres est un défaut, même quand chacune est belle seule.
- **La voix ne se coupe qu'entre deux phrases** (Charles, 14/12/2026 : « on coupe les audio si on le souhaite pour laisser de la trame visuelle, mais uniquement entre les phrases »). Pour laisser respirer l'image, coupe dans le silence après un point, jamais au milieu d'une phrase. `mixer.py` refuse une coupe dans un mot, et une voix qui s'arrête en pleine phrase sans que la suite vienne aussitôt.
- **La musique est calée sur les scènes** (Charles, 14/12/2026 : « elles ne doivent pas déborder n'importe comment sur les scènes ») : chaque morceau commence sur un moment choisi (une coupe, un mot, un geste) et finit sur une coupe de scène, fondu compris, ou à la fin du film. Jamais un morceau qui déborde de quelques secondes sur la scène suivante, ni qui commence juste avant une coupe. Donne `"plan"` dans `mix.json` : `mixer.py` refuse le débord, sauf s'il est voulu (`"debordement": "la raison"`).
- La voix qui raconte est proche et sèche ; les répliques sonnent dans leur lieu (`"filtre"`).
- « Trop propre » fait IA. Trouve l'imperfection qui va avec le style de cette ad (grain, micro-mouvement, lumière moins parfaite), par petites touches.
- `master.sh` amène le film à −16,5 LUFS, crête vraie sous −1,5 dBTP.

## Le rythme

Aucun temps mort, aucune phrase lente. Resserre les blancs, coupe chaque clip avant qu'il s'essouffle, fais tomber la coupe sur un mot ou un geste. Mieux vaut 52 s tendues que 60 s.

## Les sous-titres et les textes

- **En cartouche, grands** (84 px par défaut, davantage si la police est fine), **centrés à 40 % du bas**, sur deux lignes au plus.
- **Chaque cartouche se lit d'un bloc** (Charles, 14/12/2026 : « les cuts des ST doivent être cohérents pour la lecture »). Une phrase entière quand elle tient ; sinon des morceaux qui ont chacun leur sens, de longueur voisine, coupés à la ponctuation, sinon avant « et, mais, qui, que, parce que, quand ». Jamais après un article, une préposition, un pronom sujet ou un auxiliaire, jamais avant « pas » ou « plus », jamais entre un nombre et son unité ni entre un prénom et un nom, jamais un bout de phrase laissé seul. Le retour à la ligne dans une cartouche suit les mêmes règles. `blocs.py` coupe ainsi ; `sous_titres.py` signale une coupe qui casse la lecture (« À REVOIR ») : recoupe ou reformule à la main.
- **Un style par personne qui parle**, gardé d'un bout à l'autre. Contraste fort, aucune couleur néon, jamais la couleur du décor du plan.
- **Calés sur la voix au mot près**, à partir des heures de `transcrire.py`, par `blocs.py`. Un sous-titre apparaît avec son premier mot et part avec le dernier.
- Un visage ou un objet important passe avant : déplace la cartouche pour ce bloc (`"bas"`).
- **Aucun tiret dans les sous-titres**, ni dans le hook : ni —, ni –, ni - en début de réplique, entre deux mots ou entre deux nombres. À la place, une virgule, un point, ou rien (« 20 à 30 ans », pas « 20-30 ans »). Le trait d'union d'un mot composé (« peut-être », « est-ce ») reste. `blocs.py` remplace ceux de la transcription, et `sous_titres.py` refuse un cartouche qui en a encore (un bloc écrit à la main, un hook).
- **Les textes à l'écran** (carton, document, notification) suivent la vitesse de lecture : environ 24 caractères par seconde, 0,7 s au moins par ligne, jamais coupés avant la fin. La mention « histoire vraie » reste 3 s au moins : `sous_titres.py` et `monter.py` refusent moins (un carton de `carton.py` porte sa durée minimale).

## Les deux formats

`monter.py --format 4x5` recoupe le 9:16. Règle `haut_4x5` plan par plan quand une tête ou un objet se fait couper, et refais le calque de sous-titres au format 4x5. Regarde les deux versions en entier.

## La review d'un lot et du film

1. `controle.py` : format, cadence, son, images figées, noirs. `camera.py` : le mouvement de chaque clip, pas d'avancées en série. Les mesures éliminent une mauvaise vidéo, elles n'en valident pas une bonne.
2. **Le film sans le son**, sur une planche à 2 images par seconde, regardée vignette par vignette, puis les passages douteux à pleine cadence.
3. **Le juge audio, deux fois, sur le mixage complet** : questions neutres (« transcris ce que tu entends », « décris les voix, dans l'ordre »). Vérifie sur l'extrait isolé ce qui revient dans les deux.
4. Le regard neuf : un agent sans contexte regarde la planche et lit la transcription. Que comprend-il ? Où décroche-t-il ? Qu'est-ce qui fait IA ?

**Les critères**
- [ ] Chaque plan passé à la loupe ; visage, tenue, lieu et lumière raccord avec ses voisins.
- [ ] Aucune bouche qui parle sans voix, aucune voix sans la bonne bouche ; lip-sync juste.
- [ ] Rien de figé plus d'1,5 s sans que ce soit voulu ; aucun temps mort ; aucun ralenti non voulu.
- [ ] Voix claires et alignées (niveau, timbre, distance), coupées seulement entre deux phrases ; musique et ambiance sous elles, chaque morceau calé sur ses scènes ; aucun trou de son.
- [ ] Sous-titres justes, calés, coupés pour se lire, sans tiret, sans rien cacher d'important, dans les deux formats.
- [ ] Aucun prix. La fin appelle à l'action, à l'oral et à l'écrit.
- [ ] Le film colle à l'animatique validé, ou l'écart est dit.

**Montrer un lot** : son MP4, ouvert pour lui, avec une phrase et ce qu'il a coûté. Pour qu'il juge plan par plan, ou pour remontrer des plans repris : `valider_assets.py` avec les plans vidéo, l'image de départ en `reference`.

## Plusieurs agents : le brief d'un lot

Un agent par minute de film, chacun jusqu'à la fin d'une scène. Écris `video/brief-commun.md` une fois, puis `video/lot-N/brief.md` pour chacun.

```markdown
# Lot N : scènes X à Y, de 1:02 à 2:01
But : ces plans, animés, contrôlés, montés, au niveau du film entier.
À lire : fiche.md, decoupage/scenario-enrichi.md (les lieux, les personnages, les objets, les scènes X à Y, plans Pxx à Pyy),
         formats/<format>.md, references/7-video.md et review.md du skill, video/brief-commun.md.
Remarques de l'utilisateur à appliquer : …
Passation : plans voisins déjà montés, tenues, lumière, état des objets en entrant et en sortant.
Budget du lot : … $ (au plus une reprise par plan ; au-delà, tu t'arrêtes et tu me le dis).
Tu écris seulement dans video/lot-N/. Tu ne touches ni aux références, ni aux fichiers communs, ni au projet.json à la main.
Phase 1, gratuite : la liste des plans chiffrée, les prompts. Tu me l'envoies. Phase 2 après mon accord.
Rapport : plans faits, défauts trouvés et corrigés, doutes restants, dépense.
```

Relis chaque rapport, puis regarde les plans toi-même : un rapport n'est pas une preuve. Un seul rendu à la fois. À la fin, rends le film entier depuis 0:00 et refais la review sur le film entier : c'est aux jointures des lots que les défauts se cachent.
