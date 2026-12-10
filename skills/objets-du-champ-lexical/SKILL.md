---
name: objets-du-champ-lexical
description: Choisir les objets qui habillent une application d'après le champ lexical de son sujet (les 50 mots les plus associés, JeuxDeMots) : un par bloc, un par fenêtre de l'en-tête, le décor jusqu'à 10 en tout, une forme chacun, vérifiés par script avant la validation de Voky. Use when une application ou une page reçoit ses objets, son décor ou son porte-titre, quand Voky trouve un design hors sujet (des nuages partout, des objets qui font doublon), ou que les objets d'une nouvelle application se préparent (étapes 4 à 8 de `nouvelle-application`).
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
- **Le décor complète jusqu'à 10** (`role: "decor"`) ; si blocs et fenêtres de l'en-tête dépassent 10, la structure se revoit avec Voky.
- **Une seule forme par objet** : « Laissons tomber les deuxièmes formes ».
- **Dissemblables** : « il faut pas des objets qui sont trop en lien entre eux, parce que sinon ça fait doublon » (pas deux livres, deux
  grilles, deux objets du ciel ; aucun qui double un bloc).
- **Un seul porte-titre : l'objet du bloc titre**, avec un padding généreux autour des mots ; sans bloc titre, aucun.
- **Visage seulement sur un objet unique**, jamais sur un objet de décor (l'agent en mettait un au soleil) ; tout de face.

## Les étapes
4. **Les 50 mots** : `scripts/mots.py <sujet> --n 50` (JeuxDeMots, LIRMM ; poids = vitesse à laquelle les joueurs y pensent). Pas 20 :
   les premiers mots sont souvent abstraits, et 20 mots donnaient des doublons (Voky : « on va pas se limiter à 20 mots, mais plutôt 50 »).
5. **Le choix, par un agent neuf** (effort medium) : `brief-choix.md` rempli (sujet, `blocs.json`, les 50 mots, les objets déjà validés).
   Il rend un tableau rôle → objet.
6. **Je relis** le tableau : doublons et paires les plus proches nommées, visage retiré du décor, porte-titre unique ; puis j'écris
   `maquette/objets/<app>.json` et je lance `scripts/objets.py verifier maquette/objets/<app>.json maquette/blocs/<app>.json` jusqu'au
   code 0 (une erreur par ligne sinon).
7. **Voky valide en QCM, expliqué par un artefact où chaque option est dessinée** (titre « ACME PLUS mockups · … » pour kumo) :
   chaque objet avec son mot, son rang, sa forme, ce qu'il habille ; le bloc principal en vrai objet du sujet, vu de face (« 49a » :
   le mois est un vrai calendrier en papier).
8. **Les objets validés restent dans `maquette/objets/<app>.json`**, seule source des prompts des grilles et des dessins ; rien ne se
   génère avant. Après le choix d'une grille, chaque objet de décor se dessine en une forme (OpenAI, effort medium) et se sème une fois :
   `semer.py --une-fois --ecart 50` (skill `repeter-en-trois-formes`).

*Fini quand : `objets.py verifier` rend le code 0 et Voky a validé les objets, rangés dans `maquette/objets/<app>.json`.*

## Exemple mesuré
Calendrier de kumo (2026-12-10, « 48a », « 64a ») : 3 blocs (mois, réglages, titre), 2 fenêtres de l'en-tête, 5 décors.
Blocs : calendrier en papier (mois, 2), trieur à soufflets (organisation, 22), éphéméride porte-titre (10). En-tête : agenda (4),
chevalet de planning (6). Décor : soleil (jour, 3), semainier (semaine, 5), tampon dateur (date, 7), sablier (temps, 21), feuille
d'automne (novembre, 17). Écartés : les abstraits, l'almanach (doublon de l'agenda), le télescope (doublon du soleil).
