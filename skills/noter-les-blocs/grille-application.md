# Grille d'un écran d'application

revu le : 2026-12-30

Voky, 2026-12-29 : « chaque note de 0 à 10 n'est pas bien définie, à part juste parler d'erreurs visibles […] il faut qu'il y ait des règles et des normes », puis « que tu prennes
vraiment les pages des applications, à quoi ça ressemble exactement, une fois que tu es à l'intérieur […] Mais ça ne définit pas nos recherches à nous, ce qu'on vise ».
Les questions viennent des écrans intérieurs de 22 applications connues (`normes-application.md`). Ces applications sont des repères, pas des modèles à copier : une règle de Voky l'emporte.
Les repères changent avec ce qu'on vient faire sur l'écran : table « À chaque écran ses repères » du même fichier.

**La note est le nombre de « oui » sur dix questions.** 0 : aucune norme tenue ; 10 : toutes. Chaque « non » donne le geste qui en ferait un « oui ».
- « Oui » ou « non » d'après la phrase écrite, jamais « presque » ni d'après le goût ; le goût va dans `idees`, hors note.
- On compte et on mesure sur l'image avant de répondre ; la preuve porte le compte.
- Doute : « non », et la preuve dit ce qui manque. Sans objet sur cet écran (la question le dit) : « oui ».
- **La page se juge entière, écran par écran, comme on la voit en défilant** (Voky, 2026-12-29 : « tu juges en fonction de l'écran que tu vois, mais tu scrolles même pas […] il faut que
  tu regardes un peu tous les écrans quand tu scrolles ») : une image par hauteur de téléphone (393 × 852), `A-1.png`, puis un défilement, `A-2.png`…, jamais la page entière en un seul long rectangle. « Oui » si **chaque** écran tient la phrase ; un seul y manque : « non », et la
  preuve nomme l'écran. Sur le premier écran seul : UI 1, UX 1 et UX 3. Un objet coupé entre deux images se juge sur celle où est son milieu. Une image de la suite absente du dossier : le dire dans `non_vus`, sans noter.
- Défaut grave (texte coupé ou illisible, impasse) : 4 au plus.
- Plus de choix que la limite (question 5 du juge UX) : 7 au plus, donc écran refusé, même si tout le reste est tenu (Voky, 2026-12-29, « 0 » = 271a).
- 8 : seuil, deux normes manquent et sont nommées. 9 : une. 10 : aucune.

## UI : est-ce beau ?

| n | Question | Oui, si | Exemple de non |
|---|---|---|---|
| 1 | Ce qu'on vient voir est-il le plus grand ? | l'image, le dessin ou le chiffre du sujet (toutes les vignettes ensemble pour une liste ; la photo entière, son fond compris) couvre au moins le quart de l'écran ; un emplacement vide ne compte pas | de petites vignettes entre des textes et des boutons |
| 2 | Chaque groupe a-t-il une seule ligne forte ? | dans chaque carte ou groupe, une ligne est nettement plus grasse ou plus grande, les autres plus pâles ou plus petites (un prix et un bouton ne comptent pas) | trois lignes en gras dans une carte |
| 3 | Les phrases se lisent-elles sans plisser les yeux ? | la phrase la plus petite, étirée sur toute la largeur de l'écran, tiendrait 65 caractères au plus (caractères de la ligne ÷ part de la largeur qu'elle occupe) | 54 caractères sur 60 % de la largeur, soit 90 |
| 4 | Le bouton principal se repère-t-il d'un coup d'œil ? | les boutons pleins ont la même couleur et le même relief (trait foncé, ombre ou texte fort) ; une carte de couleur n'est pas une concurrence, sauf si elle a la couleur et la forme du bouton | boutons violets et rouges ; une carte qu'on prend pour le bouton |
| 5 | L'écran est-il vif, aux couleurs du projet ? | la teinte du thème se reconnaît, et une autre teinte claire et vive de la palette au moins couvre une carte, un bandeau ou un en-tête entier (`couleurs-ecran.py` dit « vif »), et chaque texte s’y lit ; page légale, long texte, plan ou photo plein écran, fenêtre d'un seul message : oui | que des cartes blanches sur un fond pâle ; tant de teintes égales qu'aucune ne domine ; une teinte hors de la palette |
| 6 | Les textes ont-ils un seul alignement ? | tous les textes du corps partent du même bord, ou tous sont centrés (boutons, barres et prix à droite exceptés) | titre centré, texte à gauche |
| 7 | Chaque section a-t-elle son cadre ? | chaque groupe de contenu (un titre et ce qui va avec : tableau, liste, fiche) a une surface ou un trait qui le détache du fond, sur un seul niveau : dedans, des lignes ; hors cadre, sans défaut : titre d’écran, onglets, bouton seul, image seule, écran d’un seul groupe | un mois et le jour choisi posés sur le même crème ; une carte qui contient deux cartes |
| 8 | Les éléments semblables sont-ils pareils ? | cartes d'une même liste : même image, même ordre de lignes, valeurs à la même hauteur ; sans liste : oui | deux cartes voisines, un bouton de plus dans l'une |
| 9 | L'air sépare-t-il les groupes ? | marges gauche et droite égales à 8 px réels près, et l'air entre deux groupes dépasse celui entre deux lignes d'un même groupe | tout au même écart |
| 10 | Les images sont-elles finies ? | photos ou dessins complets, d'un même style | rond vide, initiale à la place d'une photo, aplat |

## UX : est-ce clair ?

| n | Question | Oui, si | Exemple de non |
|---|---|---|---|
| 1 | Sait-on où l'on est ? | un titre, une question ou l'objet en grand le dit en haut de l'écran | un écran qui commence par des filtres |
| 2 | Y a-t-il une seule chose principale à faire ? | un seul bouton plein, ou un même bouton répété par carte ; un écran qui sert à parcourir n'en a pas besoin | deux boutons pleins différents |
| 3 | La fait-on sans défiler ? | le bouton principal, ou les cartes à toucher, est visible en entier ; écran coupé par la capture : oui | bouton sous le pli |
| 4 | Le nom des boutons dit-il l'effet ? | chaque bouton à texte porte un verbe ou le nom de ce qu'il ouvre | « OK », « Valider » |
| 5 | Le corps offre-t-il peu de choix ? | 10 choix au plus au téléphone, sur chaque écran vu en défilant et dans chaque fenêtre ouverte, jamais additionnés d'un écran à l'autre (la preuve porte un compte par écran) ; au bureau, 10 à gauche et 10 à droite, chaque côté compté seul ; les répétitions (jours du mois, de la semaine) ne comptent pas (compte de `grille-ux.md`) | douze boutons différents |
| 6 | L'écran se passe-t-il d'explications ? | 25 mots de mode d'emploi au plus (hors titres, noms, données, boutons et description de l'objet) | trois phrases avant la liste |
| 7 | Ce qui décide est-il sur la carte ? | l'image, le nom et ce qui fait choisir (prix, état, distance, note, réponse…) se lisent sans rien ouvrir | il faut ouvrir pour savoir l'état |
| 8 | Peut-on se fier à l'autre ? | une personne, un vendeur ou un paiement montré l'est avec sa note, ses avis ou sa protection ; ni personne ni argent : oui | un prénom et une initiale |
| 9 | L'état se voit-il sans lire ? | sélection, progression, réussite ou favori montrés par une forme ou une couleur en plus du mot ; aucun état : oui | « choisi » écrit en petit |
| 10 | Peut-on sortir et reconnaître chaque signe ? | retour, croix ou barre du bas visible (écran d'entrée, avant toute connexion : sans objet), et tout signe sans mot est universel (loupe, cœur, partage, retour, réglages) | une pastille de couleur muette |

## Rendu

`[{"ecran", "role": "ui|ux", "reponses": [{"n", "oui": true|false, "preuve": "<ce qui se voit, compte ou mesure>", "geste": "<si non>"}], "grave": "", "note": <nombre de oui>, "idees": [], "non_vus": []}]`

Trois juges neufs par rôle ; pour chaque question, la réponse de la majorité ; la note est leur compte, plafonds compris. Une question où les juges se partagent sur plusieurs écrans est mal écrite : on récrit la
question, pas l'écran.

## Est-ce plus joli qu'avant ?

Voky, 2026-12-30 : « peut-être que t'as fait exprès pour obtenir une meilleure note, mais du coup, il faudrait que ça soit plus beau ». Les questions 5 et 7 préféraient le fond uni et peu de cadres : le mois de
kumo a perdu son blanc et son cadre, les cartes de fourth-app leurs couleurs, et les notes montaient.
- Tout écran déjà vu par Voky et changé passe aussi devant trois juges neufs (rôle `juge-ui`) qui reçoivent deux images nommées `1` et `2`, l'ancienne et la nouvelle dans un ordre tiré au sort, sans savoir laquelle est neuve :
  « Laquelle est la plus jolie, au premier regard ? Pourquoi, en une phrase ? »
- Le résultat se dit à Voky en toutes lettres, « les trois juges préfèrent la nouvelle », « deux juges sur trois préfèrent l'ancienne », jamais « 3 à 0 » (2026-12-30 : « c'est quoi ce système de notation là ? »).
- L'ancienne l'emporte à la majorité : la nouvelle ne se garde pas, quelle que soit sa note ; on reprend ce que l'ancienne avait de mieux.
- Un cadre, une couleur ou un fond que Voky a vu ne se retire jamais pour gagner une question.

## Précisions (un juge sur trois répondait autrement, 2026-12-29)

- UI 3 : une liste de mots sans verbe (« Neuve, figurine seule ») n'est pas une phrase ; elle ne se mesure pas.
- UI 9 : marges et airs en px de l'écran réel (image de densité 2 : diviser par 2).
- UX 6 : un nom propre et une phrase qui décrit cet échange-ci ne sont pas du mode d'emploi ; une condition ou un délai en sont.
- UX 10 : un signe posé entre deux images qui dit leur lien (deux flèches entre deux figurines) n'est pas un bouton.
- Ligne de texte tranchée à l'ouverture par le pied fixe : défaut grave. Image ou carte tranchée, texte entier : c'est l'invitation à défiler, pas un défaut.

## Avant d'appeler les juges (SixthApp, 40 écrans, 2026-12-29)

| Défaut vu par les juges | Cause | Ce qui a marché | Regard qui l'aurait vu |
|---|---|---|---|
| deux ou trois lignes fortes par carte | état et contenu en 900 comme le nom | le nom seul en 900, le reste en 600 | lire une carte sans la fiche |
| noms de cartes voisines à des hauteurs différentes | un nom sur deux lignes à côté d'un nom sur une | la rangée prend la hauteur du nom le plus haut | regarder la rangée, pas la carte |
| fonds de vignettes différents dans une liste | photo, silhouette et dessin gardaient chacun le leur | un seul fond pour toutes | comparer deux vignettes sans la même source |
| noms coupés par le pied à l'ouverture | une phrase allongée au pied a remonté sa bordure | recapturer l'écran après toute phrase de pied changée | la première capture, pas la page entière |
| groupes qui se confondent | même air dans le groupe et entre les groupes | air entre groupes au moins 1,5 fois l'air interne | mesurer les deux airs |
| vides au milieu de cartes voisines alignées | une place gardée pour une ligne que l'autre carte est seule à avoir (mention, deuxième étiquette) | une ligne d'état vraie dans chaque carte, deux statuts côte à côte dans une seule étiquette | la carte la moins remplie de la liste |
| écran uni, toutes les cartes blanches (FourthApp, 2026-12-29) | une consigne écrite pour la note : « une grande carte de couleur devient blanche » | les couleurs remises en aplat, une teinte par carte | `couleurs-ecran.py` sur la capture d'avant et celle d'après |
| mention posée sur le dessin | elle en cache le bas | la mention en ligne d'état, sous le nom | l'image la plus chargée |

- **La note d'un écran se compte question par question, par script** : deux juges à 8 sur trois ne font pas 8 si leurs « non » diffèrent (« Mes figurines », 2026-12-30 : 8, 8 et 7 donnaient 7).
- **Un essai de disposition relit d'abord `regles/interface.md`** (deux colonnes au téléphone, jamais une) : un essai à une carte par rangée a été dessiné pour rien le 2026-12-30.
