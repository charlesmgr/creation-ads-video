# creation-ads-video

Un skill pour Claude Code ou Codex qui pilote la création d'ads vidéo Meta, du concept au MP4 : textes, découpage, références, images, animatique, vidéo, hook. L'agent fait les appels et relit, tu valides chaque étape.

## Installer

Il faut un Mac Apple Silicon, avec :
- **Claude Code** ou **Codex** (l'app ou le terminal) ;
- **Antigravity** (`agy`) et **Codex**, connectés à ton propre compte ;
- **ffmpeg, php, node, Pillow** ;
- **mlx-whisper**, dans son environnement Python.

Le dépôt est public : aucun compte GitHub n'est nécessaire pour l'installer.

```bash
git clone https://github.com/charlesmgr/creation-ads-video.git ~/.claude/skills/creation-ads-video
```

**Avec Codex**, qui lit ses skills dans `~/.agents/skills` : si le skill est déjà là pour Claude Code, un lien suffit, et les deux agents partagent le même dossier et la même mise à jour.

```bash
mkdir -p ~/.agents/skills && ln -s ~/.claude/skills/creation-ads-video ~/.agents/skills/creation-ads-video
```

Avec Codex seul, clone-le directement dans `~/.agents/skills/creation-ads-video`, et remplace `~/.claude/skills` par `~/.agents/skills` dans les commandes de cette page. Lance Codex en **accès complet** (`codex --sandbox danger-full-access`, ou le mode accès complet de l'app) : son bac à sable coupe sinon le réseau et les outils que les scripts appellent.

```bash
python3 -m venv ~/.venvs/mlx-asr && ~/.venvs/mlx-asr/bin/pip install mlx-whisper
```

## Mettre tes clés

Chacun utilise **ses propres clés**. Elles vivent hors du skill, dans un fichier que toi seul peux lire :

```bash
mkdir -p ~/.config/creation-ads-video && cp -n ~/.claude/skills/creation-ads-video/reglages.exemple.env ~/.config/creation-ads-video/reglages.env && chmod 600 ~/.config/creation-ads-video/reglages.env
```

```bash
open -e ~/.config/creation-ads-video/reglages.env
```

Remplis-le toi-même. Ne colle jamais une clé dans une conversation ni dans un fichier de ce dépôt. La clé ElevenLabs a besoin des permissions voix, bruitages et **Music Generation**.

## Vérifier

Gratuit, sans afficher aucune clé :

```bash
python3 ~/.claude/skills/creation-ads-video/scripts/acces.py
```

Ouvre ensuite une nouvelle session Claude Code ou Codex dans le dossier de ta marque, et dis par exemple : « on crée une ad voix off pour …, le concept c'est … ».

## Mettre à jour

```bash
git -C ~/.claude/skills/creation-ads-video pull
```

## Modifier

`SKILL.md` contient les règles fixes et le déroulé, `references/` une page par étape, `formats/` une page par format, `scripts/` les outils. Les règles sont des principes, jamais une trame ni un minutage : l'histoire vient du concept. Rien de propre à un poste, à un client ou à un compte n'entre dans le dépôt.
