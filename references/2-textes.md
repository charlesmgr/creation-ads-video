# Étape 2. Les textes

On livre un texte qui se lit d'une traite, 5 à 10 hooks, et la fin. Antigravity écrit ; toi, tu prépares, tu annotes et tu juges. Tu ne réécris pas à sa place : deux plumes dans un même texte s'entendent.

## Le déroulé

1. **Le brief** (`textes/brief-1.md`). Antigravity ne sait rien et ne se souvient de rien : chaque tour reçoit un brief complet. Mets-y la fiche, les trois ou quatre ressorts du format qui portent ce texte (jamais toute la liste, ni un minutage), la question de l'histoire et celle que le spectateur emporte au clic, la durée et le nombre de mots, les faits autorisés, deux ou trois phrases dans le ton voulu, et ce que tu attends en sortie.
2. `python3 $S/ecrire.py textes/brief-1.md textes/v1.md`, en arrière-plan (parfois plus de 10 min).
3. **Deux lectures séparées** : la tienne, et celle de Codex (`relire.py consigne.md validations/texte-v1 --texte textes/v1.md`). Chacune annote, phrase citée à l'appui. Tu tries : garde ce qui sert l'ad, écarte le reste.
4. **Le tour suivant** : le brief, le texte, les annotations retenues. Antigravity réécrit lui-même. Deux ou trois tours suffisent ; s'il tourne en rond, c'est le brief ou le concept qui cloche.
5. **La lecture à froid** : un agent qui n'a rien lu d'autre reçoit le texte seul et répond : que se passe-t-il, à qui, pourquoi, qu'est-ce qu'on vend, où as-tu décroché, est-ce que tu irais voir ?
6. Tu montres le texte, tel quel.

## Un texte fourni par l'utilisateur

Son texte remplace l'écriture : pas de brief pour l'histoire, pas d'autres histoires. C'est la référence.

1. L'original reste intact dans `fourni/` ; tu travailles sur `textes/v1.md`.
2. **Comprends-le en réalisateur** : qui sont les personnages, où et quand, ce que chaque scène change, qui parle à qui, ce qu'on vend. Déduis le format (joué, raconté, voix off…) et la durée : le temps de parole (mots ÷ 2,6), plus les actions muettes. Lis le fichier de ce format.
3. **Les critères d'abord**, en oui / non (`textes/criteres.md`) : ceux de la review plus bas et ceux du « Contrôler » du format. Puis la lecture à froid (les questions du point 5) et celle de Codex. Elles repèrent ce qui affaiblit son histoire, sans la ramener vers une autre forme : un critère pensé pour un film de 5 min ne s'applique pas tel quel à une ad de 45 s.
4. **Montre-lui le bilan**, court, comme le dit SKILL.md (« Arriver avec du travail déjà fait ») : ce qui bloque, ce qui coûtera cher, trois suggestions au plus. Chaque point cite la phrase et propose une solution.
5. **Ses décisions** : une retouche qu'il dicte ou accepte, tu l'appliques mot pour mot. Une réécriture plus large passe par Antigravity, avec son texte, ses décisions, et la consigne de ne rien changer d'autre ; compare ensuite les deux versions phrase à phrase : aucun autre mot n'a bougé.
6. **Après ses décisions, ce qui manque**, écrit depuis son texte et montré à part, sous lui : les hooks (leur brief suit [7-hook.md](7-hook.md) ; 5 à 10, 3 gardés), la fin si elle n'appelle pas assez fort (pour une drama de voyance, celle de [drama-voyance.md](../formats/drama-voyance.md)), la forme de l'« histoire vraie ». Un hook se place devant son ouverture ; il ne la remplace que s'il le choisit.
7. `textes/final.md` : son texte avec ses décisions, puis les hooks retenus.

## Ce qui fait un bon texte

**La structure** (elle naît du concept ; ces points servent à relire, pas à remplir un plan)
- **Quelque chose à attendre dès le début, une tension qui monte, une fin qui paie.** Une révélation est précise et propre à cette histoire, jamais un trait qui vaut pour tout le monde.
- **Le test des enchaînements** : écris les scènes en colonne ; entre deux, on doit pouvoir glisser « mais » ou « donc », jamais « et puis ». C'est un test pour toi, pas des mots à écrire : donné tel quel à Antigravity, il remplit le texte de « donc ». La boucle suivante s'ouvre avant que la précédente se ferme. Les relances sont fréquentes (souvent toutes les 8 à 12 s dans une ad courte) ; c'est le lecteur à froid qui dit si ça tient, pas le chronomètre.
- **Si l'ad raconte une histoire** : quelqu'un à qui on tient et qui peut tout perdre, un choix qui coûte, un dosage de ce que le spectateur sait ou ignore, une surprise qui paraît ensuite inévitable. Prends les ressorts qui servent, pas tous.
- **Le contexte est clair tout de suite** : qui, où, quand, quel lien entre les gens. Chaque étape est posée, chaque action est montrée, chaque réaction a sa cause. Rien n'arrive sans raison.
- **Le produit compte vraiment.** Retiré, l'histoire ne tient plus, et un geste à l'image montre ce qu'il change.
- **L'envie se plante avant la fin** : une scène où le produit change un moment de la vie de la personne, avec ses sensations. Sans elle, l'appel le plus fort tombe à plat.
- Peu d'événements, chacun vécu. Pour mieux raconter, retire une scène ; n'allonge pas.

**La langue**
- **Le test de chaque phrase : est-ce qu'une vraie personne dirait ça, à voix haute, dans cette situation ?** Sinon, elle saute.
- Des gens précis, avec leur façon de parler. Des gestes qu'on ferait vraiment.
- Pas de tics d'IA : « ce n'est pas X, c'est Y », « pas de X, pas de Y, juste Z », les listes de trois adjectifs, les phrases-slogans en rafale, les questions rhétoriques à la chaîne, « et le plus fou, c'est que… ».
- Des phrases cousues entre elles, un seul temps de récit, des détails concrets (« la première nuit entière depuis mars »).
- Écrit directement dans la langue de l'ad, et relu par un lecteur qui se place en natif du pays, à l'âge de la cible. N'exclus personne sans raison : on parle à la situation que vit une grande part de la cible.

**La durée**
- **2,5 à 2,7 mots par seconde** dans une voix vivante. Une minute : 150 à 160 mots. L'espagnol, l'allemand et le portugais prennent 5 à 15 % de plus.
- Si c'est trop long, des mots partent. On n'accélère pas une voix pour faire entrer un texte.

**L'histoire vraie** (dès qu'on raconte) : décide où elle se dit. Une phrase du narrateur, un texte discret pendant le hook, un carton, ou une forme trouvée pour cette ad. Elle doit faire monter la tension, pas s'excuser.

## Le hook, dès maintenant

Fais écrire **5 à 10 hooks**, chacun avec : le texte à l'écran (5 à 8 mots environ, 2 lignes de 16 caractères, en une ou deux cartouches), la phrase dite s'il y en a une, et l'image en mouvement des premières secondes. Les règles et les tests sont dans [7-hook.md](7-hook.md) : lis-le avant d'écrire le brief. Garde 3 hooks vraiment différents et dis lequel tu retiendrais.

## La fin

C'est là que la tension retombe et que les gens partent. Deux choses sont fixes : **elle appelle très fort à l'action**, et elle ne dit aucun prix. Sa forme s'invente pour cette ad : elle peut faire rire, retourner l'histoire, finir sur un silence, s'adresser au spectateur, laisser une question ouverte.

Ce qui aide souvent :
- partir de l'émotion du pic, sans commentaire ni morale ;
- une offre dite avec les mots de l'ad, pas ceux d'une pub ;
- un geste clair, une raison d'y aller maintenant, et un désir qui monte au lieu de retomber ;
- une dernière image qu'on a envie de vivre, avec l'appel écrit ;
- une coupe nette.

Si l'appel de fin est le moment le plus tiède du texte, il se réécrit.

## Les critères de la review

- [ ] Lu à froid, le lecteur raconte l'histoire sans erreur et sait ce qu'on vend.
- [ ] Chaque phrase passe à voix haute ; aucun tic d'IA.
- [ ] Chaque réaction a sa cause, chaque fait montré a sa raison.
- [ ] Le produit compte vraiment dans ce qui arrive.
- [ ] La promesse du hook est tenue, et le hook se comprend sans rien savoir.
- [ ] Le nombre de mots donne la durée prévue, à 5 % près.
- [ ] Les situations qui touchent à la loi, à la médecine ou à un métier sont crédibles pour quelqu'un du métier.
- [ ] Aucun prix. Les chiffres, études, personnes réelles et ingrédients viennent de la fiche.
- [ ] La notion d'histoire vraie est là (si on raconte).
- [ ] La fin donne envie, dit quoi faire, et coupe.

## Montrer

Le texte qui se lit d'une traite, ses répliques en clair, les 3 hooks à la fin. Pas de tableau, pas de commentaire. Une ligne dessous : nombre de mots, durée, coût de l'étape suivante. Le découpage technique attend son accord.

Une fois validé, copie le texte et les hooks retenus dans **`textes/final.md`** : toutes les étapes et tous les agents partent de ce fichier.
