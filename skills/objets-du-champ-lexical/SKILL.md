---
name: objets-du-champ-lexical
description: Choisir les objets qui habillent une application d'après le champ lexical de son sujet (les 50 mots les plus associés, JeuxDeMots) : un par bloc, un par fenêtre de l'en-tête, le décor jusqu'à 10 en tout, une forme chacun, vérifiés par script avant la validation de Voky. Use when une application, une page ou une rubrique de site à plusieurs onglets reçoit ses objets, son décor ou son porte-titre, quand Voky trouve un design hors sujet (des nuages partout, des objets qui font doublon), ou que les objets d'une nouvelle application se préparent (étapes 4 à 8 de `nouvelle-application`).
---

# Objets du champ lexical

Une application ressemble à ce dont elle parle (Voky, 2026-12-10 : « si l'application, ça parle de calendrier, alors notre calendrier
doit ressembler à un calendrier »). Laissée à elle-même, une feuille de propositions habille tout de nuages (5 sur 8, calendrier).

Entrée : `maquette/blocs/<app>.json` (blocs et fenêtres, issus de la séance de questions). Sortie : `maquette/objets/<app>.json`.
Schémas des deux : `scripts/objets.py` (en-tête).

## Les règles (Voky, 2026-12-10)
- **10 objets au plus pour toute l'application, fenêtres comprises** : « il faut toujours rester à une limite de 10 » (« 57a »).
- **Un objet par bloc** (`role: "bloc"`, `pour` : la clé du bloc) ; le titre compte comme un bloc (« 55a »).
- **Une fenêtre qui s'ouvre d'un bloc prend l'objet de ce bloc** : elle n'a pas d'objet à elle.
- **Une fenêtre qui s'ouvre de l'en-tête a le sien** (`role: "fenetre"`) ; l'en-tête et les personnages n'en ont pas.
- **Le décor va jusqu'à 10, sans obligation de remplir** (`role: "decor"`) : « On n'est pas forcément obligé de toujours remplir
  notre vue de l'application » (« 5d ») ; un mot qui ne donne pas d'objet juste reste sans objet. Si blocs et fenêtres de l'en-tête
  dépassent 10, la structure se revoit avec Voky.
- **Chaque objet tient au sujet lui-même, jamais à une donnée du moment** : la feuille d'automne venait de « novembre », le mois
  affiché ; « le calendrier n'a pas toujours un rapport avec feuille » (Voky, « 5d »), elle est retirée.
- **La page ne montre que les objets de la liste** : « il faut toujours respecter nos objets de notre liste » ; le prompt le dit, et
  un objet hors liste peint par le générateur (arc-en-ciel, champignons) ne se redessine pas.
- **Une seule forme par objet** : « Laissons tomber les deuxièmes formes ».
- **Dissemblables** : « il faut pas des objets qui sont trop en lien entre eux, parce que sinon ça fait doublon » (pas deux livres, deux
  grilles, deux objets du ciel ; aucun qui double un bloc). **Ni ce que l'interface montre déjà** : le semainier peignait L M M J V S D,
  que la grille du mois affiche (Voky, 2026-12-11 : « dans notre calendrier, on voit déjà tous les jours de la semaine »), retiré.
- **Un seul porte-titre : l'objet du bloc titre**, avec un padding généreux autour des mots ; sans bloc titre, aucun.
- **Un objet unique trop uni porte un visage kawaii** (Voky, 2026-12-11 : « tous les objets uniques qui sont un peu trop unis,
  fais-leur comporter un visage, comme par exemple le soleil », règle qui remplace « jamais de visage sur le décor ») : yeux en arcs,
  petite bouche fermée en un trait, sans joues ni nez (« le soleil sans la bouche ouverte et sans les joues », 2026-12-11) ;
  **« unique » veut dire qui n'existe qu'une fois au monde** (le soleil, la lune) : un objet fabriqué en plusieurs exemplaires
  (appareil photo, objectif, album, flash) n'en porte jamais, même uni (Voky, 2026-12-13 : « un soleil, c'est unique. Mais tu vois,
  un objectif ou un album et un flash, il peut en avoir plusieurs ») ; un objet répété n'en a jamais (`repeter-en-trois-formes`) ; tout de face.

## Une rubrique de site à plusieurs onglets
Une rubrique (ACME : la Photographie, cinq pages sous une rangée d'onglets) a **une seule liste de 10 objets**, tirée du champ
lexical de la rubrique, et **les mêmes 10 objets habillent toutes ses pages** (Voky, 2026-12-13 : « une fois que tu as les 10, eh
bien, tu mets ces 10 mêmes objets dans toutes les autres pages […] t'es pas obligé de créer 10 nouvelles pages à chaque fois ») :
- Chaque objet a une seule forme, dessinée une fois pour toute la rubrique, effort medium.
- Seuls des objets qu'on peut poser dans un décor se retiennent (pour la photographie : appareil, objectif, trépied…), jamais un
  mot abstrait.
- Les étapes ci-dessous valent avec la rubrique pour sujet ; sans `blocs.json` d'application, tous les objets sont du décor
  (`role: "decor"`).

## Les étapes
4. **Les 50 mots** : `scripts/mots.py <sujet> --n 50` (JeuxDeMots, LIRMM ; poids = vitesse à laquelle les joueurs y pensent). Pas 20 :
   les premiers mots sont souvent abstraits, et 20 mots donnaient des doublons (Voky : « on va pas se limiter à 20 mots, mais plutôt 50 »).
5. **Le choix, par un agent neuf** (`sonnet`, effort `medium`) : `brief-choix.md` rempli (sujet, `blocs.json`, les 50 mots, les objets déjà validés).
   Il rend un tableau rôle → objet.
6. **Je relis** le tableau : doublons et paires les plus proches nommées, visage au seul soleil ou lune (leur clé : `soleil`, `lune`), porte-titre unique ; puis j'écris
   `maquette/objets/<app>.json` et je lance `scripts/objets.py verifier maquette/objets/<app>.json maquette/blocs/<app>.json` jusqu'au
   code 0 (une erreur par ligne sinon).
7. **Voky valide en QCM, expliqué dans un onglet du « Brouillon des explications » où chaque option est dessinée** (`reference/artefact-brouillon.md`) :
   chaque objet avec son mot, son rang, sa forme, ce qu'il habille ; le bloc principal en vrai objet du sujet, vu de face (« 49a » :
   le mois est un vrai calendrier en papier).
8. **Les objets validés restent dans `maquette/objets/<app>.json`**, seule source des prompts des grilles et des dessins ; rien ne se
   génère avant. Après le choix d'une grille, chaque objet de décor se dessine en une forme (OpenAI, effort medium) et se sème une fois :
   `semer.py --une-fois --ecart 50` (skill `repeter-en-trois-formes`).

*Fini quand : `objets.py verifier` rend le code 0 et Voky a validé les objets, rangés dans `maquette/objets/<app>.json`.*

## Exemple mesuré
Calendrier de kumo (2026-12-10, « 48a », « 64a ») : 3 blocs (mois, réglages, titre), 2 fenêtres de l'en-tête, 4 décors.
Blocs : calendrier en papier (mois, 2), trieur à soufflets (organisation, 22), éphéméride porte-titre (10). En-tête : agenda (4),
chevalet de planning (6). Décor : soleil (jour, 3), semainier (semaine, 5), tampon dateur (date, 7), sablier (temps, 21) ; la feuille
d'automne (novembre, 17) retirée ensuite (« 5d »), sans remplaçant : 9 objets. Écartés : les abstraits, l'almanach (doublon de l'agenda), le télescope (doublon du soleil).
