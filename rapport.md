# Projet Devine Nombre

## Première version du jeu

Pour la v1 : 
- .sol : la structure du smart contract est en fonctions d'initialisation, de tentative de deviner le nombre secret, récupérer l'état du jeu et recommencer le jeu (pour éviter de redéployer un smart contract à chauqe utilisation). On a également un event Proposition qui permet de récupérer les informations nécessaires au bon déroulement du jeu, pour que le joueur B puisse faire ses propositions. Tous les champs sont en public suaf évidemment le nombre secret.
- .py : On envoie des transaction pour deviner le nombre, puis on récupère la réponse du smart contract grâce au reçu de transaction, et on donne les infos au joueur B pour faire avancer le jeu. On détermine ensuite si le jeu est terminé, gagné par le joueur A ou le joueur B, combien de tentatives il reste, etc, puis on recommence (si le jeu n'est pas encore fini). Le joueur A peut égalemment reset le jeu sans redéployer de contrat en exécutant reset-devine-nombrevX.py, qui va simplement redemander les informations nécessaires au reset du jeu (un nouveau nombre et un nouveau nombre de tentatives pour trouver le nombre secret), sachant qu'on ne peut pas l'exécuter si une partie est en cours (pour éviter des tentatives de triches), grâce à un simple require dans le fichier .sol.
- tests : tests sur des cas classiques (échoue/gagne en quelques coups), sur des cas spécifiques (reset pendant le jeu impossible), sur des cas limites (victoire au premier/dernier coup), etc

## Deuxième version du jeu

Pour la v2 :
-.sol : ajout de mises à donner à la fin d'une partie, de gains à récupérer quand on veut (fonctions payable), déterminés pour chaque adresse (pas de souci de retirer ses gains juste avant de perdre car les mises ne sont comptabilisées dans les gains qu'une fois une partie terminée). Encore une fois tous les champs sont publics sauf le nombre secret et les gains, qu'on a voulu laisser cachés.
-.py : ajout des transactions avec payable et logique de mises (suffisamment pour miser, etc). Nous avons d'ailleurs choisi de laisser la mise libre (pas de minimum ou de mise du joueur B ou moins égale à celle du joueur A, etc) car on a considéré que les variables publiques (notament tentativesmax et misejoueurA) permettent au joueur B d'avoir suffisamment d'informations pour déterminer le niveau de la mise qu'il veut mettre (eg, si pas beaucoup d'essais, il voudra sûrement mettre très peu, etc). Les joueurs peuvent égalemment récupérer l'intégralité de leurs gains en exécutant transfert-gains.py
-tests : tests avec différentes mises (eg 0.001 pour A/B, 0.002 pour B/A), différentes victoires A/B, tentatives de triches (retirer ses gains en pleine partie ne retire pas la mise, etc), tests à plusieurs joueurs, etc