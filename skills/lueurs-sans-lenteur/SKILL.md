---
name: lueurs-sans-lenteur
description: Garder les lueurs blanches (halo, outer glow) d'une page sans la ralentir, surtout sous Safari : lueur des images et animations cuite dans leurs fichiers, lueur des cadres et des textes peinte une fois, mesure sous WebKit. Use when une page à lueurs se monte ou s'exporte en site, quand Voky trouve une page lente, saccadée ou figée au défilement (iPhone, Safari), ou avant de dire qu'une lenteur est réglée.
---

# Lueurs sans lenteur

Voky (2026-12-16) : « moi j'ai pas envie de retirer les lueurs, je le trouve stylé, j'ai juste pas envie que notre application soit
lente », puis « on mettra souvent des lueurs, même dans nos autres prochains projets ». La lueur est le style maison : elle reste
**identique à l'œil** ; seul change le moment où elle se calcule. Une lueur calculée à chaque image (`filter`, `box-shadow` ou
`text-shadow` à flou) se recalcule à chaque image d'une animation voisine et à chaque pas du défilement ; une lueur **peinte une
fois** est une image, que le navigateur pose sans rien recalculer.

## La règle
- **Une lueur visible ne se retire pas et ne s'allège pas pour la vitesse** : elle se peint une fois. Retirer, alléger (3 ombres au
  lieu de 8) ou passer en calque (`will-change`) ne sont jamais l'option recommandée : mesuré, alléger laisse la page à 10 images/s
  et les calques n'y changent rien sous WebKit (ACME, 2026-12-16).
- **Les originaux restent intacts** (artboards, médias, design system) : les versions peintes sont des copies, dans le cache de
  l'export et dans la sortie ; sans JavaScript, la page garde ses lueurs CSS d'origine.
- **Toutes les formes de l'effet** se traitent ensemble : `filter: drop-shadow`, `box-shadow` à flou, `text-shadow` à flou. En
  corriger une seule laisse la page lente (2026-12-16 : `drop-shadow` corrigé seul, « je pensais que c'était histoire réglée, mais
  c'est pas réglé en fait »).

## Où peindre chaque lueur
| Porteur | Peinte une fois | Référence |
|---|---|---|
| Image, GIF, WebP animé | cuite **dans le fichier**, chaque image de l'animation avec son halo, à l'export (Chromium rend l'image avec son filtre sur fond transparent, à la résolution du fichier) | kumo `site/cuire-lueurs.mjs` (6c43d02) ; ACME `refonte/site/lueurs.py` (6801da3) |
| Forme SVG | halo posé en fond sous la forme | ACME 245b243 |
| Titre SVG en arc (`<text>`) | **tout** titre cuit entier en image à l'export (lueur héritée et filtre), densité 2, SVG gardé en `visibility:hidden` | ACME `lueurs.py` `cuire_titres` (02d8196) |
| &nbsp; | **Cuire sans `lueur-peinte.js`** : bloquer le script pendant la cuisson (`context.route('**/lueur-peinte.js', r => r.abort())`) et mettre une version dans la clé du cache pour recuire ; sinon ses canevas (`visibility: visible !important` en ligne) échappent à la feuille qui isole le titre, paraissent dans un rendu de la différence et pas dans l'autre, et s'impriment dans la lueur (bande bleu foncé à bord net sous l'en-tête) | ACME `lueurs-svg.mjs` (a82c240) |
| Cadre, carte, plaque (boîte) | partie floue de l'ombre cuite en image de 9 tranches (`border-image` + `border-image-outset`) ; anneau et reflets sans flou restent en `box-shadow` | ACME 16f514a |
| Texte qui ne bouge pas (page au pixel) | cuit d'avance, ou peint à l'ouverture comme ci-dessous | — |
| Texte qui coule (largeur variable) | **peint par le navigateur à l'ouverture** : un canevas sous le texte, ombres dessinées une fois, `text-shadow:none` en ligne ; repeint au redimensionnement et à l'arrivée d'une police | `scripts/lueur-peinte.js` (canevas gardés, repeints seuls quand leur élément change de taille ; copie d'ACME fc2f27e) |
| Longue liste (journal, historique) | aucune sur ses lignes blanches : `lueur-peinte` peint toutes les lignes d'un bloc, même cachées, et la page ne répond plus (78 lignes : 5 s sur un vrai téléphone ; 100 lignes, processeur ralenti 6 fois : 17 s, puis 0,7 s sans lueur) | kumo, 2026-12-31 |
| Texte posé sur un fond blanc | aucune : la lueur y est invisible (écart mesuré ≤ 20 niveaux, 3 pixels au plus au-dessus de 16) | ACME 6bcc211 ; kumo 8342968 |
| Bouton, pastille dans l'interface | avec lueur par défaut (Voky, 2026-12-21 : « Moi, j'aime bien quand il y a des lueurs ») ; kumo sans (Voky, 2026-12-11 : « lorsqu'ils sont compris dans des zones qui appartiennent à l'interface […] il n'y a pas besoin d'outer glow blanc ») | kumo `docs/ui.md` |
**Une lueur peinte posée dans la page est une vraie boîte : coupée au bord de sa zone**, sinon elle élargit la zone qui défile
(barre en largeur, dernière ligne cachée) : coupe à la partie visible d'une zone `hidden`/`clip`, dans le repère d'un ancêtre qui
glisse (`translate`), arrondi vers le bas, la coupe dans la clé du cache ; vérifié par la mesure des zones avec et sans lueurs
(kumo 55184cb, b770871 : 110 écarts, liste du téléphone 265 px pour 263).
Chaque animation vit aussi sur son propre calque (`will-change: transform`) : la scène autour n'est plus redessinée à chaque image
(kumo 1b51800) ; sous WebKit, ce calque n'a rien gagné chez ACME.
Avec des lueurs peintes, ce calque coûte même au bureau : kumo, calendrier en paysage, 6 à 30 ms par image gagnés sans lui
(`will-change:auto`, 2026-12-18) ; au téléphone il reste, sa glissade passant de 22 à 32-59 ms sans lui. Se mesure par format.

## Avant de monter une page
Toutes les causes mesurées, leurs corrections et ce qui n'a rien changé : [`causes.md`](causes.md).
- **Aucune lueur calculée au défilement** : chaque porteur prend sa ligne du tableau ci-dessus dès l'export ; une ombre floue en
  CSS ne reste que pour un élément animé ou qui change au survol.
- **Lueur de texte : seulement où elle se voit** (pas sur fond blanc) ; ailleurs, `scripts/lueur-peinte.js` branché en `defer`
  sur toutes les pages. Jamais de lueur héritée de la racine : elle atteint tableaux et titres SVG sans qu'on la voie.
- **Animation répétée (vignettes, cartes) : vidéo MP4 H.264 en boucle**, `<video autoplay muted loop playsinline poster>`, jamais
  WebP ni GIF animé (21 WebP animés figent WebKit 16 s ; en MP4, 0,5 s : [`causes.md`](causes.md)). Au plus 8 animations visibles
  à la fois (seuil provisoire, non mesuré comme seuil ; Voky « 2a »).
- **Chaque image animée a un fichier à sa taille d'affichage, par format** : bureau ≤ sa largeur CSS (×1,5 au plus pour Retina) ;
  téléphone ≤ largeur affichée × 3, en `srcset` `w` + `sizes` en `vw` (`mobiles.py` d'ACME le fait pour tout WebP animé du bloc
  mobile). Le coût suit les pixels du fichier : 14 animations passent de 13 à 61 images/s ([`causes.md`](causes.md)).
- **Aucune feuille `<style>` dans un bloc qui s'ajoute ou se retire** (fenêtre, gabarit d'état) : Safari refait tous les styles de la page à
  chaque pose (56 à 74 ms par clic contre 4 à 7, 2026-12-20 ; les `:has()`, soupçonnés, n'y étaient pour rien). L'export remonte chaque feuille
  distincte une fois, à la fin de la feuille principale (`remonter_styles`, `site/exporter.py`).
- **Mesurer sous charge ≤ 20 (`uptime`) et en paires avant/après**, l'une juste après l'autre : au-delà, WebKit fige des deux côtés.
- **Pas de fond collant (`sticky`) sous une longue partie au téléphone** (provisoire, à mesurer sur iPhone ; Voky « 2a ») : il coûte la moitié des images/s, et rien ne l'allège.
- **Contrôle automatique dès la première page**, modèle `verifier.mjs` d'ACME
  (`~/projects/acme-site-code-site/refonte/site/verifier.mjs`) : `fluidite` (WebKit, 1920 et 393 en densité 3,
  code 1 sous 20 images/s en défilant), `lueurs` (code 1 si un texte visible garde 4 ombres ou plus), `parties` (parties communes
  parcourues en mouvement normal et réduit). Lancé à chaque export d'une page neuve, pas seulement quand Voky se plaint.

## Mesurer
- **Sous WebKit**, pas sous Chrome : Chrome ne voit pas ces lenteurs (2026-12-15 : 424 ms par image sous Safari, rien sous Chrome).
  `node scripts/mesurer-webkit.mjs <base> <route> <largeur> <hauteur> [css | js:code]`, `ATTENTE=10000`, `PLAYWRIGHT` = chemin
  du `index.mjs` de Playwright du projet. Fluide : au moins 20 images/s en défilant ; `null` = figée.
- **Couper pour trouver** : le dernier argument injecte un CSS (`*{text-shadow:none!important}`) ou un code (`js:…`) ; une coupe
  à la fois dit quel effet fige la page. Témoin : une page vide tourne à 61 images/s.
- **Si aucun effet ne ressort, dichotomie des blocs** : cacher une partie (`.ecran2{visibility:hidden}`), puis chaque moitié, puis
  chaque famille d'éléments, jusqu'à la classe coupable ; deux moitiés qui coûtent toutes deux = élément réparti partout. Pour
  ôter un coût, `display:none` : `visibility:hidden` garde l'image décodée. Écarter le JS par une sonde (durée des
  `ResizeObserver`, 24 ms sur TPO).
- **Lire aussi la pire image** (`pire`, en ms), pas seulement la moyenne : un gel de 8 s se cache dans une moyenne de 3 images/s.
- **Chaque mesure sous `timeout 180`** (une page figée bloque WebKit sans fin) ; **deux passes par cas**, la charge notée
  (`uptime`) : sous 8 à 37 de charge sur 32 cœurs, une passe varie de ×2 à ×5 ; seul un écart qui tient aux deux passes compte.
- WebKit de Playwright sous Linux décode et compose en logiciel : une lenteur qui reste se confirme sur un vrai Safari.
- **Chaque coupe se mesure sur la page déjà exportée** (CSS ou code injecté), jamais par un export complet par essai : l'export
  ne se refait qu'une fois, à la fin (2026-12-16 : cinq exports de 10 min, dont 9 d'attente, pour un agent resté figé une heure).
- **Bornées** : avant/après sur la page du défaut et deux voisines, à 1920 et 393 ; la correction d'export vaut pour toutes les
  pages. Le projet porte un contrôle automatique (`verifier.mjs fluidite` chez kumo et ACME), qui échoue sous 20 images/s.
- **Fidélité** : captures avant/après, écart max et pixels au-dessus de 16 niveaux, puis un zoom des zones qui bougent le plus,
  regardé de ses yeux. Aucune différence visible.

*Fini : chaque lueur visible est toujours là, peinte une fois ; la page du défaut et ses voisines passent 20 images/s sous WebKit au
bureau et au téléphone ; l'écart de rendu est regardé.*
