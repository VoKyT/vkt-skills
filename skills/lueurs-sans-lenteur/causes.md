# Causes mesurées : ce qui a figé la page, ce qui l'a réparée

revu le : 2026-12-16

ACME (`acme-site-code-site/refonte/site`, branche `feat/code-du-nouveau-site`), WebKit de Playwright, images/s en
défilant sauf mention ; « figée » = aucune image dessinée. Mesures sous charge (moyenne 8 à 37 sur 32 cœurs) : ×2 à ×5 d'une passe
à l'autre, d'où deux chiffres quand il y a deux passes.

## Réglé
| Cause | Correction | Mesure (avant → après) |
|---|---|---|
| `filter: drop-shadow` sur les images et animations | halo cuit dans chaque image du fichier, à l'export (`lueurs.py`) | 424 ms par image → fluide (2026-12-15) |
| Piles de `box-shadow` floues des cartes | partie floue cuite en image 9 tranches (`border-image` + `border-image-outset`), `inset` gardés en `box-shadow` ; 634 déclarations cuites (`ombres.py`, 16f514a) | page témoin 53 → 61 ; FAQ 1920 0,5 → 30,5, FAQ 393 figée → 36 (avec la ligne suivante) |
| `text-shadow` de 8 couches hérité de la racine, sur des textes posés sur blanc | ôté là où il ne se voit pas : ≤ 20 niveaux d'écart et ≤ 3 px au-dessus de 16, aux deux largeurs (`SANS_LUEUR`, 6bcc211) | voir ligne précédente ; Mentions 1920 0,5 → 29 |
| `text-shadow` visible, partout ailleurs | peint une fois dans un canevas gardé sous le texte (`scripts/lueur-peinte.js`) ; cellules de tableau comprises (TPO gardait 12 textes à 8 ombres) | TPO 1920 0,6 → 24,7 (injecté) ; accueil 1920 42,9 → 49,6 |
| Lueur peinte en PNG encodé (`border-image: url(blob)`) | canevas gardés, sans encodage | 3 à 8 s et 43 Mo par page → 62 à 234 ms (Chromium), 150 à 690 ms (WebKit) |
| Titre SVG en arc : le `<text>` hérite l'ombre de texte, qui nourrit son filtre (`SourceAlpha` → flou → éclairage) recalculé à chaque image | **tout** titre SVG en arc cuit entier en image à l'export, densité 2, SVG gardé en `visibility:hidden` (`lueurs.cuire_titres`, 76bb4ae + 02d8196) ; cuire les seuls « brillants » laissait Recrutez figée | Recrutez 1920 figée → 50,7 (repos 60,7) ; 393 figée → 21,8 à 30,7 |
| Canevas cassant la mise en page | styles du canevas en `!important` ; rien peint dans une mise en colonnes (`columns`) | FAQ et Photographie : +417 px de hauteur → 0 |
| Liseré clair de 1 px autour des boîtes peintes | boîtes peintes à la densité de l'écran bornée à 2 (textes à 1) | invisible au zoom |
| Vignettes en WebP animé nombreuses (21 par profil, 8 images × 400 ms) : WebKit gèle plusieurs secondes au décodage, quand elles entrent à l'écran | MP4 H.264 en `<video autoplay muted loop playsinline poster="<image fixe>">` (2,5 images/s, dimensions paires, `+faststart`, sans son) ; mouvement réduit : `poster` seul, sans `autoplay`. Réserves : WebKit Linux décode en logiciel (au-delà de 5 à 8 vidéos lancées ensemble, la lecture peut caler ; coût au repos non probant, à confirmer sur vrai Safari) ; iPhone en économie d'énergie : pas de lecture automatique, image fixe | TPO 1920 2,1 → 12,8, pire image 16 s → 0,5 s ; PM 1920 4 → 46 ; 393 : 2 → 24 à 38 (2026-12-16) |

## Ouvert
| Cause | Ce qui marche, ce qui ne marche pas | Mesure |
|---|---|---|
| Fond fixe collant (`sticky`) de la partie souple, au téléphone (densité 3) | aucune variante mieux que le bruit : `will-change:transform` 15,4, `translateZ(0)` 13,4, couleur unie 14,3 ; c'est la couche collante, pas l'image | TPO 393 : 5,3 à 15,5 avec, 27,9 sans |

## N'a rien changé (ne pas réessayer)
- Alléger la lueur (3 couches au lieu de 8) : 10 images/s.
- `will-change` ou calques : rien sous WebKit ; texte en calque : 11 images/s et anticrénelage changé ; sur calque, Chromium rogne `border-image-outset`.
- Vignettes animées : n'animer que les visibles (le gel vient du décodage à l'entrée dans l'écran), `visibility:hidden`, `decoding=async`, `loading=eager`, bande CSS `steps(8)`.
- `container-type`, couleur unie à la place d'une image de fond, `animation:none` seul, `filter:none` seul.
- Attendre le réseau calme avant de mesurer : la page restait figée par le décodage ; attendre 10 s fixes.

## Valeurs
- Sous-titre, une seule variable en `em` (même rendu à toute taille) : `--lueur-sous-titre: 0 0 .08em #fff, 0 0 .2em #fff, 0 0 .45em rgba(255,255,255,.95), 0 0 .75em rgba(255,255,255,.7)` (`site.css`) ; variantes plus fortes essayées à 10, 14 et 19 couches (0,7 à 2,2 em) ; peinte une fois, le nombre de couches ne pèse qu'à la peinture (non mesuré).
