---
name: animer-en-gif
description: Animer sur place, en GIF, un élément isolé d'une page générée (calque, image à part, illustration), l'original fixe gardé pour le mouvement réduit ; apparition au défilement et vies CSS des éléments sans GIF. Use when un élément isolé (isoler-par-redessin, decor-en-calques) doit bouger dans la page, quand Voky veut que le décor vive (groupes qui apparaissent au défilement, étoiles qui scintillent, plantes qui se balancent), ou qu'un GIF déjà fait est à reposer, recaler ou comparer dans un autre effort.
---

# Animer en GIF

Voky (2026-11-20) : « quand t'as fini d'isoler les éléments d'une page générée, tu peux le transformer en gif et le mettre dans
notre page en pensant à stocker l'original ». Né dans `decor-en-calques`, séparé le 2026-12-08 (Voky, « 6a » : une technique par
skill). **Rang** : un GIF est d'une génération de plus que son élément (un calque d'une page faite depuis sa miniature : 3e, la
dernière) : rien ne se génère depuis un GIF (`maquette-par-reference`, « Trois générations au plus »).

```
 élément isolé (isoler-par-redessin : element.png ; decor-en-calques : calque, scène, illustration)
   ├─► 1. generer-nb3.py (8 images), decouper-planche.py, animer-gif.py --reposer → element.gif, original.png, job.json ; corps mesuré (fantomes.py)
   ├─► 2. pose : <picture>, l'original en mouvement réduit, par le contour utile de job.json
   └─► 3. apparitions.mjs ; vue plein écran du canevas montrée à Voky
```

## Les étapes

1. **Animer** : le prompt du GIF part de la fiche de contexte de l'élément (skill `fouiller-le-contexte`) : il raconte une action
   du métier de la page, jamais des mouvements génériques (Voky, 2026-12-09). Chaque élément isolé (calque, scène, illustration) devient
   un GIF animé sur place, 8 images de 400 ms par Nano Banana 3 (la norme, plus bas ; l'ancienne voie, `animer-gif.py` par OpenAI en
   9 images de 160 ms, est refusée par le vérificateur depuis le 2026-12-11), fond transparent, petits mouvements, couleur de la mascotte écrite dans le prompt ; ce que l'original cache sous sa transparence,
   le ciel de la page sous un calque, ne part pas à l'API, qui y peignait ciel et nuages). Un élément sans personnage
   (`montage.json` : `"sans_fantome": true`) le dit dans son prompt : un prompt commun faisait inventer des fantômes à un bâtiment.
   Un GIF bouge sans se déplacer : un élément coincé entre des blocs ou coupé par le bord de la page s'anime aussi ; coupé net par le
   bord de son image (tronc d'une branche au bord de la page), il part avec 120 px de marge transparente de ce côté, le surplus posé
   hors de la page : sans elle, l'API prolonge la coupe dans l'image voisine de sa planche et l'élément glisse (kumo, branche des
   apps, 36 px de glissement sans, 2 px avec, 2026-12-08). `--recaler` cale chaque image sur le bas du dessin : il fait trembler un
   élément dont le bas bouge (cœur qui se balance au bout d'une branche) ; sans lui dans ce cas. Une pancarte
   animée : une faute de ses mots se corrige dans le prompt même du GIF ; ses versions par langue : `decor-en-calques`,
   étape 6.
   Une fenêtre de case dont l'illustration dépasse du cadre (un ruban, une bulle) : l'original part à l'API en **rectangle plein**, sa
   bande transparente et ses coins comblés du ciel de la fenêtre, la saillie recollée au pixel ; avec la bande, l'API refaisait la
   fenêtre en plein cadre et décalait la saillie de 18 px (3 à 5 px en rectangle plein). À la pose, la bande du bord de l'API s'ôte et
   la saillie hors du cadre reste l'original, immobile (2026-12-06, Product Manager ; essai dans `acme-site`,
   `paillasse/agents/p-product-manager-1206/gif/` : `plein.py`, `poser-plein.py --saillie-fixe`, `cadre-api.py`). Pas encore dans
   `animer-gif.py` (`poser_fenetre`) : le faire à la main d'ici là, contrôles 14 à 16 de `verifier-montage` à code 0.
   Le GIF se mesure ensuite avec son original (`fantomes.py <gif> --original <png>`, acme-site, copie de travail `acme-site-code-site` tant que la refonte n'est pas dans `main` : son corps n'a pas viré au
   brun) et se fonce s'il le faut ; un fantôme éclairé en chaud reste un corps.
   **Un GIF bouge, et ça se mesure** (Voky, 2026-12-09 : « un GIF, c'est justement fait pour être animé ») : `scripts/mouvement.py
   <gif>…` donne la part des pixels qui changent d'une image à la suivante et entre l'image 1 et les autres, à 600 px de large ;
   référence, le GIF d'OpenAI du QA Engineer : 21 % d'une image à la suivante, 38 % au plus contre l'image 1. Un GIF calé et fidèle
   qui ne bouge pas est un défaut, pas une réussite : la planche de 32 images de Nano Banana 3 en restait à 4 % et 19 %, et la
   consigne de planche en était la cause (« à la même taille et à la même place » figeait toute la scène ; « camera fixed » aussi :
   6 % et 32 %). **Tout bouge à chaque image, le personnage franchement hors de sa place, et la dernière image retombe sur la
   première** (Voky, 2026-12-09) : le prompt ne dit ni « small gentle », ni « same place », ni « keeps exactly its size » ; l'image
   d'entrée porte des marges transparentes (scène au centre, ~17 % de chaque côté) pour qu'elle ait la place de bouger ; il exige
   chaque objet présent et entier à chaque image (sans cette phrase, le carnet disparaissait de 12 images), des poses nettes et leurs
   intermédiaires (plus bas), et le retour des dernières images à l'image 1. Ainsi (planche 4K de 32 images, API payante de Nano Banana 3,
   prompt : `prompts/planche-32-tout-bouge-qa-engineer.txt`) : 20 % et 64 %, retour à l'image 1 à 18 % ; reste un saut de
   l'image 1 à la 2 (59 %). Le GIF se monte alors depuis les cases (`brut.gif`) : la pose sur l'original les ramènerait à leur place.
   **Quatre poses et leurs intermédiaires** (Voky, 2026-12-15 : « chaque frame montre vraiment une différence […] sinon autant faire
   une image », puis « on va faire autrement ») : image 1 la pose 1, au repos ; 2 le milieu du mouvement vers la pose 2 ; 3 la pose 2 ;
   4 le milieu vers la pose 3 ; 5 la pose 3 ; 6 le milieu vers la pose 4 ; 7 la pose 4 ; 8 le milieu vers la pose 1. Le prompt décrit
   chaque pose (bras, têtes, corps), chacune nettement différente des autres, chaque intermédiaire à mi-chemin exact de ses deux poses,
   aucune image qui répète la précédente ; jamais un balancement en petits pas égaux (les ours qui patientent de kumo : 8 pas
   égaux paraissaient la même pose pendant 8 images, 18 % de pixels changés). Remplace « début, fin, accompli » du matin même.
   **Plusieurs personnages qui échangent leurs places se corrigent par des ZONES, jamais par « même place, petits gestes »** (Voky,
   2026-12-21, sablier de l'écran de chargement : « tu as mis quoi dans le prompt pour que le GIF il soit intact ? […] On n'avait pas
   préparé un prompt avec 8 frames, sachant qu'il fait des choses différentes dans les 8 frames ? ») : chaque personnage garde sa zone
   (son coin de la scène, son accessoire) et y fait les quatre poses nettes ci-dessus ; le brief du maître à l'agent le redit. Un
   « mêmes places, petits gestes » avait donné 1,8 % de pixels changés, un GIF figé.
   **Le cadre se mesure, la consigne ne suffit pas** (Voky, 2026-12-18, écran 3 de Projets, ACME : « on voit que le GIF il descend
   et on voit une partie en arrière-plan qui monte. Enfin, il y a une partie verte derrière. On regarde en haut, on voit qu'il y a un
   dédoublement de la partie du haut du GIF ») : Nano Banana 3 décale ou zoome la scène entière d'une image à l'autre (le même jour,
   deux écrans 1 zoomaient de 1,15 à 1,3 fois malgré la consigne de cadre). Avant de poser un GIF : sur un élément fixe (arbre,
   poteau, bâtiment), mesurer le glissement et l'échelle de chaque image contre l'image 1 (**≤ 2 px, ≤ 2 %**), et regarder les quatre
   bords de chaque image (aucun fond découvert, aucune bande dupliquée). Un écart se recale par l'élément fixe (translation, échelle) ;
   la consigne de cadre seule ne le retient pas. Pas encore dans `mouvement.py` : à la main d'ici là.
   Ce que la planche générée a coupé au bord d'une case n'existe pas : aucun recalage ni recadrage ne le répare, il faut un nouveau tirage (2026-12-21).
   **La norme des GIF (Voky, 2026-12-11, remplace « 24 images de 250 ms » du 2026-12-10)** : **8 images de 400 ms**, boucle de
   3,2 s (« désormais, on va travailler en 8 frames », « une frame dure 400 millisecondes »), par l'API payante de Nano Banana 3 seule
   (`animer-gif.py` par OpenAI est refusé ; il garde `--reposer`, la pose gratuite). Dans l'ordre :
   1. **Mesurer la zone** où le GIF se pose dans la page (px CSS, la boîte du montage) : on ne choisit rien avant (« il faut déjà
      que tu mesures la zone dans laquelle ils seront déposés »).
   2. **La classe** (1K, 2K, 4K, 8K : un nombre de pixels pour TOUTE la planche, « 3K » refusé en 400) est celle dont une image
      (planche ÷ 8) est la plus proche de la zone, **sans × 2** (Voky, 2026-12-12 : « C'est quoi les dimensions les plus proches ? » ; le
      × 2 envoyait l'île de 1 925 × 746 en 8K, 4 600 px par image) ; le vérificateur la juge avant l'appel et refuse une classe plus haute.
      Une image sur 8, par forme :

      | Classe | 2:1 (grille 2 × 4, planche 1:1) | 3:2 (2 × 4, planche 3:4) | ~carré (2 × 4, planche 9:16) |
      |---|---|---|---|
      | 1K | 505 × 253 | 438 × 292 | 379 × 337 |
      | 2K | 1012 × 506 | 876 × 584 | 759 × 674 |
      | 4K | 2023 × 1011 | 1752 × 1168 | 1517 × 1349 |
      | 8K | 4046 × 2023 | 3504 × 2336 | 3034 × 2697 |

      2K = 1752 × 2336 et 4K = 3504 × 4672 en 3:4 sont mesurés ; 1K et 8K se déduisent (× 4 par classe), à mesurer au premier appel.
      Exemple de Voky : une image voulue de 1920 × 1080 → 4K, 1752 × 1168 (en 24 images il aurait fallu du 8K : deux fois le prix).
      L'île de l'écran du bas du Product Manager (1 925 × 746) → 4K. Le duo du calendrier (401 × 212) → 1K. Prix mesurés : 2K 0,07 $, 4K 0,13 $.
   3. **Générer** : `maquette-par-reference/scripts/generer-nb3.py <prompt> <planche.png> <format> <classe> --genre=gif
      --destination=<zone, px CSS> --grille=2x4 [--fond=opaque] [images]`. Le prompt dit « a grid of exactly 2 columns and exactly 4
      rows: 8 equal cells (count them: 4 rows of 2 frames, all 4 rows exactly the same height) » (sans « count them », une planche
      3 × 8 est sortie à 7 rangées inégales) et raconte l'histoire en 8 temps (images 1-2, 3-4, 5-6, 7-8 qui revient à l'image 1).
   4. **Couper** : `uv run -q --with numpy --with Pillow python ${CLAUDE_SKILL_DIR}/scripts/decouper-planche.py
      <planche.png> <dossier/> --original <original.png> --prompt <prompt.txt> [--fenetre]` : `brut.gif` (8 images de 400 ms),
      `cases/01.png …` (les cases en couleurs pleines) et `job.json` (jetons lus dans `<planche>.png.usage.json`).
   5. **Poser** : `animer-gif.py <original.png> <dossier/> --reposer [--fenetre]`, sans appel payant : `element.gif` calé sur
      l'original. `--fenetre` : une fenêtre, l'illustration entière d'une case, ciel peint compris (Voky : « je suis sûr que Nano
      Banana, il sait faire ça » ; mesuré : opaque, fantômes à leur couleur, 0,13 $ en 4K) : l'original part en rectangle plein (sa
      marge transparente comblée de ses bords), `--fond=opaque`, le prompt dit « full opaque picture ». Exemple :
      `paillasse/verificateur/fenetre-nb3/` (kumo).
      `--reposer` écrit aussi `element.webp`, les mêmes 8 images en couleurs pleines (tirées de `cases/`), servi à la place du GIF là
      où la page le demande (Voky, 2026-12-12 : les 256 couleurs du GIF font des taches sur les dégradés).
   **Une norme nouvelle s'applique aux GIF déjà posés** : à chaque changement de norme, les GIF du projet se mesurent
   (`mouvement.py`) et ceux sous la référence se refont, proposés à Voky avant qu'il les trouve (2026-12-16 : le puzzle de l'écran 1
   des Projets, fait avant les quatre poses ; Voky : « J'ai l'impression juste qu'il y a 6 morceaux de puzzle qui sont intacts »).
   Le même GIF sert au téléphone (« 19b »). Chaque GIF sort aussi en WebP animé, pour comparer couleurs et poids (« 12a »). Plus de
   GIF fait d'une image par appel : la scène tremble (« 7a »).
   *Fini : `element.gif`, `original.png` et `job.json` dans `<sortie/>`, le corps mesuré, le mouvement mesuré contre la référence.*
2. **Poser** : l'original fixe se garde et se sert en mouvement réduit
   (`<picture><source media="(prefers-reduced-motion: reduce)" srcset="original.webp"><img src="anime.gif"></picture>`) ; le GIF sort
   son image 1 posée sur l'original (un calque, découpé à son contour, est couvert exactement ; une image à part garde son échelle, ses
   images seulement translatées ; WebP dans l'artboard, MP4 à l'export du site : `lueurs-sans-lenteur`), palette exacte (un réencodage éclaircissait les fantômes, 85 → 89) ; l'original servi est `original.png`
   du dossier du GIF, même cadre, marge du mouvement comprise (poser l'union des images sur l'original décalait l'image 1 : 58 GIF sur
   75 au-delà de 2 px, 2026-11-30) ; il se pose dans la page par son contour utile (`job.json`). Limites : 256 couleurs, bord sans
   fondu (à juger en plein écran). Un élément en GIF ne prend pas de vie CSS au repos ; l'apparition au défilement reste (§ Les animations).
   Aucune lueur en `filter` sur la page qui porte des animations (règle et mesures : `maquette-par-reference`, « Une lueur externe
   blanche »).
   *Fini : chaque GIF posé par son contour utile, son original servi en mouvement réduit, la page à moins de 20 ms par image sous WebKit.*
   Yier ou Bubu dans le GIF : skill `verifier-proportions-ours` sur l'image de départ puis sur `element.webp`, avant de le montrer à Voky.
3. **Vérifier** : `apparitions.mjs` (code 0 : chaque groupe finit opaque et à sa place). La vue plein écran du canevas se montre
   à Voky : c'est la seule vérification qui ne se fait pas en local.
   *Fini : `apparitions.mjs` à code 0, la vue plein écran montrée à Voky.*

## Les animations

Un élément animé en GIF n'a aucune vie CSS au repos (Voky, « 2a », 2026-11-20 : les anciennes animations abandonnées) : son GIF le fait vivre ; il garde l'apparition au défilement. Les vies
ci-dessous servent aux éléments sans GIF. L'apparition va sur l'enveloppe, la vie au repos sur l'image : deux transformations qui ne se gênent pas.
Racine de l'artboard en `overflow: clip`.
`<div class="calque apparait" style="left: …; top: …; width: …; height: …"><img class="saute" src="…"></div>`

Le bloc css ci-dessous est la seule source des vies : `commun.vies()` le lit (l'analyseur de `decor-en-calques` balaie chaque
calque par la vie que lui donne `montage.json`).

```css
@keyframes apparait{0%{opacity:0;transform:translateY(160px) scale(.82)}70%{opacity:1;transform:translateY(-14px) scale(1.04)}100%{opacity:1;transform:none}}
.apparait{animation:apparait linear both;animation-timeline:view();animation-range:entry 0% entry 100%}
@keyframes saute{0%,55%,100%{transform:translateY(0) scale(1,1)}22%{transform:translateY(-26px) scale(.97,1.04)}40%{transform:translateY(0) scale(1.04,.96)}}
.saute{animation:saute 2.4s ease-in-out infinite;transform-origin:50% 100%}
@keyframes flotte{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-24px) rotate(-1.2deg)}}
.flotte{animation:flotte 4s ease-in-out infinite}
@keyframes flottebas{0%,100%{transform:translateY(0)}50%{transform:translateY(24px)}}
.flotte-bas{animation:flottebas 4s ease-in-out infinite}
@keyframes flottecote{0%,100%{transform:translateX(0)}50%{transform:translateX(24px)}}
.flotte-cote{animation:flottecote 4s ease-in-out infinite}
@keyframes balance{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
.balance{animation:balance 3.2s ease-in-out infinite;transform-origin:50% 100%}
@keyframes scintille{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.55;transform:scale(.85)}}
.scintille{animation:scintille 2.2s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.apparait,.saute,.flotte,.flotte-bas,.flotte-cote,.balance,.scintille{animation:none}}
```

- `saute` : personnages posés sur un îlot (l'îlot reste, la scène saute dessus). `flotte` : îlots et
  choses en l'air. `balance` : arbres, plantes. `scintille` : étoiles. Les nuages restent au fond, fixes (Voky, 2026-11-20 : « l'arrière-plan »).
- Un calque collé au bord de la page ne bouge que le long de lui (`flotte-bas` contre un bord gauche ou droit) : `saute` y
  découvrait 16 px de fond repeint (l'analyseur : « se détache du bord de la page »).
- Un élément sous la barre ou contre un bloc d'interface s'en éloigne en bougeant (`flotte-bas` sous la barre) : il ne la touche jamais (Voky : « ça touche la barre de header »). Coincé entre la barre et un bloc, il flotte de côté (`flotte-cote`), balayage mesuré contre les boîtes.
- Écran 1 : pas d'apparition (il est visible à l'arrivée), seulement la vie au repos. Un grand groupe ne s'anime pas.
- Amplitude : 20 à 26 px. À 8 px, Voky : « on voit pas qu'il y a de l'animation ».

## Ce qui a échoué (mesuré le 2026-11-19, ne pas refaire)

| Essai | Défaut |
|---|---|
| Racine en `overflow: hidden` | elle devient le conteneur de défilement : animations figées |
| `animation-range: entry 0% cover 40%` | groupes du bas jamais entiers ; vue sans défilement : 0,33 |
| Flottement de 8 px | invisible |
| Puzzle sous la barre en `flotte-bas` | 24 px plus bas, il entre dans l'ovale de la scène principale (433 px mesurés) : `flotte-cote` ; l'analyseur le dit (« mouvement ») |
| Apparition jugée sur l'opacité seule | `cover 40%` passait : opaque dès 70 %, mais décalé de 10 px et agrandi de 3 % ; `apparitions.mjs` exige aussi la place finale |
| Calque collé au bord de la page en `saute` | scale(.97) autour du bas : 16 px de fond repeint découverts contre le bord |

## Les commandes

Scripts du skill par leur chemin entier (`${CLAUDE_SKILL_DIR}/scripts/…`). `animer-gif.py` importe le `commun.py` de
`decor-en-calques` par chemin (une seule source), donc passe par le registre des pics : avant de lancer, lire `decor-en-calques`
§ Les commandes (réservation, attente, messages `creneau :`, arrière-plan).

| Geste | Commande |
|---|---|
| Générer la planche (un GIF, Nano Banana 3) | `python3 ${CLAUDE_SKILL_DIR}/../maquette-par-reference/scripts/generer-nb3.py <prompt.txt> <planche.png> <format> <classe> --genre=gif --destination=<zone, px CSS> --grille=2x4 [--fond=opaque] [images]` (étape 1) |
| Couper la planche | `uv run -q --with numpy --with Pillow python ${CLAUDE_SKILL_DIR}/scripts/decouper-planche.py <planche.png> <dossier/> --original <original.png> --prompt <prompt.txt> [--fenetre]` |
| Reposer un GIF déjà fait (image 1 sur l'original, marge transparente de 2 px, sans API) | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/animer-gif.py <élément.png> <sortie/> --reposer [--fenetre]` : refait `element.gif`, `element.webp` (couleurs pleines, si `cases/` existe), `original.png` (à servir avec lui) et `job.json` depuis `brut.gif` et `job.json` de `<sortie/>` (l'original : celui que nomme le job) ; repart de `brut.gif` : un fonçage fait après coup est perdu, relancer `fantomes.py --foncer` après la repose |
| Apparitions entières | `node ${CLAUDE_SKILL_DIR}/scripts/apparitions.mjs <page.html>`, depuis un dossier qui a Playwright |
| Tester les scripts | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |

## Coûts

- Un GIF (Nano Banana 3, la voie en vigueur) : 2K 0,07 $, 4K 0,13 $ la planche.
- Avant (ancienne voie OpenAI, refusée depuis le 2026-12-11) :

- Un GIF : un appel (retouche) à 1,5 fois la taille de l'élément dans la page, dans le budget de 8 294 400 pixels pour toutes ses images
  et dans la planche de l'API (1 280 px de côté au plus pour 9 images) :
  scène de Recrutez, 960 × 960 et 9 images, 53 s, 5 930 jetons (environ 0,18 $), 1,4 Mo ; panneau de l'équipe, 592 × 544, 39 s,
  2 587 jetons (2026-11-20).
- Yier et Bubu tenant le calendrier (kumo, 2026-12-11) : `animer-gif.py --personnages … --details …` (OpenAI, effort high, 9
  images de 160 ms, planche 1280 × 640), 1 083 jetons d'entrée et 2 700 de sortie, 1 Mo, 20,5 % de pixels changés d'une image à la
  suivante (la référence du QA Engineer : 21 %) ; Voky : « J'apprécie beaucoup ».
