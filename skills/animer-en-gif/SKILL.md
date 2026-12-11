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
   ├─► 1. animer-gif.py : retouche de l'API, 9 images → element.gif, original.png, job.json ; corps mesuré (fantomes.py)
   ├─► 2. pose : <picture>, l'original en mouvement réduit, par le contour utile de job.json
   └─► 3. apparitions.mjs ; vue plein écran du canevas montrée à Voky
```

## Les étapes

1. **Animer** : le prompt du GIF part de la fiche de contexte de l'élément (skill `fouiller-le-contexte`) : il raconte une action
   du métier de la page, jamais des mouvements génériques (Voky, 2026-12-09). Chaque élément isolé (calque, scène, illustration) devient
   un GIF animé sur place (`animer-gif.py` : retouche de l'API, 9 images de 160 ms, 1 280 px de côté au plus (planche de 3 × 3),
   fond transparent, petits mouvements, couleur de la mascotte écrite dans le prompt ; ce que l'original cache sous sa transparence,
   le ciel de la page sous un calque, ne part pas à l'API, qui y peignait ciel et nuages). Un élément sans personnage
   (`montage.json` : `"sans_fantome": true`) prend `--sans-fantome` : le prompt commun faisait inventer des fantômes à un bâtiment.
   Un GIF bouge sans se déplacer : un élément coincé entre des blocs ou coupé par le bord de la page s'anime aussi ; coupé net par le
   bord de son image (tronc d'une branche au bord de la page), il part avec 120 px de marge transparente de ce côté, le surplus posé
   hors de la page : sans elle, l'API prolonge la coupe dans l'image voisine de sa planche et l'élément glisse (kumo, branche des
   apps, 36 px de glissement sans, 2 px avec, 2026-12-08). `--recaler` cale chaque image sur le bas du dessin : il fait trembler un
   élément dont le bas bouge (cœur qui se balance au bout d'une branche) ; sans lui dans ce cas. Une pancarte
   animée : une faute de ses mots se corrige dans l'appel même du GIF (`--details`) ; ses versions par langue : `decor-en-calques`,
   étape 6.
   Une fenêtre de case dont l'illustration dépasse du cadre (un ruban, une bulle) : l'original part à l'API en **rectangle plein**, sa
   bande transparente et ses coins comblés du ciel de la fenêtre, la saillie recollée au pixel ; avec la bande, l'API refaisait la
   fenêtre en plein cadre et décalait la saillie de 18 px (3 à 5 px en rectangle plein). À la pose, la bande du bord de l'API s'ôte et
   la saillie hors du cadre reste l'original, immobile (2026-12-06, Product Manager ; essai dans `acme-site`,
   `paillasse/agents/p-product-manager-1206/gif/` : `plein.py`, `poser-plein.py --saillie-fixe`, `cadre-api.py`). Pas encore dans
   `animer-gif.py` (`poser_fenetre`) : le faire à la main d'ici là, contrôles 14 à 16 de `verifier-montage` à code 0.
   Le GIF se mesure ensuite avec son original (`fantomes.py <gif> --original <png>`, acme-site : son corps n'a pas viré au
   brun) et se fonce s'il le faut ; un fantôme éclairé en chaud reste un corps.
   **Un GIF bouge, et ça se mesure** (Voky, 2026-12-09 : « un GIF, c'est justement fait pour être animé ») : `scripts/mouvement.py
   <gif>…` donne la part des pixels qui changent d'une image à la suivante et entre l'image 1 et les autres, à 600 px de large ;
   référence, le GIF d'OpenAI du QA Engineer : 21 % d'une image à la suivante, 38 % au plus contre l'image 1. Un GIF calé et fidèle
   qui ne bouge pas est un défaut, pas une réussite : la planche de 32 images de Nano Banana 3 en restait à 4 % et 19 %, et la
   consigne de planche en était la cause (« à la même taille et à la même place » figeait toute la scène ; « camera fixed » aussi :
   6 % et 32 %). **Tout bouge à chaque image, le personnage franchement hors de sa place, et la dernière image retombe sur la
   première** (Voky, 2026-12-09) : le prompt ne dit ni « small gentle », ni « same place », ni « keeps exactly its size » ; l'image
   d'entrée porte des marges transparentes (scène au centre, ~17 % de chaque côté) pour qu'elle ait la place de bouger ; il exige
   chaque objet présent et entier à chaque image (sans cette phrase, le carnet disparaissait de 12 images), un mouvement réparti en
   petits pas sans saut, et le retour des dernières images à l'image 1. Ainsi (planche 4K de 32 images, API payante de Nano Banana 3,
   prompt : `prompts/planche-32-tout-bouge-qa-engineer.txt`) : 20 % et 64 %, retour à l'image 1 à 18 % ; reste un saut de
   l'image 1 à la 2 (59 %). Le GIF se monte alors depuis les cases (`brut.gif`) : la pose sur l'original les ramènerait à leur place.
   **La norme des GIF par planche (Voky, 2026-12-10)** : 24 images, toujours ; 250 ms par image, boucle de 6 s (« 18a » ; à 100 ms,
   une action du métier passait trop vite) ; la scène de l'écran 1 en planche **4K**, tous les autres GIF (écrans 2) en **2K**, par
   l'API payante de Nano Banana 3 (1K, 2K, 4K, 8K seulement : « 3K » refusé en 400), par `maquette-par-reference/scripts/generer-nb3.py <prompt> <planche.png> <format> <classe> --genre=gif --destination=<une image, px CSS> --grille=<colonnes>x<rangées>`, que le vérificateur juge avant l'appel : une classe est un nombre de pixels de toute la planche (2K = 1752 × 2336 en 3:4, 4K = 3504 × 4672, mesurés ; ×4 par classe), une image en reçoit sa part (24 images : 1K ~284 × 150, 2K ~568 × 300, 4K ~1136 × 601, 8K ~2272 × 1201 en 2:1) ; la classe dont l'image est la plus proche de la zone × 2 est la seule permise au-dessus (Voky, 2026-12-11 : « faut que tu prennes la valeur qui est la plus proche ») ; `animer-gif.py` par OpenAI est refusé, `--reposer` reste. **Une fenêtre aussi passe par Nano Banana 3** (Voky, 2026-12-11 : « je suis sûr que Nano Banana, il sait faire ça » ; mesuré : ciel peint gardé, opaque, fantômes à leur couleur, 24 images en 4K pour 0,13 $) : l'original en rectangle plein (sa marge transparente comblée de ses bords), `generer-nb3.py … --fond=opaque`, le prompt qui dit « full opaque picture » et « count them: 8 rows of 3 frames, not 7 rows, all 8 rows exactly the same height » (sans cette phrase, 7 rangées inégales), la planche coupée en 24 images (`brut.gif` et `job.json` avec `fenetre: true`), puis `animer-gif.py <original> <dossier> --reposer --fenetre`. Exemple : kumo, `paillasse/verificateur/fenetre-nb3/`. Grille selon la forme de l'élément (marges
   comprises) : scène 2:1 en 3 × 8 au format 3:4 (4K : 1168 × 584 par image, ~2,7 Mo ; 2K : 584 × 292, ~0,7 Mo), élément carré en
   4 × 6 au format 2:3 (2K : ~416 px). Le même GIF 4K sert aussi au téléphone (« 19b »). Chaque GIF sort aussi en WebP animé, pour
   comparer couleurs et poids (« 12a »). Plus de GIF fait d'une image par appel : la scène tremble (« 7a »).
   *Fini : `element.gif`, `original.png` et `job.json` dans `<sortie/>`, le corps mesuré, le mouvement mesuré contre la référence.*
2. **Poser** : l'original fixe se garde et se sert en mouvement réduit
   (`<picture><source media="(prefers-reduced-motion: reduce)" srcset="original.webp"><img src="anime.gif"></picture>`) ; le GIF sort
   son image 1 posée sur l'original (un calque, découpé à son contour, est couvert exactement ; une image à part garde son échelle, ses
   images seulement translatées), palette exacte (un réencodage éclaircissait les fantômes, 85 → 89) ; l'original servi est `original.png`
   du dossier du GIF, même cadre, marge du mouvement comprise (poser l'union des images sur l'original décalait l'image 1 : 58 GIF sur
   75 au-delà de 2 px, 2026-11-30) ; il se pose dans la page par son contour utile (`job.json`). Limites : 256 couleurs, bord sans
   fondu (à juger en plein écran). Un élément en GIF ne prend pas de vie CSS au repos ; l'apparition au défilement reste (§ Les animations).
   *Fini : chaque GIF posé par son contour utile, son original servi en mouvement réduit.*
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
| Animer en GIF | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/animer-gif.py <élément.png> <sortie/> [--l L --h H] [--details "ce qui bouge"] [--sans-fantome | --personnages "…"] [--effort low|medium|high|xhigh|max] [--recaler] [--fenetre]` (`--personnages` : des personnages qui ne sont pas des fantômes, Yier et Bubu de kumo, décrits à la place de la phrase des fantômes et de leur couleur #6b625b) : `--effort`, les cinq efforts de l'API pour comparer un même GIF (Voky, 2026-12-08) ; sans l'option, `EFFORT_GIF` : high, le moins cher qui gardait les oreilles de Yier entières sur les neuf images (low et medium les coupaient, max les frôlait ; Voky, « 2a ») ; `--fenetre`, l'illustration entière d'une case, ciel peint compris (page de profil en fiche, 2026-12-02) : fond opaque demandé, chaque image étirée sur le cadre de l'original, calée sur lui par la couleur (l'API recadre parfois), recoupée à son alpha (le prompt commun « transparent » faisait vider la fenêtre) ; `element.gif` (son image 1 posée sur l'original), `original.png` (l'original dans le même cadre : celui qu'on sert en mouvement réduit), `brut.gif` (celui de l'API), `envoi.png` (l'image envoyée), `job.json` (taille, contour utile, alignement) ; `--recaler` : chaque image recalée sur le socle de la première (l'API décale les colonnes de sa planche), refus si du contenu sortirait du cadre ; tout refus de la pose arrive après l'appel, `job.json` (jetons compris) écrit avant lui : `--reposer` pose `brut.gif` sans l'API |
| Reposer un GIF déjà fait (image 1 sur l'original, marge transparente de 2 px, sans API) | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/animer-gif.py <élément.png> <sortie/> --reposer` : refait `element.gif`, `original.png` (à servir avec lui) et `job.json` depuis `brut.gif` et `job.json` de `<sortie/>` (l'original : celui que nomme le job) ; repart de `brut.gif` : un fonçage fait après coup est perdu, relancer `fantomes.py --foncer` après la repose |
| Apparitions entières | `node ${CLAUDE_SKILL_DIR}/scripts/apparitions.mjs <page.html>`, depuis un dossier qui a Playwright |
| Tester les scripts | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |

## Coûts

- Un GIF : un appel (retouche) à 1,5 fois la taille de l'élément dans la page, dans le budget de 8 294 400 pixels pour toutes ses images
  et dans la planche de l'API (1 280 px de côté au plus pour 9 images) :
  scène de Recrutez, 960 × 960 et 9 images, 53 s, 5 930 jetons (environ 0,18 $), 1,4 Mo ; panneau de l'équipe, 592 × 544, 39 s,
  2 587 jetons (2026-11-20).
- Yier et Bubu tenant le calendrier (kumo, 2026-12-11) : `animer-gif.py --personnages … --details …` (OpenAI, effort high, 9
  images de 160 ms, planche 1280 × 640), 1 083 jetons d'entrée et 2 700 de sortie, 1 Mo, 20,5 % de pixels changés d'une image à la
  suivante (la référence du QA Engineer : 21 %) ; Voky : « J'apprécie beaucoup ».
