---
name: etirer-en-tranches
description: Étirer une forme dessinée (nuage, ruban, plaque) à la longueur de son texte : un kit généré en trois morceaux (embout gauche, boucle, embout droit), coupé et raccordé au calcul par trancher.py, posé en CSS, la boucle répétée sous le texte. Use when un titre posé sur une forme peinte doit suivre sa chaîne (autre langue, autre longueur), quand le nuage-titre se pose, se refait ou montre un joint au zoom, ou quand une plaque dessinée (cadre, plaque, carte) doit grandir dans les deux sens (kit 3 × 3, neuf couches).
---

# Étirer en tranches

revu le : 2026-12-11

Technique de Voky (2026-12-08, « 8a ») : « peu importe la taille, je suis censé pouvoir mettre ce que je veux et ça agrandira en
fonction de ma chaîne de caractères ». Une forme peinte à la longueur d'un titre ne va plus quand le texte change.

```
 page validée : la forme, son texte effacé            (1. découpe)
   ▼
 une image, trois morceaux sur fond transparent        (2. kit)
   ▼
 trancher.py --ajuster : gauche, boucle, droite        (3. tranches : raccord ≤ 2 px, ΔE ≤ 3)
   ▼
 CSS : embouts en ::before / ::after, boucle en fond    (4. composant)
   ▼
 page de preuve, joints zoomés ×4                       (5. preuve)
```

## Les étapes

1. **Découpe** : la boîte de la forme sur la page validée, avec une marge ; texte, voisins et ce qui la chevauche effacés au calcul,
   remplis rangée par rangée de la couleur médiane de la forme (le plus proche voisin laisse des fantômes en flocons) ; dehors, le
   ciel uni. *Fini : la forme seule, sans lettre, son contour fermé.*
2. **Kit** : prompt `<projet>/maquette/prompts-images/kit-<nom>.txt` (« Le prompt du kit ») ; Codex (`generer-image.sh` de
   `maquette-par-reference`), plafond fermé : `generer-image-api.sh <prompt> <dossier neuf> 1536x1024 --genre=element --destination=<zone> --transparent
   <découpe.png>` (effort medium, complexité basse, la norme ; un cran de plus par essai raté) (voile d'alpha retiré). Rang : la page plus une. *Fini : regardé sur orange, trois morceaux, coupes droites et
   ouvertes, aucun texte ni voisin ; sinon une seconde génération, le défaut écrit dans le prompt.*
3. **Tranches** : `uv run -q --with Pillow --with numpy python scripts/trancher.py <kit.png> <sortie/> --ajuster`. Imprime le
   raccord, l'écart de couleur et les rapports largeur / hauteur ; code 1 au-delà de 2 px ou de ΔE 3, code 2 sans trois morceaux
   (voile d'alpha : `nettoyer-alpha.py` d'abord). Puis WebP sans perte (`lossless=True`), l'original du kit dans
   `references/sources/`. *Fini : code 0 ; l'assemblage (embout, deux boucles, embout) regardé sur orange, ses joints zoomés ×4 :
   contour continu, sans V ni dent, ombre sans couture.*
4. **Composant** (« Le CSS ») : les rapports imprimés recopiés dans le CSS. *Fini : un texte très court garde une boucle entière
   et ses deux embouts ; un long texte reste sur une ligne.*
5. **Preuve** : une page qui pose le composant avec un texte très court, des titres en français et en anglais, 40 caractères, une
   largeur minimale nulle et grande, au bureau et au mobile ; capture pleine page, mesures de chaque forme (largeur, embouts,
   boucles, étirement, une ligne, débordement), joints zoomés ×4 regardés de sa main. *Fini : chaque joint regardé ; ce qui ne
   tient pas (une largeur de mobile dépassée) mesuré et dit.*

## Le prompt du kit

```
The attached image shows <la forme> with a thick black outline, the <rôle> that holds <le texte>. Using it as the style
reference, draw a kit of three separate pieces of that same <forme>, side by side in one row from left to right, with wide empty
gaps of transparent background between them, so that the pieces can be put back together and the middle one repeated as many
times as needed.
First, the left end cap: the rounded left end, cut straight vertically on its right side.
Then a middle segment, about twice as wide as it is tall, cut straight vertically on both sides, that tiles seamlessly with itself
and with both caps: its top outline and its bottom outline are at exactly the same height at its left edge and at its right edge.
Last, the right end cap: the rounded right end, cut straight vertically on its left side.
Both caps are exactly as tall as the middle segment, and at their cut side their top outline and bottom outline are at the same
height as at the edges of the middle segment. A cut side stays open: no outline along a cut.
Same style as the image: <trait par trait, couleurs en hexadécimal>.
No text, no letters, <voisins nommés>. Transparent background, no shadow, no border.
```

## Ce que fait --ajuster

Sans nouvelle génération, dans cet ordre (détail : docstring de `scripts/trancher.py`) :

| Étape | Ce qu'elle tient |
|---|---|
| Coupes choisies ensemble | la boucle entre deux colonnes de même contour (1 px sur sept colonnes) ; la fin de chaque embout a la forme de la boucle qu'elle touche (seize colonnes) |
| Pli des embouts | près de la coupe, le contour de l'embout glisse vers celui de la boucle, niveau et pente ; contours lus au sous-pixel |
| Fondu des couleurs | le dedans seul (contour et sa frange exclus), là où l'ombre d'un joint dépasse ΔE 1 au 90e centile |
| Fondu des colonnes | dernier recours, colonnes entières, si un joint dépasse encore 2 px ou ΔE 3 |

Écartés, vus sur le kit de kumo : étirer tout l'embout (+13 %, des bouts plus gros que la boucle) ; fondre des colonnes entières
vers une seule colonne (traînée floue) ; plier sur un contour arrondi au pixel (dents de 1,5 px) ; plier vers un niveau seul (un V au
joint) ; fondre le dedans sans marge (un trait gris sous le contour).

## Le CSS

- La forme est un bloc `display: flex` en `width: max-content` : le texte décide de la largeur, une seule ligne.
- Embouts : `::before` et `::after`, `position: absolute`, largeur = hauteur × rapport, débordant d'un pixel sur la boucle (bord à
  bord, à une position fractionnaire, le fond passe entre eux : un filet clair).
- Boucle : fond `auto 100% round no-repeat content-box`, `padding` = largeurs des embouts ; `round` met un nombre entier de boucles.
- **Une forme qui porte un titre se serre à son texte** : à gauche et à droite de son contenu (texte et signes), le même air qu'en
  haut et en bas, mesuré sur l'encre ; jamais la largeur d'un voisin, et l'encre centrée dans la partie claire (Voky, 2026-12-13 :
  « cet objet il doit s'adapter surtout à la taille de l'écriture »).
- `min-width: max(var(--<min>, 0px), embouts + une boucle)` : sans la boucle minimale, `round` écrase la boucle sous « Hi ».
- Texte centré sur toute la forme : une marge égale à l'écart des deux embouts, du côté du plus étroit (sinon le texte se centre
  entre les embouts, 23 px trop à gauche sur kumo).
- Rapports largeur / hauteur : copie imposée (le CSS ne lit pas la taille d'une image), à recopier quand le kit change.
- Chemins des images : depuis le dossier des artboards quand la feuille de style y est collée.
- kumo : `.nuage-titre` de `maquette/outils/montage.css`.

## Plaques dessinées : kit 3 × 3

Une plaque qui grandit dans les deux sens (kumo, « 4a », 2026-12-09) : un kit de neuf morceaux séparés, posé en neuf couches
qui se chevauchent d'un pixel. Jamais `border-image` : posé en biais ou à un demi-pixel, il laissait passer le fond le long des quatre
coupes (814 à 1 294 px sur fond magenta).

1. **Découpe** : la plaque peinte de la page, vide (ni texte, ni grille, ni symbole, ni liseré), dehors le ciel.
2. **Kit** : prompt `<projet>/maquette/prompts-images/kit-plaque-<nom>.txt` : neuf morceaux en grille 3 × 3 séparés par du
   transparent ; quatre coins, quatre bords dessinés en motif répétable (petites bosses, trait qui se raccorde à lui-même), le centre
   en aplat ; côtés coupés ouverts ; couleurs en hexadécimal. **Par l'API payante, sans demander** (Voky, 2026-12-11 : « tous les
   blocs […] doivent être dessinés par l'API payante. Avec un kit futurement étirable ») : Codex tant qu'il a des places
   (`generer-image.sh`, gratuit), sinon OpenAI, `maquette-par-reference/scripts/generer-image-api.sh <prompt> <dossier> <taille>
   --genre=kit --destination=<zone de la plaque, px CSS> --transparent [découpe ou kit de style]` ; jamais Nano Banana 3, que le
   vérificateur refuse (Voky, 2026-12-11 : un kit « doit respecter le côté kawaii cute animé, ce que n'arrive pas à faire
   nanobanana3 » ; l'agenda et le chevalet de kumo, faits par lui avant, restent) ; jamais une forme dessinée en CSS à la place. Une partie qui ne s'étire pas (reliure, ruban, pieds) se dessine
   sur la même image, à part, et se pose dessus. Un essai ; Voky juge les neuf morceaux. *Fini : regardé sur orange.*
3. **Morceaux** : `trancher.py <kit.png> <sortie/> --grille 3x3 --ajuster` écrit les neuf PNG (`coin-hg`, `haut`, `coin-hd`,
   `gauche`, `centre`, `droite`, `coin-bg`, `bas`, `coin-bd`), imprime `raccords`, `morceaux` (tailles), `centre` ; code 1 au-delà
   d'un seuil, code 2 sans kit. WebP sans perte avec `exact=True`.
4. **CSS** : la plaque est un calque `inset: 0; z-index: -1` sous le contenu d'un bloc `position: relative` qui isole son
   empilement. L'élément peint les bords du haut et du bas (`round`) et le centre (aplat glissé de 2 px sous les bords : Chrome
   arrondit à part la place et la taille d'une image de fond, un pixel de chevauchement s'y perdait) ; `::before` les bords de gauche
   et de droite, glissés d'un pixel sous les coins ; `::after` les quatre coins à leur hauteur exacte, débordant d'un pixel en largeur seulement (agrandis d'un pixel en hauteur, ils décalaient d'un pixel le trait sous la barre de l'éphéméride à chaque joint coin|bord du haut ; mesuré 2026-12-11, kumo). Tailles des coins : copie imposée de `morceaux`. Échelle = trait
   voulu / trait dessiné. Lueur sur le bloc (`drop-shadow`, elle suit le dessin, même tourné). **Taille minimale d'une plaque** =
   somme de ses coins recoupés × échelle, en largeur et en hauteur (plus petite, le navigateur réduit les coins et le trait maigrit). **Réduire les textes d'un bloc ne réduit ni ses coins ni ses marges** : le `padding` d'un bloc sur plaque est tenu par les coins
   dessinés et ses accessoires (pieds, feutres) ; textes et contrôles rétrécissent, ces marges restent (kumo, 2026-12-12 : × 0,65
   sur le chevalet, la carte sortait du tableau et le titre touchait le liseré, juge à 48).
5. **Preuve** : chaque plaque à trois tailles, une carte tournée, une survolée ; joints zoomés ×4 ; banc des fuites, rendu sur
   magenta puis sur vert (tourné, agrandi de 8 %, demi-pixel, survol, ×1,5 ; DPR 1 et 2) : un pixel qui change avec le fond, à plus de
   5 px du dehors, est du fond qui passe.

| `--grille 3x3 --ajuster` | Ce qu'il tient |
|---|---|
| Morceaux | trois bandes de rangées, trois morceaux par bande ; chaque côté coupé rogné de sa frange (alpha partiel, filet gris, filet clair décalé en bloc : `FILET`) ; 4 px transparents gardés côté dehors (au ras, une crête touchait la rangée 0 et ne se pliait plus) |
| Aplat | le dedans (relié au côté intérieur du morceau) à la couleur du centre au-delà de 6 px du bord dessiné ; contour, rebord et reflet du rebord gardés |
| Recoupe | chaque coin recoupé à sa courbe (là où tous ses traits restent à l'ondulation du bord près, plus 1 px, de leur hauteur près de la coupe) plus `MARGE_COIN`, côté dehors gardé, jamais sous le bord dessiné plus l'aplat ; une bande sans trait dessous (fin du bord, dedans relié) qui courbe plus loin que les traits garde sa courbe plus la largeur du fondu (calendrier papier) ; les bords à la même épaisseur. L'intérieur retiré est de l'aplat que le centre et les bords répétés couvrent |
| Débord | un morceau dont le contour, près des joints, dépasse celui d'un voisin de plus de `DEBORD` (8 px) est décalé d'autant côté dehors, jamais plié ; une coupe ne s'y pose pas (barre de l'éphéméride plus large que la carte de 33 px : pliée, elle perdait son débord ; Nano Banana 3, 21 px : coupée dans la barre) |
| Trios | chaque bord et ses deux coins, le dehors ramené en haut : bord coupé sur une période (`FENETRE_KIT`), replié sur son début, coins pliés sur lui. Le pli suit tous les traits (`_traits` : bords du contour et du trait du rebord, passages bruts au sous-pixel). Colonne pleine : médiane plus claire qu'un trait (`TRAIT`) ; à 150, la barre rose (luma 148) ne se coupait pas, son trait marchait d'1 px |
| Fondu | aux trois joints d'un bord, l'écart de couleur par rangée ajouté en rampe douce aux pixels clairs, et à une bande d'un ton moyen loin d'un trait (la barre rose : ΔE 1,07 → 0,55) |
| Égalisation | coins égaux par rangée et par colonne ; chaque bord aussi épais que ses coins (grille 3 × 3 franche) |
| Raccords | `coin\|bord`, `bord\|bord` (contour et fin du bord, px), `ecart` et `bord\|centre` (ΔE), `traits` (saut d'un trait à un joint, `TRAITS_MAX`), `dents` (zigzag d'un trait près d'une coupe, `DENTS_MAX`), `taches` (saut de clarté d'une bande claire là où le fondu peint, `TACHES_MAX`) ; côté coin, lus où il prolonge le bord (`_droit` : traits, contour et fin à `DEBORD` près), le bout d'une barre est du dessin |

Écartés : le panneau entier coupé en 3 × 3 et posé en `border-image` (fuites) ; plier sur le contour et la fin du bord seuls (la
fin du bord, entière et bruitée, dentait les coins de 0,8 à 2,1 px ; le trait violet du mois gardait une marche de 1,4 px) ; lisser
les traits (le joint glissait d'un tiers de pixel) ; fondre en recopiant la boucle rangée par rangée (le rebord d'une autre
profondeur y posait des plaques claires). Cas réels des tests (`scripts/kits-reels/`) : les deux kits du mois, le calendrier papier,
le trieur-feuille, la face de l'éphéméride (Codex) et sa version Nano Banana 3 (barre qui déborde de 33 et 21 px).

## Mesures

Nuage-titre de kumo (2026-12-08, `paillasse/agents/nuage/` de `kumo-maquettes`) :

| Mesure | Résultat |
|---|---|
| Kit | 1 génération, API effort bas, 1536 × 1024, 12 s, 1 393 jetons ; trois morceaux, coupes ouvertes, aucun texte |
| Brut | raccord 33 px, ΔE 2,57 |
| Ajusté | raccord 0 px, ΔE 0,44, ombre 0,67 au 90e centile ; tranches 227, 355 et 305 × 237 px |
| Hauteur | 140 px pour un titre de 48 px (nuage peint de la référence) : 2,92 fois le texte |
| Mobile | à 32 px, embouts de 89 et 120 px : seul un titre très court tient dans 393 px (« Notre calendrier mimi » : 559 px) |

Plaques de kumo (2026-12-09, `paillasse/agents/panneaux/` de `kumo-maquettes`) :

| Mesure | Résultat |
|---|---|
| Kits | 3 générations Codex en parallèle (une place libre au registre), 51 à 77 s ; jetons non publiés par Codex ; vides, sans texte |
| Bruts | coin\|bord 1 à 5 px, ΔE 2,1 à 3,6 (code 1) |
| Ajustés | mois, blanche, carte : coin\|bord 0, 1 et 1 px ; traits 0,11, 0,10 et 0,14 px ; dents 0,26, 0,24 et 0,16 ; taches 0,62, 0,25 et 0,32 ; ΔE 0 |
| Courbes | coins dessinés de 227 à 344 px ; leur courbe en prend 113 à 142 (mois, blanche), 168 à 215 (carte) ; recoupés de 130 à 220 |
| Nano Banana 3 | kit du mois d'un autre agent, ajusté : traits 0,12 px, dents 0,34, taches 0,84 ; son rebord porte un reflet clair dessiné, gardé |
| Poids | WebP sans perte 86, 31 et 42 Ko (huit morceaux ; le centre est une couleur CSS) |
| Mobile | plus petite plaque : mois 173 × 177 px, blanche 116 × 125, carte 162 × 143 (avant la recoupe : 295 × 259, 278 × 277, 258 × 256) |
| Éphéméride | face Codex (2026-12-11) : code 0, traits 0,17, taches 0,27, ΔE 0,55 ; plus petite plaque 426 × 289 px au trait du kit, débord compris |
