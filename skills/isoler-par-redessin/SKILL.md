---
name: isoler-par-redessin
description: Isoler un élément d'une page générée (personnage, objet, mot dessiné) en le faisant redessiner seul, sur fond transparent, par Codex depuis une découpe carrée de la page, l'élément au milieu, au lieu de le découper au calcul. Use when un élément d'une page de maquette-par-reference doit devenir une image à part, un calque, un GIF ou un logo, quand Voky trouve une découpe sale (pixels qui traînent, bout de panneau, bord coupé), ou quand un calque de decor-en-calques est à refaire.
---

# Isoler par redessin

Technique de Voky (2026-12-08, nom choisi par lui, « 5b ») : « c'est vraiment la révolution que je viens de trouver ». La découpe au calcul (`decor-en-calques`)
« laisse traîner des pixels en plus et ça gâche la qualité de la page » ; elle reste en secours. L'image envoyée se nomme « une
découpe carrée de notre page, avec l'élément au milieu », jamais « morceau » (Voky, 2026-12-08).

```
 page validée
   │ 1. boîte de l'élément, signes compris
   │ 2. cadrer.py : une découpe carrée, l'élément au milieu (3:2 s'il est large)
   ▼
 Codex : « recreate EXACTLY … ALONE … transparent background »   (3. prompt, 4. génération)
   │ 5. regardé sur orange et zoomé sur le ciel
   ▼
 poser.py : rogné à son contour, bordé de 2 px transparents, posé sur la boîte (même hauteur, centré)   (6.)
   ▼
 montage : image à part, calque ou GIF (skill animer-en-gif)
```

## Les étapes

1. **Boîte de l'élément** sur la page (x0,y0,x1,y1), signes compris (traits d'effort, étincelles, cœurs) : relevée à la main, ou
   prise dans `calques.json` / `inventaire.json` de `decor-en-calques`. Deux personnages côte à côte : une boîte chacun.
   *Fini : la boîte contient l'élément entier et ses signes.*
2. **Découpe carrée** : `uv run -q --with "Pillow>=10.1" python scripts/cadrer.py <page.png> <x0,y0,x1,y1> <decoupe.png>`. Côté 1,25 × le plus
   grand côté, l'élément au centre, la découpe glissée pour rester dans la page ; élément plus de 1,6 fois plus large que haut : découpe
   3:2 (un carré autour d'un mot emporterait toute la scène) ; agrandi à 1 024 px s'il est plus petit.
   *Fini : `decoupe.png` écrit, l'élément au milieu, ses voisins coupés par le bord au besoin.*
3. **Prompt** (`<projet>/maquette/prompts-images/isoler-<nom>.txt`), le modèle ci-dessous : l'élément décrit trait par trait, ses
   voisins nommés pour être retirés. Un personnage d'un univers existant reprend la description du projet, jamais une copie
   (kumo : la phrase `OURS` de `maquette/outils/prompts.py`).
4. **Génération** : Codex, `${CLAUDE_SKILL_DIR}/../maquette-par-reference/scripts/generer-image.sh <prompt> <dossier neuf> <decoupe.png>`
   (16 places par 12 heures, registre du projet ; environ 1 minute par image) ; plafond fermé, l'API (effort medium, complexité basse, la norme ;
   un cran de plus par essai raté) : `generer-image-api.sh <prompt> <dossier neuf> 1024x1024 --genre=element --destination=<zone où l'élément s'affiche, px CSS> --transparent <decoupe.png>` (environ 2 000 jetons en bas ; le voile
   d'alpha y est retiré comme chez Codex ; un voile plus fort, alpha 16 à 27, passe le seuil 15 de `nettoyer-alpha.py` et élargit la
   boîte : tout pixel à plus de 8 px du dessin plein passe à 0, kumo, 82 630 px sur un nuage, 2026-12-08). La découpe carrée
   seule en entrée.
   **Rang** : l'image refaite est d'un rang de plus que la page, son GIF d'un rang encore ; trois générations au plus
   (`maquette-par-reference`, « Trois générations au plus »).
5. **Regarder** : l'image sur orange, à côté de la découpe ; ses bords zoomés ×2 posés sur le ciel de la page ; visage et signes comptés
   contre la découpe. *Fini : aucun voisin, aucun liseré, les signes au complet, le visage tenu (kumo : pas de nez, rien sous la
   bouche) ; sinon un nouvel appel, le défaut écrit dans le prompt.*
6. **Poser** : `uv run -q --with "Pillow>=10.1" --with numpy python scripts/poser.py <generated.png> <x0,y0,x1,y1> <element.png>
   --page <page.png>` : rogné à son contour puis bordé de 2 px transparents (au ras, une forme retournée se lit « coupée »),
   posé sur la hauteur de la boîte, centré ; imprime la pose (`left`, `top`, `width`,
   `height`) et l'écart à la page sous l'élément. Le GIF part de `element.png` (skill `animer-en-gif`).
   *Fini : la pose dans le montage, la capture regardée contre la page.*

## Le prompt

```
Recreate EXACTLY the <élément> at the center of the attached image: <description trait par trait, signes compris>. Keep it
identical to the image: same pose, shape, proportions, outline thickness, colors and face. Draw it ALONE: remove everything else,
<voisins nommés>, the sky, the clouds, the ground and any panel. Transparent background, no shadow, no border. Keep the same
framing: it stays centered, at the same size in the frame.
```

## Mesures

Essai de kumo (2026-12-08, `paillasse/isoler/` de `kumo-maquettes`) : Yier et Bubu du calendrier, le mot « kumo » du
hublot de connexion.

| Mesure | Résultat |
|---|---|
| Alpha | net : 0,4 % de pixels partiels ; aucun liseré au zoom ×2 sur le ciel |
| Contre la découpe au calcul | plus de bout de panneau collé à l'oreille de Bubu, plus de pixels qui traînent |
| Fidélité | même dessin redessiné, pas les mêmes pixels : écart médian 10 à la page ; 22 à 40 % des pixels à plus de 60 (contours décalés de quelques pixels) ; Yier un peu plus large (traits d'effort écartés : 1,42 contre 1,30) |
| Durée | environ 1 minute par image Codex |
| API, effort bas (`quality=low`, complexité medium) | bords aussi nets que Codex ; écart médian 26 (Yier) et 8 (Bubu) ; 2 000 jetons par image ; même voile d'alpha que Codex (28 à 38 % de pixels partiels avant `nettoyer-alpha.py`) ; essai demandé par Voky pour le jour où les places de Codex sont prises, son jugement attendu |

Le fond derrière les éléments ne vient pas de ce skill : il se compose en couches (`composer-le-fond`) ; `repeindre-le-fond`
(`remplir-trous.py`) en secours. **Un personnage qui s'anime à sa place** (le fond derrière lui doit être juste) : l'image entière de la
page validée part à l'API, effort max (`generer-image-api.sh … --page`), une phrase qui le nomme avec ses signes (rayons, étincelles)
et « add nothing in their place » ; le reste ne bouge presque pas (écart médian 2 à 3 sur 255). Sous un masque, l'API inventait le bord
caché par les ours et abîmait le cœur voisin ; sans « add nothing », elle a gardé leurs rayons et ajouté deux étoiles (kumo,
hublot, Voky, 2026-12-15 : « tu lui dis juste d'enlever les 2 ours en bas, c'est tout »).
