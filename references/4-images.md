# Étape 4. Les images de chaque plan

On livre l'image de départ de chaque plan, hook compris, et l'image d'arrivée quand le geste l'exige. Tout est à 0 $ : c'est ici qu'on prend le temps, parce qu'un défaut d'image se paie ensuite en vidéo.

## Le découpage d'abord (`images/decoupage.md`)

Phrase par phrase, un plan par idée. Pour chaque plan :
- son numéro, sa phrase, sa durée ;
- ce qu'on voit, le cadrage, l'axe de caméra sur le plan du lieu ;
- qui est là, où, vers quel bord de l'image chacun regarde ;
- l'émotion de chacun à cet instant, d'après ce qu'il sait ;
- **l'action** : un geste qui commence et finit dans le plan ;
- l'outil : **HeyGen si on y parle (une seule personne dans l'image), Kling sinon**, ou un recadrage d'une image validée.

Vérifie qu'il n'y a **aucun temps mort** : une phrase longue reçoit plusieurs plans. Varie les tailles de plan. Une réplique se joue sur le visage qui la dit ; la réaction de l'autre est un plan à part, muet.

## Fabriquer les images

- **9:16**, l'essentiel dans la zone du 4:5 (les 285 px du haut et du bas tombent à la coupe), et la **bande des sous-titres libre** : de 51 à 66 % de la hauteur en partant du haut, les deux formats confondus. Ce qui compte tient donc entre 16 et 50 %, ou entre 67 et 84 %. Écris-le en pourcentages dans le prompt : « her face and both hands are entirely between 18% and 49% of the image height, measured from the top ».
- **L'image est l'instant 0 de l'action**, pas une pose.
- Chaque prompt reçoit : les références utiles (5 au plus), la phrase de lumière du lieu recopiée mot pour mot, ce qu'il y a derrière chaque personne, l'émotion jouée, l'action qui commence.
- **L'image d'arrivée est une retouche de l'image de départ**, seule en entrée : « This is an EDIT of the single reference image. Keep the image IDENTICAL and change ONLY … ». Demandée comme une image neuve, elle revient recadrée.
- Plusieurs plans dans le même axe : retouche de l'image validée de cet axe, pour garder le décor.
- Un plan se cherche d'abord dans un recadrage d'une image validée.
- **Un visage qui parlera** : de face ou de trois quarts, assez grand, la bouche fermée ou à peine ouverte, l'expression de la scène (HeyGen la garde), rien devant la bouche, les mains loin du visage ou hors champ.
- À éviter dès l'image, parce que la vidéo le casse : une main refermée sur de petits objets, deux mains qui se tiennent, un volant en gros plan, un personnage minuscule, un outil qui touche le visage, un texte à lire sur un objet qui bouge.

## Relire

C'est l'étape la plus exigeante. Suis la méthode « images » de [review.md](review.md) : image par image à 100 %, puis toutes les images d'une scène ensemble, puis deux passes Codex indépendantes, puis le test « est-ce que ça fait IA ? ».

## Les critères de la review

- [ ] Chaque main : cinq doigts, la bonne main au bout du bon bras (vérifiée par la géométrie, voir review.md).
- [ ] Chaque corps : deux bras, deux jambes ou cachés par le cadre, proportions justes, inclinaison naturelle, personne ne flotte.
- [ ] Même visage, même âge, même tenue, mêmes bijoux que la référence.
- [ ] Le lieu suit son plan : mêmes meubles, mêmes murs derrière les mêmes personnes, même lumière.
- [ ] Échelle juste de chaque objet et animal, la même d'un plan à l'autre.
- [ ] Textes lus lettre à lettre en zoom ; aucun texte parasite.
- [ ] Chaque émotion est celle de l'instant.
- [ ] L'essentiel tient dans le 4:5 et laisse la bande des sous-titres libre.
- [ ] Les images de suite, sans le son, racontent l'histoire.
- [ ] Les images du hook arrêtent le pouce, vues une seconde.

## Montrer

`valider_assets.py`, dans l'ordre du film, un groupe par scène : chaque image avec sa référence en incrustation, la phrase du plan en note, l'image d'arrivée juste après celle de départ. On ne refait que les invalidées, puis on remontre seulement celles-là, avec `avant` et `remarque`.
