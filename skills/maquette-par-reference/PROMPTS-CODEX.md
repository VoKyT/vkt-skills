# Appeler Codex et lui parler

Codex génère par son outil `image_gen`, appelé ici en ligne de commande. Les prompts s'écrivent en
anglais, un fichier par image, gardés dans le projet (`refonte/prompts-images/` chez ACME).

## L'appel

```bash
scripts/generer-image.sh prompts/mascotte.txt paillasse/gen/mascotte logo.png references/landing_page.png
```

- Le dossier de sortie doit être **neuf** ; l'image sort en `generated.png` (1254 × 1254 en carré,
  1672 × 941 en 16:9, 1536 × 1024 en 3:2, 1024 × 1536 en 2:3).
- Une génération prend une à deux minutes. Plusieurs se lancent **en parallèle** en arrière-plan.
- Jusqu'à 8 références jointes. Joindre le **logo** pour un personnage, la **référence** pour le style.
- **Plafond** : les réglages de Voky portent `FORGE_SESSION_IMAGES=0`. Le script le lève à 16 images
  par 12 heures, sur son accord du 2026-11-18. Le compte se tient dans **un registre par projet**,
  hors du dépôt (`~/.local/state/maquette-par-reference/<projet>/`, commun à ses worktrees) : le
  script l'annonce à chaque appel. Dire le nombre d'appels dans le rendu.
- **Plafond atteint** : passer par l'API OpenAI tant qu'il est fermé, sans plafond d'appels payants, revenir à Codex dès qu'une place se rouvre
  (règle de Voky du 2026-11-18). Lire le registre avant chaque image : `generer-image.sh` l'annonce, et répond
  `session cap reached` quand les 16 places sont prises. Le plafond reste à 16.
- **La clé** est celle de MyApp : `OPENAI_API_KEY` dans `~/projects/my-app/.env`. Le script
  la lit à chaque appel ; elle reste dans ce fichier, hors de toute sortie et de tout dépôt. Clé refusée ou absente :
  s'arrêter, dire l'heure où Codex se rouvre, appeler Voky.
- **L'appel par l'API** : `scripts/generer-image-api.sh <prompt.txt> <dossier neuf> <taille> --genre=<genre> --destination=LxH [--transparent] [références…]`,
  La taille se donne ici (Codex la lisait dans le prompt), les deux côtés multiples de 16 ; `--transparent` pour une
  image à part.
- **Modèle : toujours `gpt-image-2.6-sunburst`** (Voky, 2026-11-18), fixé dans le script.
- **Effort `max` pour la page en grand et les feuilles de l'écran 2 (`--page`), `xhigh` pour les feuilles de l'écran 1 et de
  l'écran 3 (`--feuille`), `medium` sinon** (Voky, 2026-11-25 ; `max` pour toute feuille le 2026-11-21, `medium` le matin même,
  `high` du 2026-11-18 au 20) : c'est le
  réglage `quality` de l'API, le script l'impose selon le genre d'image. Jetons de sortie d'une image 1920 × 3840 : `medium`
  2 228 (40 s), `high` 2 700, `xhigh` 4 799 (66 s), `max` 10 798 (89 s ; accepté, au-dessus de `xhigh`), mesurés le 2026-11-21 sur
  la feuille de l'accueil, complexité `high` ; ils ne dépendent que de la taille et de l'effort. En `xhigh` et en `max`, textes
  presque sans faute sur les neuf miniatures et image plus nette qu'en `medium` ; `max` a donné des mises en page plus
  inventives (arbre, chemin, orbite), `xhigh` des habillages variés d'une même grille (timbres, coussins, bulles) : un tirage
  chacun.
- **Complexité `high`, toujours** (Voky, 2026-11-19 : « reste toujours dans high ») : c'est le réglage `complexity`, ce
  que le modèle prépare avant de rendre, imposé par le script comme l'effort. `medium` et `low` essayés le 2026-11-21 (feuille
  de neuf de l'accueil, effort `medium`, à la demande de Voky) : acceptés, mêmes jetons qu'en `high` (2 228 en sortie, 5 309 en
  tout) et même durée (37 à 40 s) ; un tirage chacun, des écarts pas plus grands qu'entre deux tirages en `high`. En effort
  `max` (feuille de Recrutez, 2026-11-23, même prompt) : `low` a peint neuf fois la même grille de cartes, `high` neuf idées
  (porte, coffre à talents, podium à lauriers, tapis roulant, livre) ; même prix. La complexité reste `high`.
  Le prix n'est pas connu de l'outil : lire `providerUsage` dans `job.json` et dire les jetons. Mesuré le
  2026-11-18 : 1 400 à 2 900 jetons de sortie par image, 40 s.
- L'API suit le prompt de plus près que Codex : « une phrase courte » doit se chiffrer (« dix mots au plus »),
  sinon elle recopie la liste qu'on lui donne pour comprendre.
- `TOOL_UNAVAILABLE` sur tous les appels : le compte Codex connecté n'offre pas `image_gen`. S'arrêter,
  appeler Voky. Il se reconnecte (`codex login`) et la génération reprend sans rien changer. Sur un
  seul prompt quand les autres passent (huit références jointes, deux fois, 2026-11-19) : ce prompt
  passe par l'API au même format.
- L'accueil d'ACME a coûté 12 images pour trois formats : 4 images à part, 3 décors,
  1 référence tablette, 4 essais remplacés.

## Les quatre prompts

Chaque prompt finit par le même bloc de style, écrit d'après le brief de Voky et la référence :

> Style: high quality 3D render in the exact style of the attached website mockup: kawaii, glossy
> and puffy soft-vinyl toy material, rounded inflated shapes, vibrant saturated colors, soft dreamy
> lighting with glossy highlights. No text, no letters, no watermark.

Chaque prompt qui montre un fantôme ajoute la phrase de la mascotte, qui redit ses traits et ses bras :

> Every ghost is our mascot: a small dark charcoal-grey ghost with a rounded blob body, two big round
> glossy black eyes with white highlights, a tiny smile and pink blush cheeks, and two very short
> stubby rounded arms like little nubs, with no elbow, no wrist and no fingers. Never long arms, never
> muscles, never anything human: the cuter, the better.

Sans elle, l'outil donne des bras longs et coudés, presque musclés (panneaux QA et Chargé
administratif, 2026-11-19 : « plus tu lui donnes des articulations, plus tu es en train de
l'humaniser »).

### 1. Une image à part (mascotte, icône, étoile, logo de carte)

- Décrire **un seul** sujet, sa pose, ses accessoires, son angle, « exactly like the … of the
  attached mockup ».
- Pour la mascotte, la phrase de la mascotte ci-dessus, avec « the mascot of the attached logo ».
- Finir par : « Background: fully transparent (PNG with alpha channel). No ground, no floor shadow,
  no scenery, no frame. Generous empty margin around the subject. Square image. »
- La transparence a été exacte à chaque essai. La vérifier quand même en posant l'image sur un
  fond coloré.

### 2. Le décor, tiré de la référence

Joindre la référence et demander une **retouche**, pas une création : c'est ce qui garde chaque
élément à sa place.

> Edit the attached image. Keep the background scene EXACTLY as it is, at exactly the same position
> and the same scale: [énumérer la scène : sky, clouds, tower with the </> screen, stars with faces…].
> Remove everything else and paint matching sky and puffy clouds in its place: [énumérer cadre de
> téléphone, barre d'état, barre de navigation, menu, titre, textes, boutons, cartes, pied, mascotte].
> The scene must fill the whole canvas from edge to edge. Same canvas size and same framing as the
> attached image.

- Un élément du décor collé à l'interface (les étincelles d'un titre) se nomme dans ce qu'on garde : rangé avec le titre dans ce qu'on retire, il part avec (2026-11-19).
- Un panneau de verre se retire en entier, « with its own glass background, its white frame and its shadow: nothing of them may remain, not even an empty frame » : sans cette phrase, l'outil a laissé les cadres vides (2026-11-19).
- Si la référence a un cadre d'appareil, rogner ensuite le décor sur l'écran (mêmes coordonnées que
  sur la référence).
- Demander au contraire un décor « recomposé pour le format » a échoué deux fois : la tour sortait
  trop grande et les étoiles ailleurs.

### 3. La version mobile ou tablette d'une page

Joindre la **capture du bureau fini** (pas la référence d'origine). Les mots de Voky :

> The attached image is a screenshot of our website page on a desktop screen (1920 x 1080).
> Generate the MOBILE version of this exact page, for a phone screen of 393 x 852 CSS pixels.
> It must be exactly the same page: same visual style, same background scene, same mascot, same
> logo, same colours, same icons, same French texts written exactly the same, same buttons, same
> cards, same footer. Do not lose any detail and do not invent any new content. Only the layout
> adapts to the screen.

- Tablette : « TABLET version … landscape tablet screen of 890 x 626 CSS pixels (aspect ratio about
  1.42 to 1) … Landscape image, 3:2 ».
- Ajouter « Show only the web page itself, full-bleed: no device frame, no browser window, no status
  bar » : une image sans cadre se mesure sans rognage.
- Codex recopie les textes français sans faute et tient toute la page dans un écran, donc en petit.
  C'est la référence : on la suit.

### 4. Une référence de départ, quand il n'y en a pas

Le prompt de Voky, logo joint : les six lignes du brief (format, style, univers, palette, formes et
matières, ambiance), puis ce que le site doit montrer et ses onglets. Lui montrer les images et le
laisser choisir avant de construire.

- Le brief se garde **mot pour mot** dans le README du design system du projet, section « Le brief de style » :
  c'est là que Claude Design et la session suivante le lisent. Une paraphrase perd ses mots.

- Chaque page a son décor et sa scène de mascotte ([SKILL.md](SKILL.md), « Ce que chaque page porte »). La
  référence d'une autre page se joint pour le style seulement, et le prompt le dit : « a new background scene
  that tells this page's subject, different from the attached image », puis la scène que jouent les fantômes.
- Demander le titre de la page sur un arc léger, avec son halo blanc : c'est ce que l'artboard copiera.
- Écran 1 : « This first screen only presents the page: the title, one sentence, the scene, and a button
  to another page or an invitation to scroll down. No row of cards: the items themselves come below,
  after scrolling. No pill that repeats the name of the active tab. »
- Tout prompt qui fait écrire l'outil : « Never write a number that counts the profiles, the projects or the
  products: the list will grow. » Sans cette phrase, il écrit « Cinq profils… ».

### 5. L'écran 2 d'une page

Une image au format par hauteur d'écran ([SKILL.md](SKILL.md), « Une page plus haute qu'un écran »),
Codex d'abord. Le contenu se répartit avant : ce que montre chaque image. Joindre l'écran 1, l'image
précédente, le logo, et ce qui porte le contenu.

> The first attached image is screen 1 of the page « … » of the ACME website, on a desktop screen
> 1920 x 1080. […] Generate the first image of screen 2 of this page: what the visitor sees after
> scrolling down once, on the same desktop screen 1920 x 1080. It is a desktop web page, not a poster
> and not a phone page: the same text size and the same density as screen 1, everything readable at
> once, every panel complete inside this image, nothing cut at its edges. […contenu, mot pour mot…]
> No navigation bar (it has scrolled away) and no footer. Background: continue the scene of screen 1
> […], never covering a panel; the top and bottom edges of the image show only sky and soft clouds.
> […] Wide image, 16:9.

- L'image suivante : « the second image of screen 2 […] after scrolling down once more », l'image
  précédente jointe, « the same panel size and the same columns as in the image above ».
- Essai du 2026-11-19 (accueil, Projets, Recrutez, Votre logiciel sur mesure) : densité de l'écran 1
  tenue du premier coup, bras courts tenus par la phrase de la mascotte.
- Ne pas demander d'emblée une image longue de l'écran 2 seul (2208 × 3728) : l'outil la compose
  comme une affiche, gros titre et panneaux coupés à chaque hauteur d'écran.
- Mobile et tablette : une image du format par écran (1024 × 1536, 1536 × 1024), l'image du bureau
  jointe, le contenu réparti avant.
- La scène d'une page se joue à plusieurs personnages : le prompt nomme chaque rôle (« one ghost needs
  help, another one, the studio's, brings the solution »), jamais un personnage seul.

### 6. La page entière

Une image 1920 × 3840 par page, par l'API, effort `medium` et complexité `medium` (`high` avant le 2026-12-07) ([SKILL.md](SKILL.md), « Une page plus haute
qu'un écran »).

#### La feuille de miniatures (2026-11-21, « 1b », neuf en grille)

Une image 1920 × 3840 par page du site (`generer-image-api.sh … 1920x3840 --page --destination=1920x3840`, effort `max` : la seule forme 1 pour 2 dans
les limites), neuf
pages en grille de 3 × 3 ; joints : la mascotte sans bras ([SKILL.md](SKILL.md), « Une mascotte kawaii »), et pour une page de
produits l'icône de chaque produit, dans l'ordre du prompt. Le prompt `feuille-<clé>.txt`, dans cet ordre :

1. La page et son histoire en une phrase.
2. La feuille :
   > ONE image showing NINE different proposals for the same web page, in three rows of three, each one a whole tall
   > page (twice as tall as wide), separated by thin straight pure white gutters that run from edge to edge of the image; the
   > nine have exactly the same size: three rows of the same height and three columns of the same width. Creativity comes
   > first: each proposal is a bold, surprising, original idea, a design of its own that owes nothing to any other page; the
   > nine are as different from each other as possible: a different idea organizing the page, a different arrangement of the
   > blocks, a different decor, and a different opening at the top (where the title, the sentence, the buttons and the main
   > scene stand).
3. L'écran 1 :
   > At the top of each proposal, only its main scene, on the sky and the clouds, with between one and five ghosts, the number
   > changing from one proposal to the next.
4. Le contenu, dans l'ordre du fichier de contenu, chaque texte entre « » avec ce que fait son bloc, jamais son nom interne :
   `the curved title « … »`, `the sentence « … »`, `the button « … »`, `a link to the page « … » that shows its scene`, `the
   team member « … »: « … »` ; sans « letter for letter » (l'orthographe de l'interface ne compte pas).
5. Le monde, en entier, jamais raccourci : c'est lui qui fait la couleur et la vie de la feuille. La couleur de l'interface
   (« The big title, every smaller title and every button, the active tab and the contact button included, are in our dark blue
   #0058e0, never violet: violet stays only in the shading of the clouds. The small labels and the whole decor take all the other
   vivid colours of the palette ») ; le brief de style mot pour mot (« The brief: a Hi-Fi website mockup, in a Kawaii style and a
   Kawaii world; a Vibrant palette; Rounded, Puffy and Glossy shapes and materials; a Playful, Sweet, Expressive, Dynamic, Cute
   and Lively mood ») ; la phrase de l'illustrateur et du décor (« The decor is very creative, surprising, rich and vibrant, as a
   talented illustrator would paint it, ANIMATED and full of life, not just decorated, as rich as a children's picture book: all
   around and between the blocks and down to the footer, little scenes where our ghosts live this page's subject (…) or rest, many
   things to look at, in a vibrant palette spread in balance over the whole image: red, orange, yellow, green, cyan, blue and
   magenta all appear, and no single family of hues (violet, lilac and pink included) covers most of the image; apart from the
   sky, violet stays in the light shading of the clouds », `PALETTE` de `refonte/montage/prompts_pages.py` depuis le 2026-11-25) ; la phrase de la mascotte et #6b625b (#564b44 avant le 2026-12-01) pour tous les fantômes ; ciel #a2e0f5 au plus foncé, nuages blancs
   nuancés de violet très clair (#e0d3f9, de #ebdff9 à #d0b8fa) ; chaque élément du décor porte au moins un fantôme qui fait
   quelque chose (le sujet de la page ou un repos) ; le sujet, rien hors de lui (sans liste de refus depuis le 2026-11-25) ; la barre sur toute la largeur, logo à un
   bout, bouton de contact à l'autre, ses onglets ; le pied à trois liens ; aucune marque ni jeu vidéo ; aucun nombre qui compte
   une liste ; chaque texte sur une plage calme où du vrai texte se pose ; les phrases des refus listées plus bas (« Historique :
   une page refaite depuis la capture ») sans leurs nombres ; le style, ambiance comprise (« Visual style: high quality 3D render,
   kawaii, playful, sweet, expressive, dynamic, cute and lively, glossy and puffy soft-vinyl 3D… »).
   Raccourci (« le monde, court », 2026-11-21) : feuille de l'accueil en bleu et turquoise seuls, décor presque vide, étiquettes
   bleues comme les titres (Voky : « je vois que du bleu et du turquoise, mais je vois pas d'autres couleurs vibrantes »).

- Ne s'écrit pas : [SKILL.md](SKILL.md), « Ce qu'un prompt n'écrit pas ». Le contenu entier passe avant la brièveté
  (environ 700 mots pour Projets, la plus longue).
- Coupe : `scripts/decouper-feuille.py <feuille.png> <dossier>` ; code 1 (cases décalées, gouttière absente) : `--egales`, cases
  regardées, ou la feuille se refait (défaut de mécanique). Elle se regarde rangée par rangée (`rangee-1.png` à `-3.png`, coupées
  aux gouttières), jamais en moitiés : la rangée du milieu y est tranchée (Voky, 2026-11-21 : « tu dois découper justement en 3 »).
  `feuille-numerotee.png` part à Voky aussitôt ; il choisit un numéro.

#### Une feuille par écran (2026-11-23, remplace la feuille de pages entières)

Six appels par page du site, la mascotte sans bras jointe (les icônes des produits aux seules images de l'écran 2) : écran 1,
`3840x2160 --feuille`, neuf écrans larges ; écran 2, quatre images seules à peu près carrées, `1920x1824 --ecran`
(`ecran2-seul-<clé>.txt`, lancé quatre fois) ; écran 3, `3840x2160 --feuille`.
Chaque prompt (`feuille-<clé>-ecran<n>.txt`) ne porte que son écran : l'histoire en une phrase, la mécanique (« NINE different
proposals for the TOP / the MIDDLE / the BOTTOM of this page […] shows only this part »), le contenu de cet écran, ses neuf idées
(« Proposal k: … »), et du monde ce qui lui sert (brief, bleu de l'interface, mascotte, ciel, style ; le décor pour le seul écran 3).
- Écran 2 : « Every element of this content appears exactly once: never a second list, a menu or a summary of it beside the
  blocks. The way this content is presented is a creative, surprising idea of its own in each proposal, with a decor that belongs
  to it; in each block, our ghost is busy doing what the block says » (Voky, 2026-11-25 : « les fantômes noirs, ils doivent être
  en train de réaliser leur travail. Et le décor doit être créatif »).
- Chaque feuille : le brief, puis « Everything is very creative, surprising, rich and vibrant, as a talented illustrator would
  paint it, ANIMATED and full of life […] in a vibrant palette of many colours […], not only blue ».
- Écran 3 : « two little scenes, each one standing alone on its own cloud, one near the left edge of the page and one near the
  right edge, far apart: a wide gap of open sky, at least a fifth of the page width, separates them », l'invitation au contact
  « standing between the two scenes », puis le pied.
- Écran 2 : aucune ligne « Proposal k » (2026-11-25) ; le même prompt part deux fois.
- La page en grand joint les trois miniatures choisies, dans l'ordre, puis la mascotte (`page-entiere-<clé>-trois-ecrans.txt`).
- Essai par Codex (2026-11-23, Recrutez, mêmes prompts plus « Work with extra high effort and high complexity » et le format,
  mascotte seule jointe) : trois feuilles en 107 à 134 s, coupées du premier coup, chaque miniature fidèle à son idée, des
  dispositions plus variées que l'API à l'écran 1 ; mais 1672 × 941 ou 1254 × 1254 px (miniature de 555 × 313 contre 1280 × 720),
  le cinquième profil sur toute la largeur neuf fois sur neuf, et une ligne inventée (« ACME « Recrutez nos profils » »)
  au-dessus de l'invitation de l'écran 3. Trois places sur seize par page du site, aucun jeton d'API.
  Verdict de Voky (2026-11-25) : l'API partout pour les feuilles et les pages (« quand il y a trop d'informations, comme dans
  l'écran numéro 2, ça fait vraiment de la merde […] pour l'écran numéro 3, c'est encore pire ») ; Codex garde les éléments isolés.

#### La feuille à idées (2026-11-23, feuille de pages entières : historique)

Même feuille, même taille, mêmes joints ; le point 2 nomme une idée par miniature, tirée des trois listes de neuf validées par Voky
([SKILL.md](SKILL.md), « Neuf idées par écran ») : « Proposal k (counting left to right, then top to bottom): at the top, <idée k de
l'écran 1> ; below, <idée k de l'écran 2> ; around and between the blocks, <idée k du décor>. » Le reste du prompt ne change pas
(contenu, monde) ; le monde dit aussi la lueur blanche autour de chaque élément à personnage et de chaque élément du décor, et, pour
une série qui peut grandir, deux par ligne, le dernier seul sur sa ligne de la largeur d'une colonne.

#### La page depuis sa miniature (2026-11-21, « 1a », « 3a »)

Une image 1920 × 3840 (`--page`, effort `max`), depuis la seule miniature que Voky a choisie, le prompt
`page-entiere-<clé>-neuve-7.txt` ; joints : la
miniature en premier, puis la mascotte sans bras (et les icônes). Le prompt :

1. > The first attached image is a small proposal of this page: paint it again as the whole page, at full size, with the
   > same layout, the same blocks at the same places, the same scenes and the same ghosts at the top, where the main scene
   > stays alone on the sky and the clouds; below the top, around the blocks, a richer decor of little scenes where our ghosts
   > live the page's subject or rest (« 6a »); everything
   > repainted crisp and sharp, every ghost in the mascot's soft warm charcoal (#6b625b), the titles and buttons in our dark
   > blue (#0058e0).
   > The first attached image is only a small rough draft: keep its layout, its ideas, its blocks and its scenes, but correct
   > every mistake it has: every text exactly as written in this prompt, every ghost exactly like the attached mascot with two
   > arms at most, every colour as this prompt says. Wherever the draft and this prompt differ, this prompt wins: the result is
   > flawless. The draft may not have the proportions of this page: that is normal; paint the whole page in its own tall
   > format, twice as tall as wide. (Voky, 2026-11-21 : « le résultat en grand doit être sans faute et doit corriger toutes les
   > erreurs du résultat de miniature » ; 2026-11-23 : « la miniature, c'est normal qu'elle soit pas de la bonne format. Et nous,
   > on veut un grand format » ; l'IA ne corrige que contre ce que le prompt lui donne.)
2. Le contenu et le monde, comme la feuille (points 4 et 5).

- Sans « below the top », le décor enrichi monte dans l'écran 1 : quatre petites scènes autour de la principale (page de
  l'accueil, 2026-11-21), contre « L'écran 1, la scène seule ».
- Contrôle : page et miniature côte à côte à la même taille, regardées ; une page qui ne suit pas se régénère depuis sa
  miniature (`-2`, `-3`), prompt inchangé.

#### Historique : une page refaite, mise en page inventée (2026-11-20, « 9a », lot 1 bis)

Seul joint le logo, un prompt de 1 700 à 2 100 mots, le même pour les quatre appels d'une rafale, qui donnait chaque texte avec
son rôle (« the door », « the panel », « the band ») et une phrase de mise en page (« a method in steps becomes a path or a
process with arrows », « panels that all have EXACTLY the same size », « at most five ghosts », « folds into one column »).
32 pages refusées, toutes pareilles : appels qui ne se voient pas, nom interne peint, exemple devenu consigne, nombre devenu
quantité ([SKILL.md](SKILL.md), « Ce qu'un prompt n'écrit pas »). Remplacée par la feuille de miniatures.

#### Une page qui part de ses écrans validés

Joindre les écrans validés, dans l'ordre, puis le logo.

> […] Generate this WHOLE PAGE as ONE tall image of 1920 x 3840: screen 1 on the top 1080 pixels,
> screen 2 on the next 2160 pixels, and at the bottom about 600 pixels of background only, without any
> panel or text, ready for content added later. Screen 1 stays exactly as it is, its background
> included. From screen 2 down, the attached images give the CONTENT ONLY […], every word letter for
> letter. Their backgrounds are throwaway drafts: do not copy them. Below screen 1, invent a
> brand-new background that continues the world of screen 1 in one single piece, without any seam:
> very creative, surprising, rich and vibrant, as a talented illustrator would paint it, telling our
> story (a joyful workshop in the sky where we build custom software). The page must be ANIMATED,
> full of life, not just decorated: scenes as rich as a children's picture book, all invented by you.
> Every scene and every object tells THIS page's subject ([le sujet en une phrase]): our ghosts either
> live this subject or rest, as you imagine it. Nothing unrelated to it. In screen 1, at most five ghosts; below screen 1, at most ten characters in the
> background (ghosts and animals), the content illustrations not counted: the content has its own. The
> sky is a light turquoise blue, #a2e0f5 at its darkest (never darker), over most of the page; the
> clouds are white with very light violet shading (#e0d3f9, from #ebdff9 to #d0b8fa), never the same
> tone as the sky; vivid, saturated colours only on the decor elements. Below screen 1, each group of the
> decor (a scene, a lone character, an object, a lone tree) stays big and stands at least 384 pixels
> (20% of the page width) away from any other group, with open sky between them; a group that has no
> room is left out, never made smaller. Never repeat an element of
> screen 1. New ideas only, each one used ONCE in the whole page […]. Each group of the decor is a
> different idea that makes the visitor think of something else: each kind of group appears once in
> the whole page (one company building at most, one meeting around a table at most), and no two groups
> do the same thing. Below screen 2, do not be
> afraid of space without text: fill it with a calm, delightful scene that makes the visitor smile,
> as rich as the rest. At the very bottom, a minimal creative footer that is part of the scene: only
> the three links « Mentions légales », « Confidentialité », « Cookies », small, discreet and
> readable, nothing else. The navigation bar at the very top spans the WHOLE width of the page, centred, with
> the same small margin on the left and on the right (from x 104 to x 1816 on 1920): the logo at its
> left end, the contact button at its right end.

- **Les écrans joints, réduits à leur contenu** (2026-11-19, nuit, 16 appels) : des écrans 2 validés portaient encore le
  décor de l'écran 1 (grue, atelier, montgolfières, puzzle), que l'outil a recopié malgré « throwaway drafts ». Les
  joindre avec titres et panneaux seuls sur un ciel uni, et l'écran 1 au ciel déjà teinté vers #a2e0f5 (grandes plages
  bleues seulement, anneaux, boutons et nuages gardés) : l'outil garde le ciel de l'écran joint. Lister le contenu à
  garder dans l'ordre, sinon une carte peut disparaître.
- **Ce que la génération ne tient pas** (même essai) : les 384 px entre groupes, tenus par 1 page sur 16 même dits en
  motif (« une bande, un groupe ou deux contre les bords »), et le ciel sous la limite, par aucune. Voky (« 1a ») : ces
  deux règles se tiennent au montage, sur les calques du décor, pas en régénérant. Le contrôle du ciel compte aussi le
  bleu : un haut d'écran resté bleu vif échappe à une mesure qui ne regarde que le turquoise.
- Sans « throwaway drafts », l'outil garde le décor de chaque écran joint à sa place : la grue et
  l'atelier sont revenus trois fois sur Votre logiciel sur mesure (2026-11-19). Voky : « il faut que
  la création par API, elle soit super créative de ouf. Pas du copier-coller. »
- Un écran 2 qui tient en une hauteur d'écran (accueil) garde la même toile : le reste est une scène.
- Une page entière aimée qui n'a pas son pied : une retouche ajoute le pied en bas, tout le reste gardé (« Change only the very bottom of the image »).
- Les points suivants sont des retouches de page, faites le 2026-11-19 ; depuis ce soir-là, une page ne se
  retouche plus en chaîne (SKILL.md, « Les règles de Voky ») : elle se régénère à neuf, et ces leçons ne valent plus
  que pour une page encore jamais retouchée.
- Sans la phrase du sujet, l'outil remplit la page de loisirs sans rapport : train, anniversaire, rendez-vous amoureux, peintre (Votre logiciel sur mesure), montgolfière, moulin, château (Projets), île de cristal (accueil). Voky, 2026-11-19 : « animé, mais il y a un contexte ». Une page entière déjà montée se corrige par une retouche qui remplace ces seules scènes et garde tout le reste à sa place : le montage reste valable.
- Votre logiciel sur mesure avait 15 personnages dans l'écran 2 (2026-11-19, Voky : « trop bordélique ») : une retouche qui nomme ce qu'elle retire (« keep only two ghosts in the dome », « remove the little shop ») en a ôté une partie, une seconde a fini ; l'outil a aussi allégé le bas de l'écran 1. Recompter après chaque retouche.
- Un ciel trop bleu ou des groupes trop proches : une seule retouche fait les deux, mise en page gardée (2026-11-19, quatre pages : textes à 3 px au plus, aucun nouveau relevé). Le ciel : « the sky becomes a clear soft blue… keep each element with exactly its current vivid colours », les nuages nommés à part (point suivant). Les groupes : chacun nommé avec sa nouvelle place (« the hammock against the left edge, the celebration in the centre, the fountain against the right edge, with a wide band of open pale sky between them »). L'outil les rapetisse alors, ce que Voky refuse : écrire « every group that stays keeps EXACTLY its current size » et nommer les groupes à retirer.
- Le ciel se retouche seul, jamais « the sky and the clouds » ensemble : l'outil fond alors les nuages dans le ton du
  ciel et leur retire leurs nuances bleues et violettes (2026-11-19, Voky : « j'ai pas envie que les nuages soient
  en accord avec le ciel »). Nommer les nuages à part : « white with very light violet shading (#e0d3f9) ».
- La barre de navigation se redessine mal (un onglet a disparu une fois) : le montage pose la nôtre.
- Essai du 2026-11-19 avec « throwaway drafts » : plus aucune répétition ; sous l'écran 1, un décor inventé (île flottante et cascade, montgolfière, dirigeable, socle lumineux), 2 700 jetons de sortie par page.
- Historique : une page refaite depuis la capture de son interface (2026-11-20, accueil, Votre logiciel sur mesure, Projets ; méthode
  remplacée le même jour par la mise en page inventée, « 9a », l'image jointe figeait chaque bloc) : 48 pages
  pour six gardées, en huit rafales de six, parce que le premier prompt ne portait pas ces phrases, venues des refus. Les
  écrire dès la première rafale :
  - la couleur de la mascotte (#564b44 à l'époque, #6b625b depuis le 2026-12-01) pour TOUS les fantômes, décor, portes et illustrations compris : 5 propositions
    sur 6 trop claires sans elle, 1 sur 6 avec ;
  - « below screen 1, most groups are little scenes where our ghosts live the page's subject or rest; an object alone
    is not enough » : sans elle, un seul fantôme dans le décor de l'écran 2 ;
  - « every rounded box shows at least one of our ghosts », bandeau compris : sinon une illustration d'objets seuls ;
  - « no logo or symbol of another brand or of a video game ; our ghost logo is always the dark mascot of the attached
    logo, never a white ghost silhouette » : losange des Sims, logo de Snapchat sinon ;
  - le sujet de chaque illustration de produit, dans les mots de son texte (« en chantier, sans révéler le sujet »
    pour un produit en préparation) : sinon l'outil dit ce que fait le produit ;
  - « no other ghost and no animal anywhere in the top 1080 pixels » et la place du titre de l'écran 2 ;
  - chaque texte de l'écran 1 écrit mot pour mot (« logicial », « rejojgnons » sinon ; le montage pose le vrai).
  Restés non tenus en trois rafales : un château dans l'illustration d'un livre, un sixième fantôme dans la scène.

## Après la génération

1. Regarder l'image (posée sur un fond coloré si elle est détourée).
2. La ranger selon « Le rangement » de [SKILL.md](SKILL.md) : original, WebP
   (`ffmpeg -i generated.png -c:v libwebp -quality 90 x.webp`, 600 à 1000 px de large pour une image
   à part), ligne du README.
3. La déposer sur le canevas et noter son identifiant dans l'état du projet.
4. Une image remplacée : la supprimer du canevas, de l'état et du dépôt, avec son prompt.
