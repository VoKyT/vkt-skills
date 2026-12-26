---
name: fouiller-le-contexte
description: Fouiller le contexte d'un élément avant d'écrire le prompt qui le génère ou l'anime (image, GIF, page, objet répété) : le projet, la page, le métier ou l'histoire qu'elle raconte, le sens de chaque objet, écrits dans une fiche de contexte avec ses sources. Use when un prompt de génération d'image ou de GIF est à écrire ou à refaire, quand un générateur rend un résultat générique ou hors sujet, ou quand Voky dit qu'un prompt ne respecte pas le contexte.
---

# Fouiller le contexte

Voky, 2026-12-09 : « Il faut pas donner des prompts au hasard. Il faut qu'il y ait toujours un respect du contexte. Donc le contexte,
il faut le fouiller. Et être assuré de l'avoir avant de continuer. » Un prompt part d'une **fiche de contexte**, jamais d'une formule
générique.

## Les étapes

1. **Le projet** : `CLAUDE.md`, `SPEC.md`, `CONTEXT.md` du dépôt où vit l'élément (son dossier dit lequel) : ce qu'est le site, à
   qui il parle, son univers, ses personnages, ses couleurs (valeurs exactes).
2. **La page** : son histoire (le prompt qui l'a peinte : `gen/<page>/prompt.txt`, `prompts_pages.py`), ses vrais textes (fiche de
   profil, `textes-profils/`), ce que le visiteur y vient faire.
3. **L'élément** : ce qu'il montre, et le sens de chaque objet relié à la page. Un prompt d'avant (`montage.json`, `job.json`) dit ce
   qu'on a demandé, pas pourquoi : il ne remplace pas les étapes 1 et 2.
4. **La fiche de contexte** (`contexte.md`, à côté du prompt) : 5 à 12 lignes, chaque fait suivi de sa source (chemin) ; une lecture
   du maître se marque « lecture, non écrite ».
5. **L'inventaire des objets, par un agent neuf** (Voky, 2026-12-09 : « il y a un agent qui récupère l'image initiale et qui décrit
   tous les objets qu'il y a à l'intérieur ») : la fiche faite, un agent (`sonnet`, effort `medium`) ouvre l'image de départ, la regarde en
   recadrages agrandis et rend chaque objet visible, même petit : forme, couleurs, rendu, place, état (combien de coches, ce que
   tient le personnage, où il regarde), avec un nom anglais court pour le prompt ; il ne propose aucune animation. Brief :
   `exemples/qa-engineer/brief-inventaire.md`.
6. **Le prompt part de la fiche et de l'inventaire**, dans cet ordre : le contexte (site, page, métier), chaque objet de l'inventaire
   avec son sens et ce qu'il fait, l'histoire que l'élément raconte (pour un GIF : une action du métier qui boucle), puis les règles
   (couleurs, style, format). Il est créatif à partir des objets : il peut ajouter ce qui sert l'histoire (une pluie de coches vertes
   qui entrent dans le carnet pour dire que les tests passent), jamais un objet hors du métier.

*Fini quand : chaque objet de l'inventaire a un sens tiré d'une source et une action dans le prompt, et rien d'inventé n'est sans marque. Un sens
introuvable : QCM à Voky avant toute génération.*

## Exemple mesuré

GIF de la scène du QA Engineer d'ACME (2026-12-09, API payante de Nano Banana 3) : le prompt générique (« small gentle motions »)
donnait 4 % de pixels changés d'une image à la suivante ; le prompt tiré du métier (il lance les tests, repère l'anomalie, la note,
l'automatisation coche le reste, il se réjouit, puis revient) donne 38 % et une histoire lisible, 16 images en 2K, 0,08 $. Fiche et
prompt : `exemples/qa-engineer/`.
