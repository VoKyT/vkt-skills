# Grille du juge UI : ce qui se voit

revu le : 2026-12-27

Le juge UI note chaque bloc sur 10, en note entière, d'après la ligne ci-dessous dont **toutes** les conditions tiennent (la
plus haute). Il compte d'abord les défauts par gravité (graves, visibles, légers : définis dans le brief de `SKILL.md`), puis lit
la ligne. Seuil : **plus de 7,5, donc 8**. Les anciennes notes « espace », « tailles » et « mieux faire » n'existent plus à
part (Voky, 2026-12-19 : « une belle UI, c'est une UI qui respecte un minimum de padding et des tailles convenables […] mieux
faire, c'est plutôt le travail du juge UI qui doit définir ces normes entre 0 et 10 ») :
- **0 à 7 : les manuels.** Tailles : le tableau à sept niveaux de `~/.claude/regles/interface.md` (une taille hors tableau est un défaut), et les
  trois graisses (une légende aussi forte que le texte courant est un défaut ; plus de deux tiers des lettres de l'écran en 900 aussi : le gras n'y attire plus l'œil).
  Air : les règles de `CLAUDE.md` § Design et la marge de 5 % mesurée par `marges.py` (fiche : `sous_5_pourcents`). Un seul
  manquement plafonne la note à 6 ; 7 = tout conforme, sans défaut visible.
- **8 à 10 : « peut-il être mieux fait ? »**, en qualités vérifiables : hiérarchie lisible d'un coup d'œil, rythme régulier des
  espacements, équilibre des masses, décor qui habille les vides, cohérence bureau / téléphone.

## D'abord, ligne par ligne : à quoi correspond ce texte ?

Voky, 2026-12-26 : « on puisse voir chaque titre, chaque texte, est-ce que l'utilisateur peut se dire à quoi correspond ce texte […] est-ce que cette zone
c'est un titre ou est-ce que c'est du texte ? ». Avant de noter, le juge regarde l'image seule, sans la fiche, et écrit pour chaque ligne du bloc ce qu'elle
est : titre d'écran, titre de groupe, titre de carte, sous-titre, chiffre, geste, nom de champ, état, texte, note (les classes de
`~/.claude/regles/interface.md`). Il la compare ensuite à ce qu'elle est vraiment.
- **Un titre pris pour du texte, un texte pris pour un titre, ou une ligne dont on ne sait pas dire ce qu'elle est : un défaut visible chacun.**
- **Une carte d'au moins deux textes sans titre plus grand que le reste** : un défaut visible, même si les graisses diffèrent.
- **Un même genre de texte rendu autrement d'une carte ou d'un écran à l'autre** : un défaut visible.
- **Un texte au mauvais H ou à la mauvaise graisse** : un défaut visible, et le juge dit le geste (monter, descendre, changer de graisse, les deux à la fois :
  un H6 léger devient souvent un H7 900), d'après les quatre questions et la table d'échange de `../classer-les-textes/SKILL.md`.
Il rend cette lecture dans `lecture` : une entrée par ligne douteuse, avec ce qu'il a cru et ce que c'est.

## Ensuite : est-ce le meilleur des 21 styles, et la meilleure présentation ?

Voky, 2026-12-27 : « la note elle doit aussi justement comporter le fait de s'être posé la question […] est-ce que ce qu'on voit devant nous […] c'est les
meilleures écritures parmi les 21 choix […] Est-ce qu'une présentation différente pourrait être meilleure ? ». Un style juste ne suffit plus pour 8.
1. **Le style** : pour chaque sorte de texte du bloc, le juge compare le style en place à ses voisins de la table (un H au-dessus, un H au-dessous, les deux autres
   graisses, et l'échange « H plus petit en 900 »), puis écrit celui qu'il garde et pourquoi les autres font moins bien dans CE bloc.
2. **La présentation** : il imagine une autre façon de montrer le même contenu (ordre, groupes, colonnes ou liste, chiffre détaché de sa phrase, texte coupé en deux
   rôles) et dit laquelle se lit le mieux, sans ajouter ni retirer de contenu.
- **Un meilleur choix trouvé : la note s'arrête à 7**, avec le geste exact (« prix : H7 900 → H5 900 ») et ce qu'on y gagne à l'œil. « Différent » n'est pas « meilleur » :
  sans gain nommé (se repère plus vite, une ligne de moins, un rang plus clair), le choix en place gagne.
- **Une comparaison non écrite : la note s'arrête à 7 aussi.**
- Un style ou une disposition choisis par Voky, ou une proposition déjà essayée en image et écartée (liste du brief), ne baissent pas la note ; le juge peut dire son avis à part.

## Les défauts UI, par gravité

- **Grave** (on ne peut plus lire) : texte coupé ou tronqué (« … »), texte mordu par une ombre, une lueur ou un objet (« Le prix »
  rendu transparent par son nuage, 2026-12-15), contraste du texte sous 3:1, contenu qui sort de son cadre ou de l'écran
  (défilement horizontal), carte qui pousse un autre bloc hors de sa place (carte « Lecture impossible » qui poussait le jour sous
  la pagination, 2026-12-18).
- **Visible** (Voky le voit au premier regard) : objet de `sous_5_pourcents` (moins de 5 % du plus petit côté de son cadre),
  texte ou champ collé à un bord, un trait, un point ou un autre texte (en largeur ou en hauteur), deux textes d'une même ligne à
  deux tailles sans raison, texte à lire hors de vue sans défiler,
  taille de `tailles_hors_echelle` (hors du tableau de `CLAUDE.md` § Design), texte non centré dans son cadre (sauf les entrées
  d'un menu, collées à gauche), titre de partie collé à son contenu (air dessous sous le quart de sa hauteur) ou trop loin (plus
  que sa hauteur), libellé plus près du bloc d'avant que de celui qu'il annonce (mesurer les deux airs : celui du côté du bloc d'avant vaut
  au moins 1,5 fois l'autre ; dire à quel bloc il se rattache ; l'air vers un bouton se mesure jusqu'à son bord, pas jusqu'à son icône), petit libellé
  aussi grand qu'un grand, grand libellé posé parmi des petits, zone nue alors que la page porte du décor ailleurs, contraste
  entre 3:1 et 4,5:1, choix du premier format non repris par le second (bureau ou téléphone).
- **Léger** (au zoom ou à la mesure) : éléments semblables espacés à plus de 2 px d'écart l'un de l'autre, alignement décalé de
  1 à 4 px, air sous un titre de partie entre le quart et les 4 dixièmes de sa hauteur ou entre 6 dixièmes et sa hauteur,
  icône ou bouton un peu hors de proportion avec son texte, ombre ou lueur plus forte que celles des autres blocs.

## L'échelle

| note | ce qu'elle vaut | conditions (toutes) | référence |
|---|---|---|---|
| 0 | bloc absent | le bloc ne s'affiche pas, ou son contenu est caché en entier | image manquante, bloc blanc |
| 1 | à refaire | 3 défauts graves ou plus | trois textes coupés dans un même panneau |
| 2 | cassé | 2 défauts graves | texte tronqué et ombre qui mord le paragraphe dessous (cas c09) |
| 3 | cassé par endroits | 1 défaut grave et 3 visibles ou plus | carte « Lecture impossible » qui pousse le jour, titre à gauche, libellés serrés |
| 4 | gênant | 1 défaut grave, 2 visibles au plus | « Le prix » transparent sous son nuage, le reste propre |
| 5 | brouillon | aucun grave, 3 visibles ou plus | titre à gauche (c03), « Trouver un moment » collé aux trois carrés (c01), zone nue (c07) |
| 6 | presque | aucun grave, 1 ou 2 visibles ; ou aucun visible et 4 légers ou plus | un seul titre « super proche du haut de son cadre » (c04) |
| 7 | propre | aucun grave ni visible, 3 légers au plus | rien ne se remarque au premier regard ; au zoom, deux écarts de 4 px et une icône un peu grande |
| 8 | soigné (seuil) | aucun grave ni visible, 1 léger au plus ; **et** hiérarchie lisible d'un coup d'œil (titre, contenu, action, dans cet ordre de taille) ; **et** rythme régulier : les éléments semblables à écart égal (2 px près), chaque air dans sa règle (5 %, moitié de hauteur sous un titre, rapport 1,5) ; **et** aucun meilleur choix trouvé parmi les 21 styles ni dans une autre présentation, comparaisons écrites | un panneau dont le titre h4, la liste h5 et la note h6 se lisent dans l'ordre, lignes à écart égal, l'air sous le titre à la moitié de sa hauteur |
| 9 | exemplaire | 8, aucun défaut ; **et** équilibre des masses (aucun côté du bloc ne pèse plus que l'autre, pas de pavé dense à côté d'un vide) ; **et** le décor habille les vides sans mordre ni charger ; **et** même bloc cohérent au bureau et au téléphone (mêmes groupes, couleurs et boutons, à l'échelle près) | une liste de créneaux aux lignes égales, un nuage dans la marge libre, identique au bureau et au téléphone |
| 10 | référence | 9, **et** le juge ne trouve rien à proposer, **et** le bloc pourrait servir de modèle aux autres blocs de l'application | la vue Jour de l'app Calendrier d'iOS : hiérarchie, air et alignements sans un écart |

## Ce que le juge rend

La note entière, le texte de sa ligne (`ligne`), la preuve (les défauts comptés par gravité, chacun avec où et de combien, et
pour 8 et plus les qualités constatées avec leurs mesures), et `lecture` : les lignes dont le rôle ne se voit pas (vide si toutes se voient).
Plus `styles` (par sorte de texte : style en place, meilleur style, raison) et `presentation` (l'autre façon comparée, la meilleure des deux, raison).
