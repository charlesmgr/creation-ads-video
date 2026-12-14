# Étape 6. L'animatique

Le film entier en images fixes, à sa vraie durée, avec ses vraies voix, sa musique, ses bruitages et ses sous-titres. C'est le dernier moment où changer d'avis ne coûte presque rien. Il se juge comme un film.

## Le déroulé

1. **Les voix définitives**, une prise par scène. Puis `transcrire.py audio/x.mp3 audio/x.mots.json --langue fr --script textes/x.txt` (`.mots.json`, car `audio/x.json` garde déjà la fiche de la voix) : chaque mot est là, et l'heure de chaque mot est connue.
2. **Le rythme** : serre les silences entre les phrases (0,2 à 0,35 s, plus quand le silence joue). Deux tranches voisines se coupent au même point, au milieu d'un silence. Pour laisser respirer l'image, la voix ne se coupe qu'entre deux phrases, jamais au milieu (`mixer.py` le refuse). Whisper entend un mot commencer un peu tôt et finir un peu tôt : laisse une marge.
3. **Le plan de montage** (`animatique/plan.json`, lu par `monter.py`) : chaque plan en nombre entier d'images (25 par seconde), calé sur les mots. Le mouvement de chaque image se choisit d'après la scène : une poussée (`"zoom": [1.0, 1.06]`), un recul, une coupe sèche, l'immobilité. Le même zoom partout fait diaporama.
4. **Les actions se voient** : pour un geste important, monte l'image de départ puis l'image d'arrivée. Un plan de plus d'1,5 s sans rien qui bouge est trop long, sauf une immobilité voulue.
5. **Le mixage** (`mix.json`, lu par `mixer.py`) : les voix, la musique très bas, l'ambiance du lieu, les bruitages aux bonnes images. Donne-lui `"plan"` (le plan de montage) et le personnage de chaque voix (`"qui"`) : il aligne les voix, signale celle qui sonne à part, refuse une phrase coupée en son milieu et une musique qui déborde sur une scène.
6. **Les cartouches** : `blocs.py` découpe chaque réplique transcrite et la pose à son heure dans `blocs.json`, que lit `sous_titres.py`. Choisis les couleurs de chaque style, ajoute le hook à la main, relis chaque coupe : chaque cartouche et chaque ligne se lisent d'un bloc. Les cartons plein écran se font avec `carton.py` et se montent comme un plan. Les règles : les sous-titres dans [7-video.md](7-video.md).
7. `monter.py`, `master.sh`, `controle.py`, dans cet ordre.

```bash
python3 $S/mixer.py animatique/mix.json audio/mix.wav
python3 $S/blocs.py audio/P01.mots.json animatique/blocs.json --style marie --debut 4.36
python3 $S/sous_titres.py animatique/blocs.json animatique/st-9x16.mov --format 9x16 --duree 62.4
python3 $S/monter.py animatique/plan.json animatique/brut.mp4 --format 9x16
bash $S/master.sh animatique/brut.mp4 animatique/animatique-9x16.mp4
python3 $S/controle.py animatique/animatique-9x16.mp4 --format 9x16
```

**Budget : 3 $ d'API au plus depuis le début de l'ad, 10 $ pour un drama**, essais de voix et musique compris. Ni Kling ni HeyGen à ce stade. Si un plan ne peut vraiment pas se juger en fixe (le hook, souvent), demande à l'utilisateur, puis passe `--derogation "ses mots"`.

## Les critères de la review

- [ ] **Sans le son**, un lecteur qui ne sait rien raconte l'histoire et dit ce qu'on vend.
- [ ] **Sans l'image**, l'histoire se suit aussi.
- [ ] Rien n'est figé plus d'1,5 s sans que ce soit voulu ; ça ne ressemble pas à un diaporama.
- [ ] Aucun temps mort, aucune phrase lente, aucun mot manquant.
- [ ] Chaque plan montre ce que sa phrase dit, au moment où elle le dit.
- [ ] La musique et les silences suivent l'histoire, et ne gênent jamais une voix ; chaque morceau est calé sur ses scènes, sans déborder.
- [ ] Les voix sonnent comme un seul film : même niveau, même timbre, même distance ; aucune phrase coupée en son milieu.
- [ ] Chaque texte se lit en entier, au rythme de l'œil ; chaque cartouche est coupée là où la lecture respire ; l'« histoire vraie » ne passe pas vite.
- [ ] Le hook donne envie de rester ; la fin donne envie de cliquer.
- [ ] La durée est celle prévue.

## Montrer

Le MP4 en 9:16, en grand, avec une phrase. Joins **le chiffrage de la vidéo** : secondes de Kling, secondes de HeyGen, reprises comprises, total de l'ad. L'accord de l'utilisateur vaut pour l'animatique et pour cette liste.
