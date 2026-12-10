# Brief de l'agent qui redécrit un écran

revu le : 2026-12-07

Le brief, en français, porte dans cet ordre :

- **Le but** : écrire la description de la NOUVELLE page entière, endroit par endroit, pour qu'elle se régénère
  de zéro sans l'image d'avant. Le style et le monde du projet en une phrase (par exemple « kawaii 2D, contours
  noirs épais, ciel #a2e0f5, deux oursons »).
- **L'image à regarder** (chemin absolu, outil Read), et pour un remplacement l'image qui montre le modèle du
  nouvel élément, avec l'endroit où il se trouve sur cette image.
- **Les changements** : ce qui part, ce qui le remplace et où. La page reste pleine : les blocs qui restent
  s'agrandissent ou se déplacent pour occuper la place libérée, aucune zone vide.
- **La norme de densité** du projet en mots (par exemple « le ciel se voit sur environ un quart de l'écran,
  autour des éléments et entre eux, jamais en grande étendue vide ») et, si l'image s'en écarte, où alléger ou
  remplir.
- **Ce qui est gardé** : l'idée, la place des grands éléments, les personnages et ce qu'ils font.
- **Les règles d'écriture** :
  - en anglais, au présent, au plus quinze lignes « - <endroit> : <ce qu'on y voit, taille relative> » ;
  - aucun texte recopié, car le prompt les donne : un bloc se nomme par son titre entre « » ;
  - seulement ce qu'on voit à chaque endroit, sans jamais nommer ce qui part, même pour dire qu'il n'y est plus ;
  - hors du texte entre « » : ni chiffre, ni pourcentage, ni les mots interdits de `maquette-par-reference`,
    listés en entier dans le brief.
- **Le fichier de sortie**, dans le scratchpad, et rien d'autre : aucun autre fichier, aucune génération.
- **Le rendu** : le contenu exact du fichier, puis une phrase sur la façon dont les places libérées sont remplies.
  Fini quand le fichier est écrit et relu sans mot interdit.

Briefs réels : kumo, page du calendrier et page de connexion (2026-12-07, `taches_ia/2026-12-07.md`).
