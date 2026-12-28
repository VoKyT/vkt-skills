---
name: verifier-montage
description: Vérifier une page montée (titres, lueurs, images coupées, GIF, textes, boutons, rendu) en boucle jusqu'à zéro défaut. Use when un montage finit (trois écrans montés, GIF faits), avant d'envoyer un lot de pages à Voky (orchestrer-pages), quand Voky signale un personnage coupé, une lueur blanche absente, un titre plat ou un GIF trop clair, ou quand un artboard de la refonte vient d'être régénéré.
---

# Vérifier un montage

Voky (2026-11-28) : « aucun personnage ne soit coupé de cette manière à nouveau ». Trois défauts lui étaient arrivés sans qu'aucun
contrôle les voie : lueur absente de scènes d'écran 1, titres plats, mascotte tranchée. Rien ne se montre avant le code 0.
Le 2026-12-06, neuf autres (« la vérification est censée le faire ») : les contrôles 10 à 18 les voient (conception
`docs/superpowers/specs/2026-12-06-verification-des-pages-montees-design.md` du dépôt ; seuils et leur mesure en tête de chaque module).

## La boucle

1. Lancer l'outil (dépôt `acme-site` ; copie de travail `~/projects/acme-site-code-site` tant que la refonte
   n'est pas dans `main`) sur chaque artboard de la page, français et anglais :
   `uv run -q --with Pillow --with numpy --with scipy python refonte/montage/verifier_montage.py <artboard.dc.html>… [--sortie <dossier>]`.
   Lire tout le tableau (contrôle, mesure, verdict).
   Un artboard mobile (`-mobile`, `-mobile-menu`) : `--seulement 2,7,8,9`, puis `controles_mobile.py` pour le 19 ; les autres
   contrôles mesurent la page à 1 920 px et y sortent de faux défauts (239 sur 24 mobiles sains, 2026-12-07).
2. Regarder de sa main `<sortie>/<page>/defauts.png` (chaque défaut encadré), `images.png` (chaque image sur orange, bords opaques
   du fichier en rouge : un bord rouge sur un personnage est une coupe), `titres.png` (chaque titre, 80 px autour) et `gifs.png`
   (images 1, 3, 5, 7 et l'original de chaque GIF, sur orange). Jamais déléguer ce regard ; ce qu'on y voit sans contrôle se corrige aussi.
   Plusieurs pages à la fois : deux rendus Chromium au plus sur la machine (au-delà, « page.screenshot: Timeout » ; un TimeoutError sous forte charge,
   « fonts loaded » compris, se relance à charge basse avant de chercher un défaut ; limite des artboards lourds, les testeurs
   de pages légères vont jusqu'à 8, `tester-comme-qa`, et attendent la fin de ces rendus) ; les pages d'une
   même vue (FR et EN) dans un seul appel, sinon une permission de coupe servie par une seule langue se dit « sans objet ».
3. Corriger chaque défaut à sa cause (table), régénérer l'artboard (`compose-*.py`), relancer.
4. Recommencer jusqu'au code 0. Un défaut gardé se nomme avec sa raison, jamais en silence.

## Les défauts et leur cause

| Contrôle | Défaut | Correction |
|---|---|---|
| 1 lueur | titre ou image animée de l'écran 1 sans lueur blanche (part < 0,6) | `LUEUR_SCENE` sur la scène, `lueur()` sur l'image ; jamais une lueur à la main |
| 2 lueur des GIF | GIF ou original sans la lueur de son plus petit côté | régénérer l'artboard ; un `filter:` posé à la main bloque `lueur()` |
| 2 lueur des textes et des boutons | texte sans lueur blanche, bouton ou capsule sans lueur externe, texte clair sous la lueur des textes (`lueurs.mjs`, Voky 2026-12-01 : « J'en veux sur toute la page ») | `commun.LUEUR_DES_TEXTES` hérité, `LUEUR_BOUTON` dans le `box-shadow`, `lueur_selon(encre)` ; jamais un `text-shadow` posé à la main |
| 3 brillant | titre de l'écran 1 plat (reflets < 0,08 ou écart < 60) | `titre()` porte `BRILLANT` sur le h1 ; régénérer |
| 4 coupe | image opaque jusqu'au bord de son fichier, visible, qui tranche sur la page | redécouper (boîte élargie, exclusion qui contourne le personnage) ; coupe voulue : `--coupe-permise` à la découpe |
| 4 coupe | élément qui continue dans le fond au pixel (pas de contraste : non compté) mais lueur en bande dessus | image à part sans lueur (`compose-profil.py` : `sans_lueur`) ; couper la lueur par `clip-path` laisse une marche dans le ciel |
| 5 fantômes | corps de fantôme hors de 90 à 110 (cible 100, Voky 2026-12-01) | `fantomes.py --foncer` (cible 100) |
| 5 images calées | image d'un GIF décalée de côté de plus de 24 px par rapport à la première (`glissement`, Voky 2026-12-05 : « des mouvements bizarres » ; défauts mesurés 76 et 28 px, geste voulu le plus grand 20) | recaler de côté seulement sur la première image, le bas du nuage déjà commun (recaler aussi en hauteur coupe le nuage : contrôle 4) |
| 6 apparitions | groupe pas opaque ou pas à sa place à la fin | `montage.json`, plage d'apparition |
| 7 textes | texte absent du contenu ou inventé | le contenu fait foi |
| 8 rendu | débordement, police | l'artboard |
| 9 canevas | média local (`file://`), recoupement, taille sur le canevas autre que le `$preview` de l'artboard | `depot.py`, `canevas.py --accorder`, puis republier |
| 10 titre courbé | une ligne du titre de l'écran 1 sous 3 % de courbure vue | `commun.courbe_minimale` (5,5 %) avec `largeurs()` ; jamais une flèche à l'œil |
| 11 texte et dessin | encre à 6 px ou moins d'un dessin saturé (fond, image, chaque image d'un GIF) | recentrer entre les signes, recouper la phrase, raccourcir la zone ; une taille plus petite en dernier |
| 11 voile | lueur d'un bouton peinte sur un texte voisin (contraste perdu > 6 %) | le texte au-dessus du bouton (z-index), jamais la lueur réduite |
| 12 reste d'interface | morceau bleu de l'ancien titre peint, bord droit de panneau à côté d'un titre | repeint au fond (`remplir-trous.py --surfaces` de `repeindre-le-fond`, ou retouche), jamais couvert |
| 13 centré entre ses signes | titre décentré entre ses traits peints, ou qui les couvre | `centre=<x>` d'un titre nu (milieu des bords intérieurs des traits, sur le fond) ; barre resserrée |
| 14 à 16 GIF | fond repeint, saillie hors de l'original, trait au bord (planche de l'API) | reposer le `brut.gif` (`--reposer`), bord de l'original repris, original redétouré ; un appel au plus |
| 17 centré sur son étiquette | encre (ce que le texte change, `sans-texte.png`) loin du centre de sa pilule | `commun.centre_pilule` ; une étiquette à icône se centre sur le groupe icône et texte |
| 18 reflet | bouton marqué sans reflet visible (moitié haute ≥ 40 plus claire) | `commun.brillant()` ou `REFLET_BOUTON` dans le fond ; un bouton pâle ne peut pas l'atteindre : décision de Voky |
| 19 mobile | mobile (`compose-mobile.py`) qui diffère du bureau réduit (fenêtre de 8 px à plus de 10 % de pixels écartés de 64), débordement à 393 px | lancé par `controles_mobile.py` (sous `refonte/montage/place-rendu.sh`) ; les retours à la ligne des petits textes réduits par `zoom` sont acceptés (Voky, « 5a », 2026-12-07) |
| 20 composants | élément `data-composant` ou `data-panneau` loin de `composants.SIGNATURES` (police, taille, padding, contour, rayon ; ± 0,5 px), bouton `--bouton` sans `data-composant` (« fait main ») ; sans objet sur un mobile | passer par `composants.bouton()`, `etiquette()`, `titre()`, `panneau()` ; jamais un style posé à la main par-dessus |

## Le thème de la page

Une partie remontée hors de son habit (maquette filaire, nouvelle disposition) se compare à la page d'avant, signe par signe : titres
en plaque, pastilles et leurs couleurs, couleur de la série, flèches, puces, décor. Liste et seuils : [theme-de-la-page.md](theme-de-la-page.md)
(Voky, 2026-12-11 : « Tu aurais normalement dû avoir un système de vérificateur concernant le thème »). L'outil ne la joue pas encore :
un agent neuf la rejoue, avant de montrer.

## Captures et témoins

- Une capture pleine page sans défilement peut manquer les images `loading="lazy"` et les apparitions au défilement : forcer `loading=eager` ou défiler avant.
- Le test rouge d'un contrôle vise un témoin figé et daté, jamais un artboard vivant : une fois l'artboard corrigé, le test resterait rouge pour toujours.

## Écarts connus de l'outil

- Le contrôle 4 compte un bord de cadre droit par dessin comme une coupe s'il touche le fichier sans anticrénelage : la planche tranche.
- Les GIF se jugent image par image, sans contraste (le fond derrière n'est pas rendu) : regarder leur planche.
