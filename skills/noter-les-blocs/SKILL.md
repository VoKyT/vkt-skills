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
2. La fiche de chaque écran : `noter-blocs.py <dossier vérifié>/<artboard>…` (kumo : `maquette/outils/`). Elle découpe chaque
   bloc (16 px autour), liste ses textes avec leur taille, les tailles hors de l'échelle du format et les textes trop serrés
   (`marges.py` : moins de 10 px sur les côtés ou 5 en haut et en bas dans leur fond, ou un trait à moins de 5 px).
3. Un juge par écran, simultanés, effort `high`, le brief ci-dessous ; les blocs communs à plusieurs écrans (en-tête,
   titre, décor) se notent sur un seul. Il ne voit ni la conversation ni mes intentions : il juge l'écran comme Voky.
   **Le même juge d'un tour à l'autre** (rappelé par `SendMessage` avec la nouvelle fiche, ce qui a été corrigé et les décisions
   ajoutées) : des juges neufs à chaque tour se contredisaient (cadre ôté, remis, ôté) et plafonnaient vers 70 ; gardés, ils
   ont passé 75 partout en trois tours (Voky, 2026-12-12 : « un juge unique pour un seul écran à la fois »).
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
>   un point ou un autre texte ; les éléments d'un même bloc régulièrement espacés. `marges_serrees` en donne les mesures.
> - **tailles** : chaque texte à une taille de `echelle` (page, panneau, texte, libellé, petit), le bon rôle pour son usage ;
>   deux textes d'une même ligne à la même taille sauf raison ; boutons et icônes proportionnés au texte et à l'écran.
> - **mieux faire** : la présentation peut-elle être meilleure ? Hiérarchie, alignements, groupes, tout ce qu'on doit lire visible
>   sans défiler, cohérence avec les autres blocs, lisibilité à la taille réelle de l'écran.
> Ne regarde pas le code. Rends UNIQUEMENT ce JSON : `[{"bloc", "espace", "tailles", "mieux", "a_corriger": ["<défaut précis,
> où, de combien>"]}]`, sans complaisance : une note de 75 veut dire « je le montrerais à un client ».

## Pièges

- Le noteur juge l'image, pas l'intention : chaque décision de Voky (contrôles compacts, échelle des tailles, lueurs du style
  maison, ordre de l'en-tête, contraintes d'un dessin) se liste dans le brief sous « ne les note PAS comme défauts », sinon il la
  note à chaque tour (kumo, 2026-12-12 : 44 px tactiles et tailles réclamés contre l'avis de Voky). Le brief commun s'écrit
  une fois dans un fichier, chaque agent reçoit seulement sa fiche et ses blocs.
- Un bloc commun (en-tête, titre, décor) se note sur un seul écran ; ses défauts se corrigent pour tous.
- Les tailles se lisent dans la variable CSS du format (une seule source, `montage.css` à kumo), jamais recopiées dans le brief.
