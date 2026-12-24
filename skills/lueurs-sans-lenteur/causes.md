# Causes mesurées : ce qui a figé la page, ce qui l'a réparée

revu le : 2026-12-24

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
| Lueur de titre cuite par différence de deux rendus (avec et sans filtre) : bande bleu foncé à bord net sous l'en-tête | cuire **sans** la lueur peinte de la page : ses canevas (`visibility: visible !important` en ligne) échappent à la feuille qui isole le titre, apparaissent dans un rendu et pas dans l'autre, et s'impriment dans la lueur ; `context.route('**/lueur-peinte.js', r => r.abort())` pendant la cuisson, version dans la clé du cache pour recuire (`lueurs-svg.mjs`, a82c240) | bande disparue (2026-12-18) |
| Canevas cassant la mise en page | styles du canevas en `!important` ; rien peint dans une mise en colonnes (`columns`) | FAQ et Photographie : +417 px de hauteur → 0 |
| Liseré clair de 1 px autour des boîtes peintes | boîtes peintes à la densité de l'écran bornée à 2 (textes à 1) | invisible au zoom |
| Vignettes en WebP animé nombreuses (21 par profil, 8 images × 400 ms) : WebKit gèle plusieurs secondes au décodage, quand elles entrent à l'écran | MP4 H.264 en `<video autoplay muted loop playsinline poster="<image fixe>">` (2,5 images/s, dimensions paires, `+faststart`, sans son) ; mouvement réduit : `poster` seul, sans `autoplay`. Réserves : WebKit Linux décode en logiciel (au-delà de 5 à 8 vidéos lancées ensemble, la lecture peut caler ; coût au repos non probant, à confirmer sur vrai Safari) ; iPhone en économie d'énergie : pas de lecture automatique, image fixe | TPO 1920 2,1 → 12,8, pire image 16 s → 0,5 s ; PM 1920 4 → 46 ; 393 : 2 → 24 à 38 (2026-12-16) |
| WebP animés du bloc mobile servis aux dimensions du bureau (2 à 3,5 fois les pixels de l'écran en densité 3), décodés à chaque image ; le coût suit les pixels du fichier, pas le nombre d'animations | au téléphone, une image animée se sert à sa taille d'affichage : copie réduite à la largeur affichée sur 430 px × 3, en `srcset` `w` + `sizes` en `vw`, original gardé au-delà (`mobiles.py`, c685f84) ; 14 animations à leur taille tiennent 61 images/s | 393 : Projets 13 → 61, Logiciel 9 → 40, accueil 15 → 54 ; mémoire de la page 1 045 → 739 Mo ; fidélité : 2,4 % des pixels > 16 niveaux, aucune différence vue (2026-12-18) |
| Lueur peinte gardée périmée quand un panneau s'ouvre (trait de la FAQ : l'ombre de l'ancien panneau coupe la réponse), repeinte toute la page 300 ms plus tard (272 ms au bureau, plus sur iPhone) | une lueur peinte se repeint seule quand son élément change de taille : le `ResizeObserver` redessine, avant l'image suivante, chaque élément dont la taille diffère de celle du dessin (le premier rappel n'est plus ignoré) ; au-delà de 12 éléments, repeinte temporisée (`lueur-peinte.js`, fc2f27e) | canevas décalés à 30 ms : tous (WebKit 393 : panneau 189 px, canevas 137 px) → 0, FR et EN, Chromium et WebKit, 393 et 1920 (2026-12-18) |
| Liste en `columns` d'une carte blanche qui hérite des 8 `text-shadow` de la racine : WebKit compte l'ombre dans la hauteur (+72 px) et gèle ~1,2 s par image à son entrée à l'écran ; Chromium ne voit rien | ses textes dans `SANS_LUEUR` (`ombres.py`) dès qu'une carte blanche naît, puces comprises | Photographie au téléphone : 5 à 7,5 → 25 à 31 images/s, pire image 1,2 s → 115 ms (2026-12-19) |
| Page qui se redessine à chaque clic : un texte réécrit à l'identique (`textContent =`) ou un bouton recréé pareil fait retirer, remesurer et reposer sa lueur peinte et celles de ses ancêtres (revenu deux fois) | n'écrire que ce qui change (`ecrireTexte`, `poserSiNeuf` de `calendrier.js`), et un contrôle qui **compte** les lueurs retirées hors de la fenêtre (`lueurs-gardees` de `site/verifier.mjs`) : juste même ordinateur chargé | kumo au bureau : 6 à 14 lueurs reposées par clic → 0 ; 12 à 19 ms → 1 à 8 ms (2026-12-24) |
| Fenêtre ouverte ou fermée par-dessus une grande feuille : WebKit redessine toute la feuille | la **feuille du dessous** sur son calque (`will-change:transform`), pour WebKit seul (`@supports (hanging-punctuation:first)`) ; sur Chromium il décale le lissage des bords et ne gagne rien | 42 → 16 ms par image avec la ligne du dessus ; image identique au pixel sous WebKit (2026-12-24) |

## Ouvert
| Cause | Ce qui marche, ce qui ne marche pas | Mesure |
|---|---|---|
| Lueurs de texte en canevas (40 à 122 par page), quand une animation passe dessus | aucune sans perdre la lueur, non fait | Recrutez 32 → 54 sans eux |
| Profil (TPO) lent au défilement : 21 vidéos lancées ensemble, fond collant, canevas | non départagé (mesures sous charge 25 à 50, contradictoires) ; piste : ne lancer que les vidéos à l'écran (`IntersectionObserver`), à mesurer machine calme | TPO 393 : 12 images/s |
| Fond fixe collant (`sticky`) de la partie souple, au téléphone (densité 3) | aucune variante mieux que le bruit : `will-change:transform` 15,4, `translateZ(0)` 13,4, couleur unie 14,3 ; c'est la couche collante, pas l'image | TPO 393 : 5,3 à 15,5 avec, 27,9 sans |

## N'a rien changé (ne pas réessayer)
- Alléger la lueur (3 couches au lieu de 8) : 10 images/s.
- `will-change` ou calques, au défilement : rien sous WebKit (à l'ouverture d'une fenêtre, si : voir « Réglé ») ; texte en calque : 11 images/s et anticrénelage changé ; sur calque, Chromium rogne `border-image-outset`.
- Vignettes animées : n'animer que les visibles (le gel vient du décodage à l'entrée dans l'écran), `visibility:hidden`, `decoding=async`, `loading=eager`, bande CSS `steps(8)`.
- `container-type`, couleur unie à la place d'une image de fond, `animation:none` seul, `filter:none` seul.
- Couper les animations CSS : dans le bruit. Chromium avec CPU × 4 : 60 images/s partout, aveugle à ces lenteurs.
- Attendre le réseau calme avant de mesurer : la page restait figée par le décodage ; attendre 10 s fixes.

## Mesurer sans se tromper
- Au téléphone, les pages de présentation tiennent dans un écran (852 px) : mesurer le repos, pas le défilement ; couper d'abord les animations (`display:none` sur les `img` dont `currentSrc` est animé) : 61 à 62 images/s sans elles.
- Une `img` dans un `<picture>` garde son `src` de repli : lire `currentSrc` pour savoir ce qui est montré.
- Sous une charge ≥ 30 sur 32 cœurs, WebKit fige avant comme après ; seules les paires avant/après à charge ≤ 20 comptent (Recrutez : une paire nette, une sans effet, gain non établi).
- Un contrôle toujours rouge pour un faux positif (`verifier.mjs lueurs` à 393, menu fermé) cache les vrais défauts : le corriger avant de s'y fier (2026-12-19).
- Ordinateur chargé : entrelacer les coupes **dans la même page**, tour après tour, un témoin au début et à la fin ; dix pages l'une après l'autre ne se comparent pas (2026-12-24).
- Avant de parler de « défilement », lire ce que la mesure chronomètre : au bureau, `fluidite` de kumo mesure les 3 images après un clic qui ouvre ou ferme une fenêtre ; et sa liste de clics avait changé entre les deux chiffres comparés.
- Positionner, attendre, puis mesurer le défilement : sinon la première image compte le saut initial (~180 ms) comme pire image.

## Valeurs
- Sous-titre, une seule variable en `em` (même rendu à toute taille) : `--lueur-sous-titre: 0 0 .08em #fff, 0 0 .2em #fff, 0 0 .45em rgba(255,255,255,.95), 0 0 .75em rgba(255,255,255,.7)` (`site.css`) ; variantes plus fortes essayées à 10, 14 et 19 couches (0,7 à 2,2 em) ; peinte une fois, le nombre de couches ne pèse qu'à la peinture (non mesuré).
