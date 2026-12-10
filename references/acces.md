# Les accès, les clés, les tarifs

Lance `python3 $S/acces.py` au début de chaque ad, et de nouveau avant une longue série : les soldes sont communs à toutes les sessions. Le test est gratuit et n'affiche aucune clé.

## Où sont les clés

Les scripts les lisent eux-mêmes (`cle.php`, appelé par `commun.py`). N'ouvre pas ces fichiers, ne copie aucune clé, ne l'affiche pas, ne l'écris dans aucun fichier du projet.

Elles se cherchent dans cet ordre :
1. la variable d'environnement : `ELEVENLABS_API_KEY`, `HEYGEN_API_KEY`, `FAL_KEY` (Kling), `OPENROUTER_API_KEY` (juges audio) ;
2. `~/.config/creation-ads-video/reglages.env`, rempli par l'utilisateur (modèle : `reglages.exemple.env`) ;
3. `~/.config/creation-ads-video/cle.local.php`, une extension facultative pour un poste où les clés sont déjà rangées ailleurs.

Antigravity et Codex ont leur propre connexion, sans clé. Une clé qui manque se demande à l'utilisateur, qui la met lui-même dans `reglages.env` ; ne prends pas celle d'une autre personne ni d'un autre projet.

**La musique demande la permission « Music Generation »** sur la clé ElevenLabs, à activer par l'utilisateur dans son tableau de bord. `acces.py` dit si elle y est. Sans elle, l'étape 4 avance sur le reste et la musique attend.

## Les outils locaux

- Antigravity : `~/.local/bin/agy` (`AGY_BIN`). Les textes, et les images quand l'ad l'a choisi.
- Codex : `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex` (`CODEX_BIN`). Les relectures, et les images quand l'ad l'a choisi (GPT).
- Whisper : `~/.venvs/mlx-asr` (`ASR_PYTHON`).
- ffmpeg, php, node, Pillow. Remotion, si besoin d'une animation que ffmpeg ne fait pas : le dossier donné par `REMOTION_KIT`.

Un outil rangé ailleurs se règle dans `reglages.env`, sous le nom entre parenthèses.

## Les tarifs (relevés en novembre et décembre 2026)

| Génération | Prix |
|---|---|
| Image par Codex ou Antigravity ; relecture par Codex ; texte par Antigravity ; transcription | 0 $ |
| Voix `eleven_v4` | 0,08 $ les 1 000 caractères |
| Musique `music_v2_5` | 0,15 $ la minute (`plan` gratuit) |
| Bruitage | 0,12 $ la minute |
| Kling v4, 720p | 0,157 $ la seconde |
| HeyGen Avatar 6, 1080p | 0,10 $ la seconde, silences compris |

Les tarifs bougent : compare le registre aux soldes réels à la fin de chaque étape, corrige avec `projet.py regler`, et mets à jour `TARIFS` dans `commun.py`.

**Repères pour annoncer un coût** : une minute de film neuf, 8 à 10 $ avec les reprises ; une intro violente de 10 à 15 s, environ 5 $ ; un long drama de 10 min bien préparé, 80 à 100 $ ; une version dans une autre langue, 10 à 25 $.

## Le budget

- Chaque script payant inscrit la dépense **avant** l'appel et refuse au-delà de l'enveloppe. Un appel raté et non facturé se remet à zéro dans le registre.
- Jusqu'à la validation de l'animatique : 3 $ en tout, 10 $ pour un drama (`projet.py init` le règle d'après le format). Au-delà, demande, puis `projet.py budget <total> "<ses mots>" --animatique <plafond>`.
- Avant l'étape 7, chiffre la vidéo entière depuis le bilan du scénario enrichi : secondes de Kling, secondes de HeyGen, plus 25 % de reprises. Si ça ne tient pas, dis-le à ce moment-là, avec deux choix : une enveloppe plus grande, ou des plans en moins.
- `--a-blanc` sur `kling.py` et `heygen.py` montre la requête et son prix sans rien envoyer.
- Une génération lancée est payée : son identifiant est noté, reprends-la au lieu de relancer.
