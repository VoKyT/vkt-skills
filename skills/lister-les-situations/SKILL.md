---
name: lister-les-situations
description: Dresser, avant de coder ou de corriger une logique à plusieurs chemins (calcul de créneaux, agenda, paiement, droits, états d'un écran), le tableau de toutes les situations possibles en entrée, chacune avec ce que le code doit faire, le test qui la couvre et les doutes que Voky tranche en QCM ; chaque ligne devient un test. Use when une fonction ou un écran a beaucoup de chemins possibles (au brainstorming ou avant le plan), quand Voky trouve un cas que l'application ne gère pas (« cette situation n'est pas programmée »), ou avant de livrer une règle métier qui lit des données externes.
---

# Lister les situations

Né le 2026-12-21 : un long événement dans l'agenda n'a pas empêché « Déplacer cette séance » de proposer ce jour-là.
Voky : « il faut prendre pour habitude de citer toutes les situations de logique qui sont possibles afin de les programmer dans notre
application […] un agent ou un skill qui doit être lancé lorsqu'un programme devient complexe ». Première passe (calendrier) : 52
situations, 13 sans aucun test (`kumo/.superpowers/situations-calendrier.md`).

## Quand
- Au brainstorming d'une fonction qui lit des données qu'on ne contrôle pas (agenda, paiement, API) ou qui a des états (attente, erreur,
  vide, pause), avant le plan : le tableau entre dans la spec.
- Quand Voky signale un cas raté : le tableau du module se refait, pas seulement la ligne du cas.

## La boucle
1. **Un agent qui ne fait que lire** (rôle `refutateur` de `reference/choix-agents.md`, 15 min au plus) dresse le tableau, brief ci-dessous.
2. **Le maître rouvre chaque « AUCUN test » et chaque piste** sur le code (`fichier:ligne`) : un rapport d'agent est une affirmation.
3. **Les doutes vont à Voky en QCM** (une question par conséquence, avec un dessin dans le brouillon) ; ce que le code fait déjà de
   sensé se garde sans question.
4. **Chaque ligne tranchée devient un test** avant le code (`superpowers:test-driven-development`) : d'abord rouge sur le cas, puis vert.
5. Le tableau reste à côté de la spec du module et se met à jour à chaque cas nouveau.

## Le brief de l'agent
> Lecture seule : tu n'écris qu'un fichier, ton rendu. Dresse le tableau de toutes les situations d'entrée de `<module, fichiers>` :
> `situation | ce que fait le code (fichier:ligne) | test qui la couvre (fichier:ligne) ou AUCUN | ce que l'utilisateur attendrait | doute
> à trancher (oui/non)`, trié du plus probable au moins probable dans la vraie vie. Croise au moins les axes ci-dessous. Si un cas raté
> est connu, ajoute « Pistes » : chaque chemin du code qui le laisserait passer, et un essai qui les départage. Fin : chemin du fichier,
> nombre de situations, nombre sans test, les 5 plus graves.

## Les axes à croiser
- **Donnée lue** : présente, absente, vide, illisible, en double, arrivée après la lecture, ancienne en cache, d'une autre source (autre
  agenda, autre compte, partagé).
- **Statut** : occupé, disponible, provisoire, refusé, annulé, sans réponse.
- **Durée et temps** : instant, heure fixe, journée entière, plusieurs jours, à cheval sur minuit, récurrent et ses exceptions, changement
  d'heure, fuseau, jour férié, week-end.
- **Qui** : chaque membre, les deux, un tiers ; ses horaires propres (travail, trajet).
- **État de l'application** : en pause, en écriture, figé, erreur de l'autre membre, session expirée, deux gestes en même temps.
- **Bornes** : premier et dernier jour, écart minimum, horizon, liste pleine, aucune possibilité.

## Pièges
- Un test qui porte le nom d'une situation ne prouve pas qu'il la couvre : l'agent cite la ligne de l'assertion.
- Le moteur peut être juste et la lecture fausse : ce cas passait le calcul, l'événement n'arrivait pas jusqu'à lui.
