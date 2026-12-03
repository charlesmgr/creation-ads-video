<?php
/**
 * Trouve une clé d'API sur ce poste. Aucune clé n'est écrite dans le skill.
 * Réservé aux scripts du skill (commun.py) : sans CREA_ADS_INTERNE=1 il refuse, pour qu'une clé ne finisse jamais dans un terminal ou une conversation.
 * Cherche dans l'ordre : la variable d'environnement, reglages.env, puis l'extension facultative cle.local.php (ces deux fichiers dans ~/.config/creation-ads-video/).
 * Sortie : JSON [{"source": "...", "cle": "..."}], de la préférée à la solution de repli. Les erreurs vont sur stderr.
 */
if (getenv('CREA_ADS_INTERNE') !== '1') { fwrite(STDERR, "Usage interne aux scripts : lancer plutôt acces.py\n"); exit(2); }
$service = $argv[1] ?? '';
$nom = ['fal' => 'FAL_KEY', 'elevenlabs' => 'ELEVENLABS_API_KEY', 'heygen' => 'HEYGEN_API_KEY', 'openrouter' => 'OPENROUTER_API_KEY'][$service] ?? null;
if (!$nom) { fwrite(STDERR, "service inconnu : $service\n"); exit(2); }
$conf = getenv('CREA_ADS_CONF') ?: getenv('HOME') . '/.config/creation-ads-video';
$cles = [];
if (getenv($nom)) $cles[] = ['source' => "variable $nom", 'cle' => getenv($nom)];
foreach (is_file("$conf/reglages.env") ? file("$conf/reglages.env") : [] as $l) {
    if (preg_match('/^\s*' . $nom . '\s*=\s*(\S+)/', $l, $m)) $cles[] = ['source' => 'reglages.env', 'cle' => trim($m[1], "'\"")];
}
if (is_file("$conf/cle.local.php")) $cles = array_merge($cles, (array) (require "$conf/cle.local.php"));
echo json_encode($cles);
