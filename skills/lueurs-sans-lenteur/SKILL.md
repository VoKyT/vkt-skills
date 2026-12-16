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
| Cadre, carte, plaque (boîte) | partie floue de l'ombre cuite en image de 9 tranches (`border-image` + `border-image-outset`) ; anneau et reflets sans flou restent en `box-shadow` | ACME 16f514a |
| Texte qui ne bouge pas (page au pixel) | cuit d'avance, ou peint à l'ouverture comme ci-dessous | — |
| Texte qui coule (largeur variable) | **peint par le navigateur à l'ouverture** : un canevas sous le texte, ombres dessinées une fois, `text-shadow:none` en ligne ; repeint au redimensionnement et à l'arrivée d'une police | `scripts/lueur-peinte.js` (prototype) ; ACME `refonte/site/static/lueur-peinte.js` |
| Texte posé sur un fond blanc | aucune : la lueur y est invisible (écart mesuré ≤ 20 niveaux, 3 pixels au plus au-dessus de 16) | ACME 6bcc211 ; kumo 8342968 |
| Bouton, pastille dans l'interface | selon le projet : kumo n'en met pas (Voky, 2026-12-11 : « lorsqu'ils sont compris dans des zones qui appartiennent à l'interface […] il n'y a pas besoin d'outer glow blanc ») | kumo `docs/ui.md` |
Chaque animation vit aussi sur son propre calque (`will-change: transform`) : la scène autour n'est plus redessinée à chaque image
(kumo 1b51800).

## Mesurer
- **Sous WebKit**, pas sous Chrome : Chrome ne voit pas ces lenteurs (2026-12-15 : 424 ms par image sous Safari, rien sous Chrome).
  `node scripts/mesurer-webkit.mjs <base> <route> <largeur> <hauteur> [css | js:code]`, `ATTENTE=10000`, `PLAYWRIGHT` = chemin
  du `index.mjs` de Playwright du projet. Fluide : au moins 20 images/s en défilant ; `null` = figée.
- **Couper pour trouver** : le dernier argument injecte un CSS (`*{text-shadow:none!important}`) ou un code (`js:…`) ; une coupe
  à la fois dit quel effet fige la page. Témoin : une page vide tourne à 61 images/s.
- **Chaque coupe se mesure sur la page déjà exportée** (CSS ou code injecté), jamais par un export complet par essai : l'export
  ne se refait qu'une fois, à la fin (2026-12-16 : cinq exports de 10 min, dont 9 d'attente, pour un agent resté figé une heure).
- **Bornées** : avant/après sur la page du défaut et deux voisines, à 1920 et 393 ; la correction d'export vaut pour toutes les
  pages. Le projet porte un contrôle automatique (`verifier.mjs fluidite` chez kumo et ACME), qui échoue sous 20 images/s.
- **Fidélité** : captures avant/après, écart max et pixels au-dessus de 16 niveaux, puis un zoom des zones qui bougent le plus,
  regardé de ses yeux. Aucune différence visible.

*Fini : chaque lueur visible est toujours là, peinte une fois ; la page du défaut et ses voisines passent 20 images/s sous WebKit au
bureau et au téléphone ; l'écart de rendu est regardé.*
