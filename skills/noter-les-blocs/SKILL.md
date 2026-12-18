---
name: noter-les-blocs
description: Faire noter sur 100, par un agent neuf, chaque bloc d'un écran d'interface (en-tête, titre, panneaux, fenêtres, décor) sur l'espace autour des textes, les tailles et « peut-il être mieux fait ? », puis corriger jusqu'à 75 partout avant de montrer à Voky. Use when une boucle de correction d'un écran d'application finit (maquette, artboard, page montée), avant de montrer un écran à Voky, ou quand Voky dit qu'un texte est trop collé, qu'un bloc peut être mieux présenté ou qu'il répète les mêmes remarques.
---

# Noter les blocs

Voky (2026-12-12) : « c'est toujours moi qui te répète des trucs. Donc il faut un vérificateur autonome […] et c'est une fois
qu'on dépasse 75 sur 100 que là, tu me demandes mon avis ». Les contrôles mesurés (verifier, marges) disent ce qui est faux ;
le noteur dit ce qui peut être mieux, comme Voky le dirait.

## La boucle

1. Les contrôles mesurés d'abord, à zéro défaut (`verifier-montage`, `verifier.sh` du projet). Une note ne remplace pas une mesure.
   **La marge de 5 %** en fait partie (Voky, 2026-12-12 : « je veux qu'il y ait toujours un minimum de padding ») : chaque objet
   qu'on peut déplacer (titre, libellé, champ, bouton, carte) garde, de chaque côté, au moins 5 % du plus petit côté du cadre qui
   le contient (rectangle vertical : 5 % de sa largeur ; horizontal : de sa hauteur). Un script la mesure pour tous les objets,
   jusqu'au trait du cadre au pixel (kumo : `marges.py`), **sur l'encre d'un texte**, pas sur sa ligne (un titre de 22 px
   déborde sa ligne de 18), et **jusqu'aux bords clairs nets** (une barre rose sur du blanc), pas seulement les traits sombres
   (Voky, 2026-12-13 : le titre « super proche du haut de son cadre » passait, mesuré sur sa ligne au premier trait sombre) ;
   un signe posé à côté d'un texte (les cœurs d'un titre) est un objet comme un autre (« les cœurs bleus ils font partie aussi ») ; le juge regarde ensuite à l'œil (Voky, « 1a » : plutôt que trois
   agents par bloc qui listent, mesurent et jugent). Le cadre se lit dans la page (le plus proche parent peint ou bordé, la plaque
   du bloc, la fenêtre, la case d'une grille), pas sur l'image : mesuré au premier trait, « le cadre » devenait l'obstacle le plus
   proche, et l'exemple de Voky (titre à 3 px du trieur, onglets juste dessous) passait. Les voisins du même cadre ne sont pas son
   cadre : les rayons les traversent, leur écart reste au contrôle « texte qui touche un dessin ». Un bloc se place par la
   disposition (50 px), pas par les 5 %.
2. La fiche de chaque écran : `noter-blocs.py <dossier vérifié>/<artboard>…` (kumo : `maquette/outils/`). Elle découpe chaque
   bloc (16 px autour), liste ses textes avec leur taille, les tailles hors de l'échelle du format et ses objets sous 5 %
   (`sous_5_pourcents`).
3. Un juge par écran, simultanés, effort `medium` (Voky, 2026-12-12 ; le hook `effort-agents.py` refuse un autre effort à un agent
   dont la description commence par « Juge »), le brief ci-dessous ; les blocs communs à plusieurs écrans (en-tête,
   titre, décor) se notent sur un seul. Il ne voit ni la conversation ni mes intentions : il juge l'écran comme Voky.
   **Seuls les blocs changés se notent** (Voky, 2026-12-13 : « on va juste changer le décor, donc t'as pas forcément besoin de revoir
   tous les éléments […] tu actives juste les juges dans les endroits qui ont été changés ») : la liste `<blocs à noter>` ne porte
   que les blocs dont le rendu a bougé depuis leur dernière note ; un écran dont aucun bloc n'a bougé n'a pas de juge.
   **Le même juge d'un tour à l'autre** (rappelé par `SendMessage` avec la nouvelle fiche, ce qui a été corrigé et les décisions
   ajoutées) : des juges neufs à chaque tour se contredisaient (cadre ôté, remis, ôté) et plafonnaient vers 70 ; gardés, ils
   ont passé 75 partout en trois tours (Voky, 2026-12-12 : « un juge unique pour un seul écran à la fois »).
   **Fin de boucle : chaque juge nommé se ferme** (`TaskStop` par son nom), dans le passage qui rend le travail, et le rapport le
   dit ; des juges lancés par un sous-agent appartiennent à la session principale : `TaskStop` les refuse au sous-agent, qui les
   nomme dans son rendu, et le maître les ferme aussitôt (mesuré le 2026-12-18 : huit juges `juge-lj-*`) ; un juge gardé pour un tour suivant est nommé dans le rapport (Voky, 2026-12-18 : « Pourquoi il y a 10 tâches en cours ? » :
   dix juges `jugebase-*` ouverts depuis 13 h).
4. Tout bloc sous 75 se corrige à la cause qu'il nomme, puis on reprend en 1. Un bloc à 75 ou plus garde ses remarques pour le
   rapport. Trois tours sans passer 75 : le dire à Voky avec les notes, pas boucler.
5. Montrer à Voky seulement quand tout est à 75 ou plus, avec le tableau des notes (bloc, trois notes, la plus basse).

## Le second format reprend le premier

Le premier format jugé (bureau ou téléphone, celui qu'on a travaillé d'abord) devient la référence : le second en reprend tous les
choix avant d'être jugé (groupes et cartes, hiérarchie, couleurs secondaires, boutons pleins ou en contour, états plats, espaces
proportionnés à ses tailles, décisions de Voky), adaptés à sa largeur et à son échelle. Ses juges reçoivent ces choix comme
décisions. Voky, 2026-12-12 : « la partie mobile va aller s'inspirer et reprendre toutes les parties et tous les choix et tous les
designs de la version desktop » (et l'inverse ; kumo : le téléphone, jugé d'abord, a servi au bureau).

## Le brief du noteur

> Tu es un auteur front-end exigeant, sans lien avec celui qui a fait l'écran. Lis `<fiche.json>`, puis regarde la capture
> entière (`capture`) et chaque image de bloc (`image`), zoomées. Note chaque bloc de la liste `<blocs à noter>` sur 100, trois
> notes (100 = rien à améliorer, 0 = tout à refaire) :
> - **espace** : de l'air autour de chaque texte et de chaque champ, en largeur ET en hauteur, rien de collé à un bord, un trait,
>   un point ou un autre texte ; les éléments d'un même bloc régulièrement espacés. `sous_5_pourcents` donne les objets à moins de 5 % du plus petit côté de leur cadre (règle de Voky) : sous la note de 75 tant qu'il en reste.
> - **tailles** : chaque texte à une valeur exacte de `echelle` (niveaux h1 à h6, chacun × 1,5 celui du dessous ; une valeur hors
>   du tableau est un défaut), le niveau qui sert le mieux l'endroit (les rôles du tableau sont des conseils, pas des cases) ;
>   deux textes d'une même ligne à la même taille sauf raison ; boutons et icônes proportionnés au texte et à l'écran.
> - **mieux faire** : la présentation peut-elle être meilleure ? Hiérarchie, alignements, groupes, tout ce qu'on doit lire visible
>   sans défiler, cohérence avec les autres blocs, lisibilité à la taille réelle de l'écran. Tout texte se centre dans son cadre
>   (titre, pastille, paragraphe, cellule, bouton) : un texte aligné à gauche est un défaut (Voky, 2026-12-15). Sont aussi des
>   défauts : un titre de partie collé à son contenu ou trop loin de lui (l'air dessous vaut environ la moitié de sa hauteur), une ombre ou un objet qui mord sur un texte,
>   un libellé, un état ou un lien posé entre deux blocs plus près du bloc d'avant que de celui qu'il annonce (mesure les deux airs : celui du côté du bloc d'avant vaut au moins 1,5 fois l'autre ; dis à quel bloc il se rattache, pas seulement qu'il touche un voisin), un petit libellé aussi grand qu'un grand, un grand libellé posé parmi des petits, une zone nue (bande, marge, bloc de décor sans aucun objet) alors que
>   la page porte des objets de décor ailleurs (fleurs, nuages, personnages), sans besoin d'une référence (§ Design de `CLAUDE.md`).
> Ne regarde pas le code. Rends UNIQUEMENT ce JSON : `[{"bloc", "espace", "tailles", "mieux", "a_corriger": ["<défaut précis,
> où, de combien>"]}]`, sans complaisance : une note de 75 veut dire « je le montrerais à un client ».

## L'examen du juge

Le brief se teste : `evals/` (privé, jamais publié) garde dix écrans figés, huit portant chacun un défaut déjà signalé par Voky,
deux sans défaut (les jumeaux), et leurs corrigés à part (`attendus/`, jamais montrés aux juges). Mesuré le 2026-12-16 : 6/8 puis
7/8 après correction du brief (`resultats/`).
- **Quand** : après tout changement du brief ci-dessous ; il mesure la non-régression sur des défauts que le brief nomme déjà.
- **Comment** : copier chaque `cas/<id>` trois fois dans des dossiers neutres du scratchpad (sans `evals/` dans le chemin) avec le
  brief seul ; 30 juges `medium` simultanés (~87 k jetons chacun) écrivent `rendu.json` ; rendus copiés en
  `resultats/<date>-tN/<id>-<k>.json`, puis `python3 evals/noter-examen.py resultats/<date>-tN`. Chaque « vu » et « raté » se
  relit à la main : le tri par mots se trompe dans les deux sens (relevé du 2026-12-16).
- **Nouvelle remarque de Voky sur un écran** : sa capture d'avant correction et sa fiche entrent en `cas/`, son corrigé en
  `attendus/` (phrase de Voky, bloc, mots, élément visé, jumeau = le même écran corrigé).
- Limite connue : c06 (libellé détaché de son bloc) ne se distingue pas de son jumeau, où « Plus de réglages » flotte déjà.

## Pièges

- Le noteur juge l'image, pas l'intention : chaque décision de Voky (contrôles compacts, échelle des tailles, lueurs du style
  maison, ordre de l'en-tête, contraintes d'un dessin) se liste dans le brief sous « ne les note PAS comme défauts », sinon il la
  note à chaque tour (kumo, 2026-12-12 : 44 px tactiles et tailles réclamés contre l'avis de Voky). Le brief commun s'écrit
  une fois dans un fichier, chaque agent reçoit seulement sa fiche et ses blocs.
- Un bloc commun (en-tête, titre, décor) se note sur un seul écran ; ses défauts se corrigent pour tous.
- Les tailles se lisent dans la variable CSS du format (une seule source, `montage.css` à kumo), jamais recopiées dans le brief.
