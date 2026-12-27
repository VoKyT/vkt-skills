---
name: juger-l-application
description: Faire noter sur 10 l'organisation d'une application ou d'un site ENTIER (toutes les pages ensemble, menu, chemins entre les pages, cohérence), par deux juges neufs, UI et UX, d'après une grille écrite, puis proposer une nouvelle organisation tant que la note est sous 8. Use when Voky veut retravailler le design UI et UX d'une application entière, demande si une application est bien organisée, ou avant de noter ses pages une à une. Pour les blocs d'un seul écran : `noter-les-blocs`.
---

# Juger l'application entière

Voky (2026-12-27) : « un juge d'organisation de l'application […] qui va noter carrément l'entièreté de l'application […] en ayant en input toutes les pages à
chaque fois en one shot […] tant qu'on n'a pas minimum 8, l'organisation de l'application doit être refaite ».

| | `juger-l-application` | `noter-les-blocs` |
|---|---|---|
| Question | Les pages forment-elles un tout où l'on se retrouve ? | Ce bloc est-il réussi ? |
| Reçoit | toutes les pages d'un coup, et la carte des liens | un écran, découpé en blocs |
| Rend | une note pour l'application, une par juge | une note par bloc |
| Ordre | **d'abord** | ensuite : une page déplacée ou réunie annule ses notes |

## Étapes

1. **Le dossier du juge**, fait par script depuis la version en cours, la même pour toutes les images :
   - `planche-<format>.png` : toutes les pages côte à côte, dans l'ordre du menu, leur nom dessous (bureau 1920 × 1080, téléphone 393 × 852) ;
   - `pages/<format>/<nn>-<page>-<écran>.png` : chaque page écran par écran, pour lire ce que la planche rend trop petit ;
   - `liens.json` : pour chaque page, son adresse, son titre, les liens et boutons qui en partent (libellé, cible) ; menu et pied notés une seule fois ;
   - `taches.md` : ce que l'application sert à faire, et les 3 à 7 tâches principales de ses visiteurs, tirées de `SPEC.md`, sans avis sur le design.
   - **Les données d'essai montrent tous les boutons que la vraie page a** : chaque action de `liens.json` se voit sur l'image de sa page (2026-12-27 : un champ oublié
     cachait « Modifier », le juge a compté une tâche impossible).
   - Les pages qui suivent un geste (enregistré, envoyé, supprimé, refusé) y sont, une par sorte de geste : le critère 13 se juge sur elles.
   - `decisions.md` dit aussi le dessin voulu par Voky (un objet par fenêtre, ordre des panneaux, longueur des aides), pas seulement l'organisation : sinon le juge UI
     le compte comme un écart (critères 8 à 10).
   *Fini quand : chaque page de `liens.json` est sur la planche des deux formats, sans écran de chargement.*
2. **Deux juges neufs ensemble**, UI et UX, à l'aveugle : rôles `sonnet`, effort `medium` et `#juge-application-ux`, brief ci-dessous,
   grille [grille.md](grille.md). La note de l'application est la plus basse des deux.
3. **8 ou plus chez les deux** : l'organisation est gardée ; les pages passent à `noter-les-blocs`.
   **Sous 8, trier d'abord les causes à l'image** : ce qui vient du dossier (donnée d'essai, décision oubliée) ou d'un mot se corrige et deux juges neufs renotent ; seul ce
   qui touche l'organisation (pages, menu, chemins) passe à l'étape 4.
4. **Sous 8 pour l'organisation** : trois organisations différentes au plus, en plans gris (carte des pages, menu, chemin de chaque tâche en nombre de gestes), tirées des causes nommées par
   les juges. Deux juges neufs notent chacune et l'actuelle, mêlées sans dire laquelle est en place. La mieux notée se montre à Voky, l'actuelle à côté.
   **Rien ne se déplace dans l'application avant son code** : une note sous 8 ouvre un essai, jamais un changement.
5. **Après son code** : construire, refaire le dossier, deux juges neufs. Trois tours au plus, puis montrer les notes telles quelles.
   Un critère que Voky a tranché entre dans « décisions » du brief et ne baisse plus la note.

## Le brief du juge

> Tu es un designer <UI | UX>, neuf. Tu notes l'organisation d'une application ENTIÈRE, pas la beauté d'une page. Lis `grille.md`, `taches.md`, `liens.json`, regarde les
> deux planches, puis les pages écran par écran. Fais chaque tâche de `taches.md` à la main, de lien en lien, et compte les gestes.
> Décisions de Voky, hors note : `<liste>`. Tu ne sais pas ce qui a été changé ni les notes d'avant ; ne les cherche pas.
> Rends UNIQUEMENT ce JSON : `{"juge": "UI|UX", "criteres": [{"n", "etat": "tenu|presque|raté", "preuve": "<pages, libellés, gestes>"}], "taches": [{"tache",
> "chemin": ["<page>"], "gestes": <n>, "ou_ca_bloque"}], "note": <0 à 10>, "ligne": "<conditions>", "pour_atteindre_8": ["<geste précis, pages>"],
> "meilleure_organisation": "<carte des pages, si une autre serait plus claire>", "critere_manquant": "<critère que la grille n'a pas, sinon vide>", "non_vus": []}`.

Un `critere_manquant` ne change pas la note du tour : juste et valable partout, il entre dans la grille avant le tour suivant, et tout se renote avec elle.
