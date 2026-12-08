# Étape 2. Les textes

On livre un texte qui se lit d'une traite, 5 à 10 hooks, et la fin. Antigravity écrit ; toi, tu prépares, tu annotes et tu juges. Tu ne réécris pas à sa place : deux plumes dans un même texte s'entendent.

## Le déroulé

1. **Le brief** (`textes/brief-1.md`). Antigravity ne sait rien et ne se souvient de rien : chaque tour reçoit un brief complet. Mets-y la fiche, les trois ou quatre ressorts du format qui portent ce texte (jamais toute la liste, ni un minutage), la question de l'histoire et celle que le spectateur emporte au clic, la durée et le nombre de mots, les faits autorisés, le temps de base du récit et l'emploi des autres temps (« La langue », plus bas), deux ou trois phrases dans le ton voulu, et ce que tu attends en sortie.
2. `python3 $S/ecrire.py textes/brief-1.md textes/v1.md`, en arrière-plan (parfois plus de 10 min).
3. **Deux lectures séparées** : la tienne, et celle de Codex (`relire.py consigne.md validations/texte-v1 --texte textes/v1.md`). Chacune annote, phrase citée à l'appui. Tu tries : garde ce qui sert l'ad, écarte le reste.
4. **Le tour suivant** : le brief, le texte, les annotations retenues. Antigravity réécrit lui-même. Deux ou trois tours suffisent ; s'il tourne en rond, c'est le brief ou le concept qui cloche.
5. **La cohérence, jusqu'à zéro** : quand l'histoire est posée, la boucle de « La cohérence » (plus bas) tourne jusqu'à ce qu'aucune incohérence ne reste. Le texte n'est pas montré avant.
6. **La lecture à froid** : un agent qui n'a rien lu d'autre reçoit le texte seul et répond : que se passe-t-il, à qui, pourquoi, qu'est-ce qu'on vend, où as-tu décroché, est-ce que tu irais voir ?
7. Tu montres le texte, tel quel.

Le script, écrit ensuite dans la langue de l'ad, repasse la même boucle (« Le script », plus bas).

## La cohérence : relire, faire corriger, recommencer

Une seule incohérence suffit pour que le spectateur ne croie plus à rien : un âge qui ne colle pas, quelqu'un qui agit contre ce qu'il sait, une prédiction qui ne reprend plus ses mots. Antigravity écrit vite et laisse des trous. **Toi, tu les trouves ; lui, il les corrige**, tour après tour, jusqu'à ce qu'il n'en reste aucun.

**Ce qui est une incohérence**
- deux phrases qui se contredisent ;
- un fait, une décision ou un changement de camp sans cause ;
- une chose plantée qui ne revient jamais (des relevés trouvés, puis oubliés), ou qui revient sans avoir été plantée ;
- un passage que le lecteur à froid comprend de travers ;
- un temps qui change sans raison : deux temps de base pour les mêmes faits, un événement à l'imparfait, un avant raconté sans plus-que-parfait (« La langue », plus bas).

Le reste (une héroïne passive, une scène molle) n'en est pas : il va aux annotations du tour suivant (« Le déroulé », point 4), pas dans cette boucle.

**Les fichiers d'un tour.** Un tour relit une version et produit la suivante : `textes/v2.md` → `validations/coherence-v2.md` (les lectures et le tri) → `textes/brief-v3.md` → `textes/v3.md`.

**1. La consigne de Codex** (`textes/consigne-coherence.md`), écrite avant ta lecture, pour que rien de ce que tu trouves n'y passe. Elle donne :
- le format et le genre, et ce qui n'est pas un défaut dans ce genre (une voyante qui voit juste) ;
- les familles du registre ci-dessous, sans exemple tiré de ce texte ;
- la demande : pour chaque incohérence, les phrases exactes qui se contredisent, ou la phrase sans cause.

Elle sert à tous les tours.

**2. Le registre** (`textes/coherence.md`) : ce que le texte pose, et seulement ce qu'il pose. Tire-le du texte, jamais de ta mémoire du brief. Range-le par famille. Chaque ligne dit sa scène et cite la phrase. Ce que le texte ne dit pas s'écrit « non dit ».
- **Le temps** : le jour, la saison, l'heure de chaque scène ; le temps écoulé entre deux scènes ; les âges et ce qu'ils entraînent.
- **Les chiffres** : les sommes, les durées, les quantités, chaque fois qu'ils reviennent.
- **Qui sait quoi** : à chaque scène, ce que chaque personnage sait, et depuis quand. Ce que le spectateur sait.
- **Pourquoi chacun agit** : la raison de chaque décision, de chaque aveu, de chaque changement de camp.
- **Les lieux et les objets** : où est chacun ; l'état de chaque objet (perdu, rendu, cassé) et qui l'a.
- **Les noms et la façon de parler** : les prénoms, les liens, qui tutoie qui ; deux prénoms qui se confondent à l'oreille.
- **Ce qui est planté, et où ça paie** : chaque promesse, prédiction ou détail montré. Les phrases miroirs et les échos, mot pour mot.
- **Les temps des verbes** : le temps de base de chaque couche (le récit, le retour à aujourd'hui, les répliques) ; chaque changement, avec sa phrase et sa raison.
- **Les métiers** : les gestes de la loi, de la médecine, de l'entreprise, dans le bon ordre et avec les bons mots. Ceux du pays où se passe l'histoire ; s'il n'est pas dit, ceux du pays de l'ad.

Dans une drama, le registre est un fichier à part. Il reprend la bible (`textes/bible.md`) et la précise scène par scène.

**3. Trois lectures séparées**
- **La tienne**, scène par scène, contre le registre.
- **Celle de Codex**, deux passes : `python3 $S/relire.py textes/consigne-coherence.md validations/codex-coherence-v2 --texte textes/v2.md`. Ne lui donne ni ton registre, ni ce que tu as trouvé.
- **Un lecteur à froid neuf** : un agent qui n'a rien lu. Colle-lui le texte dans son message, sans chemin de fichier (il irait lire le registre à côté). Demande-lui de raconter, scène par scène, ce qui se passe, quand et combien de temps après la scène d'avant, ce que chacun sait, et pourquoi chacun agit ainsi. Il note chaque endroit où il hésite ou où quelque chose ne colle pas. C'est un autre lecteur que celui du point 6 du « Déroulé ».

**4. Le tri** (`validations/coherence-v2.md`) : les trois lectures, puis chaque signalement vérifié sur les phrases citées, dans une de trois cases.
- **Retenu** : il entre dans la liste.
- **Écarté** : faux, avec la preuve.
- **Hors cohérence** : vrai, mais ailleurs (voir plus haut).

**5. Le brief de correction** (`textes/brief-v3.md`). Antigravity ne se souvient de rien. Il reçoit :
- le dernier brief complet, celui qui a donné cette version, et le texte entier ;
- ce que la correction doit garder : l'histoire choisie, les décisions de l'utilisateur, les miroirs, la durée cible de la fiche ;
- la liste numérotée : pour chaque point, les phrases exactes, ce qui cloche, et une piste si tu en vois une (il trouve sa solution) ;
- la consigne : corriger ces points, rien d'autre. Si une cause ajoutée allonge le texte, couper ailleurs, et dire pourquoi. Rendre le texte entier, puis, après une ligne `--- CHANGEMENTS ---`, ce qu'il a changé pour chaque point et chaque coupe.

Puis `python3 $S/ecrire.py textes/brief-v3.md textes/v3.md` : le texte va dans `v3.md`, ses changements dans `v3.changements.md`.

**6. Le contrôle du tour**
- Compare les deux versions phrase à phrase : chaque point est réglé, et rien d'autre n'a bougé, sauf les coupes annoncées.
- Vérifie la durée sur les mots dits à voix haute. Le compte de `ecrire.py` inclut les titres.
- Mets le registre à jour.
- Les trois lectures repassent sur le texte entier, avec un lecteur à froid neuf : une correction en casse souvent une autre.
- `python3 $S/projet.py review textes "cohérence v2 → v3 : 4 retenues, 4 corrigées"`.

**7. Jusqu'à zéro.** La boucle s'arrête quand un tour complet (ta lecture, les deux passes de Codex, un lecteur à froid neuf) ne retient plus aucune incohérence. Un point qui résiste trois tours vient du brief ou de l'histoire : fais réécrire la scène entière, revois l'ordre, ou montre-le à l'utilisateur avec deux solutions.

**En voyance** ([drama-voyance.md](../formats/drama-voyance.md)) : la séance fait foi, et les échos en sont des tranches mot pour mot. La cause ajoutée à un rebondissement ne prend jamais la victoire à la voyante : ce qui arrive de bien réalise toujours ce qu'elle a dit.

**Ce que la boucle a trouvé sur un vrai drama** (MADAME DELMAR, 18/11/2026) :
- trois échos de la voyante qui ne reprenaient plus ses mots ;
- un personnage qui change de camp sans plus aucune raison ;
- des associés qui ont vu le vol à l'écran, et votent pour le voleur ;
- un enfant déjà né à la signature d'après la chronologie (ventre rond en octobre), dont on dit qu'il « ne portera jamais le nom » ;
- deux annonces qui se contredisent (« pour une courte durée », puis « je me trompais »).

## Le script

Le script est le texte dans la langue de l'ad, celui que les voix disent. Au-delà de 3 min, il part du récit validé ; en dessous, le texte unique est déjà le script. Il passe la boucle de cohérence avec deux familles en plus :
- **la fidélité au récit**, quand il en a un : chaque événement, chaque fait, chaque phrase miroir, chaque écho mot pour mot ; rien d'inventé, rien de perdu. Seuls changent les mots qui ne se disent pas dans cette langue ;
- **ce que seul un script montre** : qui est à l'image, où, et ce qu'il tient ; qui parle à qui ; une voix et une balise pour chaque réplique ; les temps justes dans cette langue, sans changement que le récit n'a pas.

Le registre du récit sert au script. Le brief de correction donne à Antigravity le récit validé, le script et la liste.

## Un texte fourni par l'utilisateur

Son texte remplace l'écriture : pas de brief pour l'histoire, pas d'autres histoires. C'est la référence.

1. L'original reste intact dans `fourni/` ; tu travailles sur `textes/v1.md`.
2. **Comprends-le en réalisateur** : qui sont les personnages, où et quand, ce que chaque scène change, qui parle à qui, ce qu'on vend. Déduis le format (joué, raconté, voix off…) et la durée : le temps de parole (mots ÷ 2,6), plus les actions muettes. Lis le fichier de ce format.
3. **Les critères d'abord**, en oui / non (`textes/criteres.md`) : ceux de la review plus bas et ceux du « Contrôler » du format. Puis la lecture à froid (les questions du point 6) et celle de Codex, et les lectures de « La cohérence » (le registre et ses trois lectures). Elles repèrent ce qui affaiblit son histoire, sans la ramener vers une autre forme : un critère pensé pour un film de 5 min ne s'applique pas tel quel à une ad de 45 s.
4. **Montre-lui le bilan**, court, comme le dit SKILL.md (« Arriver avec du travail déjà fait ») : ce qui bloque, ce qui coûtera cher, trois suggestions au plus. Chaque point cite la phrase et propose une solution. Les incohérences sont toutes listées, à part des trois suggestions, chacune avec ses deux phrases.
5. **Ses décisions** : une retouche qu'il dicte ou accepte, tu l'appliques mot pour mot. Une réécriture plus large passe par Antigravity, avec son texte, ses décisions, et la consigne de ne rien changer d'autre ; compare ensuite les deux versions phrase à phrase : aucun autre mot n'a bougé. Les corrections d'incohérences qu'il accepte suivent la boucle de « La cohérence », jusqu'à zéro. Ce qu'elle change de plus que ce qu'il a accepté lui est montré.
6. **Après ses décisions, ce qui manque**, écrit depuis son texte et montré à part, sous lui : les hooks (leur brief suit [8-hook.md](8-hook.md) ; 5 à 10, 3 gardés), la fin si elle n'appelle pas assez fort (pour une drama de voyance, celle de [drama-voyance.md](../formats/drama-voyance.md)), la forme de l'« histoire vraie ». Un hook se place devant son ouverture ; il ne la remplace que s'il le choisit.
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
- Des phrases cousues entre elles, des détails concrets (« la première nuit entière depuis mars »).
- **Les temps, justes et tenus du début à la fin.** On n'alterne jamais au hasard entre passé simple, passé composé, imparfait et présent. Le texte choisit un temps de base pour raconter, et chaque autre temps a son emploi :
  - **le temps de base** porte les événements, ce qui arrive et fait avancer. Ce qui se dit à voix haute raconte au passé composé ou au présent. Le passé simple sonne écrit : il va au récit qui se lit comme une nouvelle, ou à un conteur, et alors pour tous les événements ;
  - **l'imparfait** porte le décor, les états, les habitudes, ce qui dure ; jamais l'action qui fait avancer (« Il signait. » pour « Il a signé. ») ;
  - **le plus-que-parfait** dit ce qui était arrivé avant le moment raconté (« tout ce qu'elle m'avait annoncé est arrivé ») ; dans un récit au présent, c'est le passé composé ;
  - **le conditionnel** dit l'avenir vu du passé (« elle m'a dit qu'il viendrait ») et ce qui n'a pas eu lieu (« j'aurais signé ») ;
  - **les répliques** sont au temps de celui qui parle, dans sa scène : ce n'est pas un changement.

  Changer de temps de base demande une raison qu'on entend : le narrateur revient à aujourd'hui (« Aujourd'hui, je… »), un souvenir s'annonce, le présent saisit le pic exprès. Jamais deux temps de base pour les mêmes faits. Dans une autre langue, la même rigueur avec ses temps à elle (en allemand, le Perfekt à l'oral ; en espagnol, l'indefinido et l'imperfecto à leur place) : le lecteur natif les vérifie.
- Écrit directement dans la langue de l'ad, et relu par un lecteur qui se place en natif du pays, à l'âge de la cible. N'exclus personne sans raison : on parle à la situation que vit une grande part de la cible.

**La durée**
- **2,5 à 2,7 mots par seconde** dans une voix vivante. Une minute : 150 à 160 mots. L'espagnol, l'allemand et le portugais prennent 5 à 15 % de plus.
- Si c'est trop long, des mots partent. On n'accélère pas une voix pour faire entrer un texte.

**L'histoire vraie** (dès qu'on raconte) : décide où elle se dit. Une phrase du narrateur, un texte discret pendant le hook, un carton, ou une forme trouvée pour cette ad. Elle doit faire monter la tension, pas s'excuser.

## Le hook, dès maintenant

Fais écrire **5 à 10 hooks**, chacun avec : le texte à l'écran (5 à 8 mots environ, 2 lignes de 16 caractères, en une ou deux cartouches), la phrase dite s'il y en a une, et l'image en mouvement des premières secondes. Les règles et les tests sont dans [8-hook.md](8-hook.md) : lis-le avant d'écrire le brief. Garde 3 hooks vraiment différents et dis lequel tu retiendrais.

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
- [ ] Les temps sont justes et tenus : un temps de base, chaque autre temps à son emploi, aucun changement sans raison qu'on entende.
- [ ] Chaque réaction a sa cause, chaque fait montré a sa raison.
- [ ] Zéro incohérence : un tour complet de « La cohérence » n'a rien trouvé (le temps, les chiffres, qui sait quoi, les raisons d'agir, les lieux et les objets, les noms, les échos). Le script est fidèle au récit validé.
- [ ] Le produit compte vraiment dans ce qui arrive.
- [ ] La promesse du hook est tenue, et le hook se comprend sans rien savoir.
- [ ] Le nombre de mots donne la durée prévue, à 5 % près.
- [ ] Les situations qui touchent à la loi, à la médecine ou à un métier sont crédibles pour quelqu'un du métier.
- [ ] Aucun prix. Les chiffres, études, personnes réelles et ingrédients viennent de la fiche.
- [ ] La notion d'histoire vraie est là (si on raconte).
- [ ] La fin donne envie, dit quoi faire, et coupe.

## Montrer

Le texte qui se lit d'une traite, ses répliques en clair, les 3 hooks à la fin. Pas de tableau, pas de commentaire. Une ligne dessous : nombre de mots, durée, tours de cohérence (et ce qu'ils ont corrigé, en une ligne), coût de l'étape suivante. Le découpage ([3-decoupage.md](3-decoupage.md)) attend son accord.

Une fois validé, copie le texte et les hooks retenus dans **`textes/final.md`** : le découpage part de ce fichier, et la suite du scénario enrichi qui en sort.
