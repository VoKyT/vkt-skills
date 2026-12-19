---
name: repeter-en-trois-formes
description: Remplacer les objets qui se répètent dans une page générée (nuages, étoiles, fleurs, étincelles) par trois formes différentes, chacune redessinée seule, puis les semer par script dans le ciel libre, en miroir et en tailles variées, jusqu'à 25 % de ciel visible. Use when une page composée (composer-le-fond) reçoit ses nuages ou ses petits objets répétés, quand une page multiplie un même objet à chaque génération, ou quand le ciel visible d'une page composée sort de 20 à 30 %.
---

# Répéter en trois formes

Décision de Voky (2026-12-08, « 4a », PROMPT-20261208-001 de kumo) : pour chaque objet qui se répète dans une page, trois
formes suffisent, variées par miroir et par taille, posées par un script dans les espaces vides, jamais sur un bloc HTML ni sur un
élément. Trois formes par page : le répertoire grandit de page en page (Voky l'accepte). Un personnage (la grande étoile souriante
du calendrier de kumo) n'est pas un objet répété : il reste un élément.

**Chaque forme une fois, plus de doublon** (Voky, 2026-12-11 : « tu vas mettre les 3 formes différentes en une seule fois […]
Finalement, on ne fera plus de duplication ») : trois formes, trois objets posés (3 nuages, 3 buissons, 3 fleurs), jamais deux fois la
même forme, miroir compris.

**Des nuages simples, rien d'autre** (Voky, 2026-12-13 : « des vrais nuages. Et pas des nuages arc-en-ciel […] des nuages sans
décor ») : chaque forme de nuage est un nuage seul, blanc nuancé de violet très clair, sans arc-en-ciel, étoile, objet ni visage
posé dessus ; le prompt le dit, et une forme qui en porte se refait.

**Les nuages dans la moitié haute de l'écran seulement** (Voky, 2026-12-11 : « la première moitié en partant du haut de l'écran et pas
en bas ») : chaque nuage tient tout entier au-dessus de la moitié de la hauteur.

**Le fond n'est pas du décor** (Voky, 2026-12-11 : « des choses qui ne sont pas comptées dans les éléments du décor ») : sans la règle
des 5 %, dans l'ordre des couches de `composer-le-fond`. Un nuage ne touche jamais un grand bloc ; il passe derrière l'en-tête
(« quand je dis pas cachés derrière l'interface, c'est pas les grands panneaux. Tu peux les mettre derrière le header »), tout entier
dans l'écran (moins de 5 m, `composer-le-fond`), 25 % de lui au moins dans le ciel visible ; sans place à sa hauteur, il rapetisse
par pas de 10 % (calendrier de kumo, le mois étiré au bord : 0,55 à 0,72 m entre l'en-tête et le haut de l'écran). Buissons, puis fleurs devant eux, devant l'arbre et derrière les personnages et
les blocs, 60 % de chacun visible (« je les vois pas du tout » à 30 % derrière l'arbre). Kumo : `nuages-fond.py`, `bande-sol.py`.

**Un visage seulement sur un objet unique** (Voky, 2026-12-10 : « le soleil, on est sûr de le voir qu'une seule fois, donc on va
mettre un visage dessus », « mettre des fleurs partout comme ça, je suis pas fan ») : un objet répété (fleur, buisson, nuage,
étincelle) n'a pas de visage ; le prompt de ses formes le dit (« no face »). Le mignon des formes répétées vient du style.

**Le dépôt laisse de l'air** (Voky, 2026-12-10 : « trop d'éléments l'un par-dessus l'autre […] t'as même pas laissé d'espace pour
mettre nos ours », puis « tous les éléments qui servent de décoration […] impactés par ces 5 % d'espace, afin que tous les objets
aient un petit espace pour être visibles ») : entre deux objets de décor déposés (étincelles, éléments posés au sol ; le fond, plus haut,
en est exempté depuis le 2026-12-11), au moins **5 % de la largeur de l'écran** d'un contour à l'autre (96 px à 1920, 20 px à 393 ; 10 % d'abord :
7 objets seulement tenaient dans 1920 px, « 27d »), aucun objet sur un autre ; l'arrière-plan (colline, ciel) ne compte pas.
`semer.py` le tient par défaut (`--ecart`, 5 % de la largeur de la capture). *Mesuré à chaque composition : le plus petit écart
entre deux objets, dans le rendu.*

```
 page validée ──► 3 exemplaires de formes différentes ──► isoler-par-redessin ×3 ──► agent vérificateur (high)
                                                                                          │
 capture de l'artboard sans les formes ──► semer.py --capture ──► poses.json ──► montage ──► mesurer-ciel.py : 20 à 30 %
```

## Les étapes

1. **Relever les objets répétés** de la page : ce qui revient au moins trois fois, même sorte, sans rôle propre (nuages,
   étoiles, fleurs, étincelles). *Fini : la liste des objets, chacun avec ses exemplaires sur la page.*
2. **Choisir trois exemplaires** par objet, de silhouettes différentes (nombre de bosses ou de branches, rapport largeur sur
   hauteur, symétrie). *Fini : trois boîtes par objet.*
3. **Isoler chacun** : skill `isoler-par-redessin` (Codex, l'API quand il est plein), posé à l'échelle de la page
   par `poser.py`, alpha nettoyé. *Fini : trois images par objet, regardées sur orange, à l'échelle de la page.*
4. **Vérifier les formes** : un agent vérificateur neuf (`sonnet`, effort `high`) répond, par objet, « les trois formes sont-elles
   différentes ? », sortie écrite dans un fichier (`verdict.md`) ; une forme jugée trop proche se refait (étape 2).
   *Fini : verdict écrit, aucune paire trop proche.*
5. **Capturer** l'artboard composé sans les formes : ciel, bande du sol, décor, nuage-titre, interface (rendu du projet).
   *Fini : capture au format de l'artboard.*
6. **Semer** : `semer.py --capture <capture.png> --formes <a> <b> <c> --cible 0.25 --graine 1 > poses.json`. Le ciel visible est le
   ciel de `mesurer-ciel.py` sur la capture ; le ciel libre, le même érodé de 24 px (aucune forme à moins de 24 px d'un bloc, d'un
   élément ni de la bande ; deux formes à 5 % de la largeur au moins, ci-dessus ; le cadre d'un GIF du calendrier de kumo déborde de sa pose de 11,4 px au plus). Chaque pose prend la
   forme la moins servie, une taille de 0,6 à 1,2 fois la sienne, un miroir une fois sur deux, la place la plus éloignée des
   formes déjà posées ; le semis s'arrête quand le ciel visible descend à la cible, ou faute de place (message sur stderr).
   *Fini : `poses.json`, et la ligne stderr qui dit le ciel visible atteint.*
7. **Poser** dans la couche 1 (`composer-le-fond`) : chaque pose en `left: x; top: y; width: largeur` (hauteur à l'échelle),
   `transform: scaleX(-1)` si `miroir`. Capturer, puis `mesurer-ciel.py` : hors de 20 à 30 %, nouveau semis, cible corrigée de
   l'écart mesuré (ou autre graine). *Fini : ciel visible de 20 à 30 %, capture regardée : aucune forme sur un bloc ni un
   élément.*

## Mesures

Capture simulée du calendrier de kumo (2026-12-08 : ciel CSS, bande du sol, éléments, blocs en blanc), trois nuages de synthèse
de 190 à 280 px : ciel visible 28,2 %, ciel libre érodé 16,0 % ; 9 formes semées en 4,6 s (les trois formes, miroirs des deux
sortes) ; ciel visible mesuré ensuite à 25,0 %. La cible se compare au ciel visible, jamais au ciel libre érodé : comparée à lui,
cette page ne recevait aucun nuage.
Une simulation ne prévoit pas le ciel réel : les vraies captures (lueurs blanches comprises) donnent 19,8 % au calendrier et
18,2 % aux apps avant tout nuage (2026-12-09), soit environ 3 points de lueurs. Semer sur une vraie capture (`--capture`).

## Les commandes

`${CLAUDE_SKILL_DIR}/scripts/semer.py`, lancé par `uv run -q --with Pillow --with numpy --with scipy python` ;
inscrit au registre des pics (`reference/memoire.md`). Des objets à taille réelle (buissons, fleurs, nuages près des ours) se
sèment à `--hauteur <px>`, la hauteur cible de `proportions.py --cible` (skill `respecter-les-proportions`).

| Geste | Commande |
|---|---|
| Semer depuis une capture | `semer.py --capture <capture.png> --formes <a.png> <b.png> <c.png> [--cible 0.25] [--graine 1] [--marge 24] [--ecart <px>] [--hauteur <px>] > poses.json` |
| Semer depuis des masques faits | `semer.py --libres <libres.png> [--ciel <ciel.png>] --formes …` (blanc = libre ; `ciel` = `libres` par défaut) |
| Tester | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -q -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |
