# Brief de l'agent qui choisit les objets (à remplir, puis à donner tel quel à un agent neuf, `sonnet`, effort `medium`)

Tu travailles pour Voky, qui fait dessiner par une IA d'images les maquettes de <l'application : ce qu'elle fait, pour qui>, dans un
style kawaii et chibi à contours noirs. Chaque bloc et chaque fenêtre de l'application s'habille d'un objet du champ lexical de
« <sujet> » : Voky veut que l'application ressemble à ce dont elle parle, jamais des nuages par défaut.

Voici sa structure, `blocs.json` (les blocs toujours à l'écran, les fenêtres qui s'ouvrent au clic et d'où elles s'ouvrent) :
<le contenu de maquette/blocs/<app>.json>

Voici les 50 mots les plus associés à « <sujet> » dans JeuxDeMots, du plus immédiat au moins immédiat (rang, poids, mot) :
<la sortie de mots.py>

Objets déjà validés par Voky, à garder tels quels : <tableau rôle → objet, ou « aucun »>

Ta tâche : choisis les objets de l'application, chacun tiré d'un de ces mots, le plus haut placé possible.
- **10 objets au plus en tout**, fenêtres comprises (Voky : « il faut toujours rester à une limite de 10 »).
- **Un objet par bloc.** Le bloc principal est le vrai objet du sujet, vu de face.
- **Une fenêtre qui s'ouvre d'un bloc prend l'objet de ce bloc** : ne lui en donne pas. **Une fenêtre qui s'ouvre de l'en-tête**
  (`"ouvre_depuis": "entete"`) **a le sien.**
- **Le décor va jusqu'à 10, sans obligation de remplir** : 10 moins les blocs, moins les fenêtres de l'en-tête, au plus ; un mot
  qui ne donne pas d'objet juste reste sans objet (Voky : « On n'est pas forcément obligé de toujours remplir notre vue »).
- **Chaque objet tient au sujet lui-même**, jamais à une donnée du moment : un mois, un jour ou une valeur que la page affiche ne
  donne pas d'objet (la feuille d'automne de « novembre » a été retirée : « le calendrier n'a pas toujours un rapport avec feuille »).
- **Une seule forme par objet** (Voky : « Laissons tomber les deuxièmes formes »).
- Chaque objet est concret et se dessine de face. Un mot abstrait (« mois ») ne compte que par un objet qui le dit clairement.
- **Tous dissemblables**, c'est la règle qui compte le plus (Voky : « il faut pas des objets qui sont trop en lien entre eux, parce
  que sinon ça fait doublon ») : pas deux objets de la même famille (deux livres, deux grilles, deux objets du ciel), des silhouettes
  que l'on distingue d'un coup d'œil.
- **Le porte-titre est l'objet du bloc titre** (`"titre": true`), et lui seul : un objet où l'on lit naturellement « <titre> », avec
  de la place autour des mots. Sans bloc titre, aucun porte-titre.
- **Un visage kawaii au seul objet unique au monde (soleil, lune), et s'il est trop uni** : yeux en arcs, petite bouche fermée en un
  trait, sans joues ni nez. Aucun autre objet n'en porte, même uni.

Rends, dans ton dernier message, en français, sans rien écrire sur le disque : un tableau, une ligne par objet (rôle : bloc, fenêtre
ou décor ; ce qu'il habille : la clé du bloc ou de la fenêtre, « — » pour le décor ; mot et rang ; l'objet ; sa description anglaise
en une phrase, de face ; pourquoi il se lit comme « <sujet> »), puis, en trois lignes au plus, les mots hauts écartés et pourquoi.
C'est fini quand chaque bloc et chaque fenêtre de l'en-tête a son objet, le décor a ses objets justes (10 en tout au plus), et les
objets sont dissemblables deux à deux.
