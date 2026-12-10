---
name: repeindre-le-fond
description: Repeindre le fond d'une page générée sous un masque, la page gardée au pixel ailleurs : ciel et nuages par une retouche de l'API derrière des éléments retirés et l'interface peinte, surfaces lisses au calcul, ciel trop foncé plafonné, écrans d'une page haute raccordés ; abandonnée le 2026-12-08 au profit de composer-le-fond, gardée en secours. Use when des éléments isolés (isoler-par-redessin, decor-en-calques) laissent leur place à repeindre, quand l'interface peinte (titres, panneaux, boutons) doit sortir du fond, quand le ciel d'une page est plus foncé que #a2e0f5 (le mesurer, le plafonner), ou quand les écrans d'une page de profil se raccordent en une page entière.
---

# Repeindre le fond

**Abandonnée le 2026-12-08 au profit de `composer-le-fond`, gardée en secours** (Voky, PROMPT-20261208-001 de kumo) : au-delà
de ~40 % de trous, la retouche rendait des trous transparents ou noirs (84 % refusés dans les cinq efforts) et des traces de
l'interface peinte ; le fond se compose désormais. Restent en service : `plafonner-ciel.py --mesurer` (`maquette-par-reference`,
mesure d'un ciel) et `harmonique` de `remplir-trous.py` (`bande.py` de `composer-le-fond` y remplit les effacés).

Hors des trous, la page reste au pixel ; dedans, ciel et nuages seuls, raccordés à l'entour. Né dans `decor-en-calques`
(2026-11-19), séparé le 2026-12-08 (Voky, « 6a » : une technique par skill). **Rang** : le repeint est d'une génération de plus
que la page (3e pour une page faite depuis sa miniature, la dernière) : rien ne se génère depuis le fond repeint
(`maquette-par-reference`, « Trois générations au plus »).

```
 page entière validée
   ├─► 1. raccorder-ecrans.py : page de profil plus haute qu'une image → <entiere>.png (+ _a-repeindre.png)
   │   trous.png : masque RGBA, alpha < 128 = à repeindre ; de decouper.py (decor-en-calques : calques,
   │   interface, éléments effacés ; surfaces.png à part), de _a-repeindre.png, ou tout masque au même format
   │   élément redessiné (isoler-par-redessin) : son contour posé, élargi de 16 px, jamais sa boîte ; le tout sous 50 % de la page
   ├─► 3. remplir-trous.py : ciel et nuages par l'API, surfaces par calcul → fond.png
   └─► 4. plafonner-ciel.py : le ciel du fond jamais plus foncé que #a2e0f5
```

## Les étapes

1. **Raccorder les écrans** d'une page de profil, plus haute qu'une image de l'API (`raccorder-ecrans.py`, § Les commandes).
   *Fini : code 0, ou code 1 et `_a-repeindre.png` joint aux trous ; les zooms (`--zooms`) regardés de sa main.*
2. **Trous sous la moitié de la page.** Au-delà, l'API les rend noirs ou transparents à chaque appel, quel que soit l'effort
   (kumo : 88 % de trous, 68 à 83 % rendus noirs, 2026-12-07 ; 84 %, refusé dans les cinq efforts, 10 à 56 % transparents,
   2026-12-08). Un élément redessiné (`isoler-par-redessin`) laisse le trou de son **contour** posé, élargi de 16 px (le redessin
   décale les contours de quelques pixels), jamais celui de sa boîte : les coins d'une boîte sont du ciel déjà juste. L'interface
   peinte n'entre que là où le HTML ne la couvre pas (blocs opaques rentrés de 8 px). *Fini : part de la page en trous mesurée, sous 50 %.*
3. **Remplir les trous** (`remplir-trous.py`, un appel API par page, sans accord à demander : Voky,
   « autant que nécessaire » ; clé lue dans le fichier `MAQUETTE_CLE_ENV`, le `.env` de MyApp par défaut) : sous chaque groupe et sous
   l'interface, ciel et nuages seuls ; hors des trous, la page reste au pixel. Les trous partent remplis de #a2e0f5 et le prompt n'écrit
   aucune couleur (sinon : trous noirs, ciel pâli, prairies inventées, 2026-11-27) ; une retouche noire ou transparente s'arrête en code 1.
   La retouche se raccorde en ton à la page au bord des trous (couture : ΔE médian 4,4 à 6,2 sans, 0,9 à 1,9 avec), et sa forme déborde
   sur le fond de la page (ciel, nuages) tant qu'elle en diffère, à 160 px au plus : un nuage peint à cheval sur un trou n'y est plus
   coupé droit (`etendre`, 0,7 à 1,8 % de la page sur trois repeints) ; `etendre` ne prend que le ciel de la page (`commun.ciel_de_page`,
   pas la porte bleu clair d'un coffre) et jamais la matière d'une carte qui porte une surface (son liseré, son ombre). Une surface
   (`--surfaces surfaces.png`) ne part pas à l'API, qui y peignait du ciel, des plaques roses ou des marches (Confidentialité, Nous
   contacter, FAQ, 2026-11-30) : elle se repeint par calcul, équation de Laplace exacte depuis la carte qui l'entoure (une carte
   lisse et vide) ; sans autre trou, aucun appel. Page à très grands
   trous où un bout de nuage resté entre deux trous se voit coupé : `--entiere` garde l'image de l'API, qui redessine aussi le décor gardé.
   Une page plus haute que 3 840 px (page de profil raccordée par `raccorder-ecrans.py`) se repeint par tranches, un appel par
   tranche, chaque groupe de trous en entier dans une seule tranche avec 256 px de page autour (un groupe plus haut qu'une tranche
   s'y coupe en morceaux), et les raccords qu'aucun fondu n'a joints (`<entiere>_a-repeindre.png`) s'ajoutent à ses trous. De haut en
   bas, chaque tranche voit ce que les précédentes ont repeint, ne repeint que le reste et se raccorde en ton à la page et à elles.
   *Fini : sous chaque groupe, un paysage qui continue l'entour, sans silhouette plate ni reste.*
4. **Plafonner le ciel** par calcul sur le fond seul (`plafonner-ciel.py`, jamais plus foncé que #a2e0f5 ; le ciel seul, les nuages
   ne bougent pas). *Fini : code 0 ; un code 1 dit la part du ciel encore trop foncée ou les marches de l'éclaircissement.*

## Ce qui a échoué (mesuré le 2026-11-19, ne pas refaire)

| Essai | Défaut |
|---|---|
| Trou rempli par le ciel d'une retouche entière | silhouette plate visible avant l'apparition |
| Ciel plafonné par la couleur limite partout où `commun.ciel` voit du ciel | bande bleue de l'arc-en-ciel aplatie, petit nuage bleuté effacé : `plafonner-ciel.py` coupe le ciel aux bords nets et éclaircit le ciel seul, nuages et décor intacts (Voky, « 4b » ; autres essais : sa doc) |
| Eau à reflets jugée par ses petits trous (grain), ou par la teinte du ciel le plus proche (2026-11-30) | grain : le texte peint sur le ciel et le bord déchiqueté d'un nuage en font autant ; teinte proche : le haut de page, plus bleu que le ciel du dessous, sortait du ciel ; c'est la rugosité du cœur qui sépare (`commun.RUGUEUX`) |
| Surface repeinte par une grille grossière puis surrelaxation, ou par une cascade de Jacobi (2026-11-30) | 2 niveaux d'écart à la solution exacte (grille), 16 à 64 et un creux au centre d'une grande carte (cascade) : résolution directe (`harmonique`) |
| Surface repeinte par l'API guidée (Poisson sur sa retouche, FAQ) | un appel de plus, et le grain de l'API dans la carte au contraste poussé : le calcul seul |
| Écran 1 repeint sous un masque dans la page entière, l'écran 2 gardé au pixel (2026-11-20) | sept essais sur sept : l'outil recompose ce qu'on lui masque, peint jusqu'au bord du masque et re-rend toute l'image (dérive de ton, écart moyen 15) ; l'écran 2 coupe ses formes net à la limite : la page se régénère à neuf (Voky, « 1a ») |

## Les commandes

Scripts du skill par leur chemin entier (`${CLAUDE_SKILL_DIR}/scripts/…`). Ils importent le `commun.py` de
`decor-en-calques` par chemin (une seule source), donc passent par le registre des pics : avant de lancer, lire
`decor-en-calques` § Les commandes (réservation, attente, messages `creneau :`, arrière-plan).

| Geste | Commande |
|---|---|
| Raccorder les écrans d'une page de profil | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/raccorder-ecrans.py <écran1.png> <écran2.png> <écran3.png> <entiere.png> [--zooms <dossier/>]` : fondu sur le ciel et les nuages sans arête, chaque écran au pixel ailleurs ; `<entiere>.json` (y de chaque écran, chaque raccord) ; code 1 : `<entiere>_a-repeindre.png`, à joindre aux trous |
| Remplir les trous | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/remplir-trous.py <page.png> <sortie/trous.png> <sortie/> [prompt.txt] [--entiere] [--surfaces <sortie/surfaces.png>]` : `--surfaces` (de `decouper.py --surface`) repeintes par calcul, sans l'API |
| Plafonner le ciel du fond ; mesurer un ciel | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/plafonner-ciel.py <fond.png> <sortie.png>` ; `… plafonner-ciel.py <image.png> --mesurer [--ecart 2] [--carte <carte.png>] [--ouvert 40] [--brute <page.png>]` : code 1 si une plage du ciel de 1 024 px ou plus (`PLAGE_MESURE` : un grain plus petit est un bout de décor) est à plus de `--ecart` L* sous #a2e0f5 (0,5 par défaut) ; `--ouvert N` ne compte que le ciel à plus de N px de tout le reste (page qui peint ses panneaux : leurs ombres) ; une page générée se refait au-delà de 2 ; la carte montre le ciel compté en vert, ses plages trop foncées en rouge, sous une clé ; `--brute` (la page avant plafonnement) : le ciel se cherche sur elle, comme le plafonnement le cherche, et la mesure compte aussi les marches de l'éclaircissement (un assombrissement, fonçage des fantômes, n'en fait pas), que le plafonnement compte toujours (code 1 s'il y en a) |
| Tester les scripts | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |

## Coûts

- Trous : un appel API par page, par tranche de 3 840 px au-delà (`gpt-image-2.6-sunburst`, effort `medium`, `commun.EFFORT`), environ
  2 700 jetons de sortie, notés dans `job.json`. L'appel est direct : `route_media.py` n'envoie pas de masque.
