# Relever, monter, comparer

## Le relevé

**Le repère.** Une référence n'est pas à la taille du format : chaque coordonnée lue sur l'image se
convertit. Écran de l'image de `x0` à `x1` et de `y0` à `y1`, format `L × H` :

```
x_css = (x_image - x0) * L / (x1 - x0)        y_css = (y_image - y0) * H / (y1 - y0)
```

Les deux rapports diffèrent presque toujours (l'outil rend du 2:3 ou du 3:2) : on étire l'image vers
le format, et le décor avec elle, pour que décor et interface gardent leurs positions relatives.
Accueil ACME : mobile 9,5 % en hauteur, tablette 5,5 %. Le dire dans les écarts.

**Les boîtes.** Pour chaque bloc (barre, menu, titre, texte, bouton, carte, pied), lire ses quatre
bords sur l'image et les convertir. Un cercle garde le rapport horizontal.

**Les textes.** Un texte prend la taille d'usage de son rôle (`SKILL.md`, « La référence se copie, sauf la taille des textes »),
et sa boîte se resserre autour ; la taille peinte ne se relève plus (Voky, 2026-12-07). `mesurer-texte.mjs` sert encore à
vérifier qu'un texte tient dans sa boîte resserrée. Le retour à la ligne suit la boîte, pas l'image.

**Les images.** Une image détourée a des marges : `contour-alpha.sh` donne son contour utile en
fractions. Pour qu'il tombe sur la boîte relevée `(gauche, haut, largeur)` :

```
largeur_img = largeur / (x1 - x0)      left = gauche - x0 * largeur_img      top = haut - y0 * largeur_img
```

## Le montage dans Claude Design

Le type Design donne ses propres instructions à la création du canevas : les lire. Ce qui suit est ce
qu'elles ne disent pas, ou ce qu'on a tranché contre elles.

- Un artboard est un fichier `project/<direction>-<page>-<format>.dc.html` ; le format est dans le nom
  (`-bureau`, `-mobile`, `-tablette`), c'est lui que lit le rendu local. `canvas.json` le déclare
  (`w`, `h`, `expand: "fill"`, `page`).
- **Un canevas en plusieurs pages** : chaque artboard déclare sa `page` dans `canvas.json`, une page de canevas (un onglet) par
  page du site ; jamais tout sur une seule page : l'artefact devient trop long à charger et bugue (Voky, 2026-12-07).
- **Jamais un onglet par format ni par état** : dans l'onglet de sa page, une rangée bureau puis une rangée téléphone, chaque état
  à côté de son écran de base (Voky, 2026-12-14, « 1a » : kumo coupé en « Calendrier bureau », « Calendrier téléphone », « États
  bureau », « États téléphone » ; « on va faire d'autres applications plus tard et ça va faire trop d'onglets »).
- **Les images du montage, en fichiers du canevas** (`project/medias/…`, liées en relatif ; un seul `publish_files`) ; les polices
  en `/_blob/<id>` ; aucun fichier au-dessus de 2 Mio, que le chargeur ignore (WebP). Modèle : kumo, `canevas_lot.py`.
- Les images se déposent une à une (`Artifact`, `asset: true`) et s'écrivent `/_blob/<id>` dans
  l'artboard. Le décor passe par une classe dans `<helmet><style>`
  (`.ciel{background-image:url("/_blob/…")}`), avec `background-size: 100% 100%` sur la racine.
- **Bureau** : mise en page en flux (grille, flex), racine à `min-height` du format.
- **Mobile et tablette** copiés d'une référence : racine à hauteur fixe, **blocs en position
  absolue** aux boîtes relevées. C'est ce qui rend la page superposable.
- **Une page plus haute qu'un écran** se monte sur un seul décor, tiré de la page entière
  (1920 × 3840) ; les blocs de l'écran 2 se relèvent sur les images 2.1, 2.2 et se placent à leur
  hauteur d'écran. La hauteur de l'artboard suit le contenu, le reste du décor attend les ajouts.
- Sans trou `{{…}}` ni boucle : le rendu local n'a pas le moteur du canevas et affiche le balisage
  tel quel.
- Le type dit de ne jamais vérifier. On vérifie toujours : la demande de Voky l'emporte.
- Avant de republier `canvas.json`, le relire sur le canevas si le dernier dépôt annonce une version
  plus récente.

## Les effets de la référence kawaii

- **Lueur externe** (le halo blanc derrière un titre ou l'illustration principale, quel que soit le
  nombre de ses personnages) : deux `drop-shadow` blancs, un serré et un large, plus une ombre bleue
  portée. Sous l'illustration, un disque en `radial-gradient` blanc. La regarder sur la planche : une
  lueur plus faible que celle de la référence est un écart, Voky le voit.
- **Titre courbé** : du vrai texte sur un arc, `<svg>` avec `<textPath>` sur un `<path>` en `Q`.
  Deux calques du même texte : dessous, contour blanc épais ; dessus, le remplissage en dégradé avec
  un contour de sa propre couleur pour l'épaissir. `preserveAspectRatio="none"` et un `aspect-ratio`
  plus haut que la `viewBox` étirent les lettres en hauteur. Un texte plus long que son arc est
  **coupé sans erreur** : mesurer sa largeur naturelle d'abord.
- **Verre** : fond blanc à 0,66, bordure blanche, `backdrop-filter: blur`, ombre bleue douce.
- **Bouton brillant** : dégradé vertical, reflet `inset` blanc en haut, ombre de la teinte.
- **Logo opaque** : le poser dans un badge rond (`overflow: hidden`), jamais nu sur une couleur.
- Les mots à dire à Voky : lueur externe, halo, verre dépoli.

## La boucle de comparaison

1. Rendre l'artboard (capture pleine page).
2. `comparer.sh` : `pile` pour le bureau et la tablette, `cote` pour le mobile, avec le rognage de
   l'écran si la référence a un cadre.
3. Regarder la planche entière, puis le haut de page agrandi : c'est là que tout se joue.
4. Écrire ce qui diffère, corriger, recommencer. L'accueil a demandé quatre à cinq passes par format.

Ce qu'une passe attrape, dans l'ordre où c'est arrivé : texte d'arc coupé, titre trop large, page
plus haute que le format, libellé de menu sur deux lignes, mascotte cachée par un menu, élément du
décor en double avec une image à part, texte passant sous une lueur, icône débordant de sa carte.

**Écarts qu'on laisse, et qu'on nomme** : pas de cadre d'appareil ni de barre d'état ; titre en texte,
moins bombé qu'une image ; étirement du repère ; contenu réel à la place du contenu inventé.
