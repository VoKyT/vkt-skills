---
name: composer-le-fond
description: Composer le fond d'une page générée couche par couche au lieu de le repeindre sous un masque : ciel en couleur CSS, objets répétés semés, colline en kit de trois morceaux (Nano Banana 3), puis décor, titre et interface par-dessus. Use when une page de maquette-par-reference doit perdre son fond peint (éléments isolés, interface en HTML), quand la bande du sol d'une page est à faire ou à refaire (colline, nuages au sol), ou quand le ciel visible d'une page composée sort de 20 à 30 %.
---

# Composer le fond

Décision de Voky (2026-12-08, PROMPT-20261208-001 de kumo) : le repeint sous masque (`repeindre-le-fond`, gardé en secours)
rendait des trous transparents au-delà de ~40 % de trous (84 % refusés dans les cinq efforts) et des traces de l'interface peinte.
Le fond se compose de couches que nous posons nous-mêmes.

```
 de l'arrière vers l'avant (Voky, 2026-12-11 : « l'ultime c'est la colline, mais juste après c'est l'arbre. Et ensuite là c'est les
 buissons, les fleurs, etc. Et après c'est les personnages et l'interface »)
 0 ciel           couleur CSS (--ciel), aucune image
 1 nuages         trois formes, moitié haute, jamais derrière un bloc, derrière l'en-tête permis (skill repeter-en-trois-formes)
 2 soleil         grand objet du fond, commun aux applications, hors des objets de la page
 3 colline        kit en trois morceaux (Nano Banana 3, comme tout grand objet pleine largeur : ses raccords sont propres), pleine
                  largeur ; avant le 2026-12-10, une bande redessinée par l'API (ci-dessous)
 4 plantes        au loin, sur la crête : buissons, puis fleurs devant eux, à leur hauteur × « loin » (ci-dessous)
 5 personnages    éléments isolés (isoler-par-redessin), animés (animer-en-gif), au centre de l'espace vide
 6 interface      HTML ; titre en vrai texte
```
Colline et plantes sont deux images (kumo, `bande-sol.py` : `bande.webp`, `plantes.webp`). Le fond (couches 1 à 4) passe derrière
tout, sans la règle des 5 % ; soleil 1 m (Voky, 2026-12-11 : « le soleil, tu peux le mettre à 1 mètre, c'est suffisant »). Pas de
grand arbre qui ne sert pas l'application (Voky, 2026-12-11 : « enlève l'arbre stp il est inutile par rapport à notre application »).
**Un élément de moins de 5 m tient entier dans l'écran ; de 5 m et plus, il peut dépasser sur le côté ou en haut** (Voky, 2026-12-11 :
« à partir d'un certain nombre de mètres […] minimum 5 mètres, il peut dépasser l'écran. Mais inférieur à 5 mètres, il reste dans
l'écran ») : soleil, nuages, plantes compris. Kumo : `boites.dans_ecran()` lève une erreur sinon.

**Les personnages se posent au centre de l'espace vide** (Voky, 2026-12-11 : « faut mettre toujours les persos au centre de l'espace
vide ») : l'espace vide est la bande du sol libre de blocs, du bord du bloc voisin au bord de l'écran (kumo : du titre au bord
droit, `boites.decor()`), jamais décalés vers un côté.

**Les plantes sont au loin** (Voky, 2026-12-11 : « des buissons au loin […] ils vont être petits, donc faut les mettre au fond ») :
- posées sur la crête de la colline, à leur hauteur réelle × `loin` (0,45 dans `proportions.json` de kumo, choix du maître), puis
  × 1,5 pour les fleurs (« augmente la taille des fleurs stp de 50% ») et × 1,25 pour les buissons (× 1,5 demandé, mais seuls trois
  tenaient visibles au fond : choix soumis à Voky) ;
- **douze fleurs uniques chibi, toutes d'espèces différentes, chacune une fois, et quatre buissons différents** (« je veux 12 fleurs
  uniques stp, et un quatrième type de buisson ») ; une fleur sur une tige, une ou deux feuilles : les touffes ont été essayées puis
  refusées (« je préfère les fleurs en version sans touffe ») ;
- **une distance entre deux plantes de même sorte** (20 px au bureau, « ne les colles pas entre eux ») ; quand la place manque (petit
  format), **les buissons peuvent se toucher en massif** (deux par côté, le second au bord derrière le premier), **les fleurs jamais** :
  étalées d'abord, puis rangées serrées à 4 px au moins l'une de l'autre et des buissons, le côté le moins garni d'abord, toutes posées (Voky, 2026-12-13 : « tu peux coller les
  buissons, je t'autorise, mais ne colle pas les fleurs s'il te plaît » ; « dans la version mobile, je veux voir les 4 buissons […]
  les 12 fleurs ») ;
- **les buissons au fond**, sur la crête, **répartis de chaque côté des personnages à écarts égaux** (bord, buisson, écart, buisson,
  écart, personnages : deux à gauche, deux à droite), l'écart **mesuré sur les dessins** (pas sur les images, marges transparentes
  comprises : 110 à 145 px à l'œil, juge) et le même du duo au premier buisson et entre buissons, des deux côtés ; le reste va au bord (Voky, 2026-12-13 : « t'en as mis 4 à gauche et il n'y a rien à droite […] 2 à gauche et 2 à droite
  Encore une fois, sans qu'ils touchent les personnages ») ; **les fleurs devant, dans l'herbe**, le pied sous celui des buissons,
  hors d'eux, chacune à la place la plus loin des fleurs, des buissons, des personnages et du bas de l'écran (loin des seules fleurs,
  elles se rangeaient en frise : juge) (« les fleurs, ils doivent être sur l'herbe et ils doivent pas être au fond.
  C'est les buissons qui doivent être au fond ») ;
- **chaque plante visible et entière** (Voky, 2026-12-11 : « je veux que chaque buisson soit visible stp, et les fleurs aussi ») : 95 %
  hors des personnages et des blocs (élargis de 8 px), entière dans l'écran, aucune fleur sur un buisson ;
- **dessinées par OpenAI, jamais par Nano Banana 3** (Voky, 2026-12-11 : « nanobanana ne rend pas ça chibi avec des contours noirs de
  merde […] les couleurs ne sont pas vives […] elles sont tristes ») : une planche de 4 × 4 en 1024 × 704 (`generer-image-api.sh
  --genre=decor --transparent`), un buisson et une fleur OpenAI d'avant joints pour le style, le prompt exige un contour noir très
  épais et des couleurs vives et saturées (kumo : `maquette/prompts-images/fleurs-buisson-openai.txt`, 2 223 jetons, environ
  0,04 $ estimés) ; chaque plante se coupe par composantes connexes dans sa case.

**La lueur blanche (outer glow), selon le projet.** kumo (Voky, 2026-12-11 : « Les outer glow blancs, c'est que pour les
personnages et les éléments de l'application ») : le fond (ciel, nuages, colline, plantes, grand soleil) n'en a jamais ; les boutons et
capsules de l'interface non plus (Voky, 2026-12-11 : « lorsqu'ils sont compris dans des zones qui appartiennent à l'interface […] il
n'y a pas besoin d'outer glow blanc ») ; le halo blanc reste aux textes et aux personnages. ACME et tout nouveau projet : lueur
autour des boutons et de l'interface (Voky, 2026-12-21 : « Moi, j'aime bien quand il y a des lueurs. Et au pire, je te dirai si je n'ai
plus envie » ; `maquette-par-reference`, qui porte aussi les règles de décor d'ACME).

## Les étapes

1. **Ciel** : une couleur, mesurée sur la référence et jamais plus foncée que #a2e0f5 (`maquette-par-reference`, « Un ciel
   turquoise clair »), dans `:root` du CSS du montage (kumo : `--ciel: #75eafe`). *Fini : la variable existe, l'artboard la
   pose en fond.*
2. **Colline** : un kit en trois morceaux (embout gauche, boucle, embout droit), prompt
   `<projet>/maquette/prompts-images/kit-colline.txt` (le modèle : `etirer-en-tranches`, « Le prompt du kit ») ;
   `python3 ${CLAUDE_SKILL_DIR}/../maquette-par-reference/scripts/generer-nb3.py <prompt> <kit.png> <format> <classe> --genre=colline
   --destination=<zone de la colline, px CSS> [image de style]`, fond transparent. *Fini : regardé sur orange, trois morceaux,
   coupes droites.*
3. **Trancher** : `etirer-en-tranches/scripts/trancher.py <kit.png> <sortie/> --ajuster` (étape 3 de ce skill). *Fini : code 0,
   joints zoomés ×4.*
4. **Regarder** : la colline sur orange, puis composée (ciel, colline, éléments posés) avec chaque appui zoomé ×2. *Fini : aucune
   tache, aucun contour rompu ; chaque élément pose sur le sol.*
5. **Composer** la page dans l'ordre des couches ; la colline en bas, pleine largeur. Les nuages : `repeter-en-trois-formes`.
   *Fini : capture de l'artboard, ciel visible de 20 à 30 % (`mesurer-ciel.py`).*

## Ancienne voie : la bande redessinée par OpenAI

Avant le 2026-12-10 ; le vérificateur refuse aujourd'hui la colline chez OpenAI. Gardée pour relire les pages déjà composées, à ne pas lancer.

2. **Effacer** : `bande.py effacer` avec chaque élément posé dans la bande (son image et sa boîte : la pose du montage) et
   l'interface peinte qui y descend (masque blanc, élargi de son halo, 16 px). Chaque contour est élargi de 16 px et les fentes de
   moins de 32 px entre éléments se ferment : le ciel entre deux ours côte à côte fixait la ligne du sol 70 px trop bas.
   *Fini : posé en magenta sur la page (planche), aucun personnage, objet, panneau ni halo hors du magenta.*
3. **Choisir y0** : 16 à 32 px au-dessus du plus haut point du sol hors des effacés (première rangée qui n'est ni ciel ni
   effacée) ; la rangée y0 est du ciel. *Fini : la rangée y0 ne porte que du ciel ou de l'effacé.*
4. **Préparer** : `bande.py preparer` au format 1920 × 640 (3:1, le plus allongé que l'API accepte, « L'essai du format »).
   Les effacés se remplissent depuis leur entour (`harmonique` de `repeindre-le-fond`), appuyés sur le ciel en haut et sur le
   sol du bas de la page en bas ; sous la dernière poche de ciel, l'effacé devient sol plein. Le haut de la toile prend le ciel
   qui touche la bande. Imprime et écrit `<toile>.json` : `hauteur` (rangées de la bande dans la toile), `sol` (ligne du sol),
   `ciel`. *Fini : toile regardée, aucun trou, aucun magenta, aucun objet.*
5. **Redessiner** par l'API : `generer-image-api.sh <prompt> <dossier neuf> 1920x640 --transparent <toile>`,
   effort medium et complexité basse (la norme ; en bas, des restes flous) ; le prompt ci-dessous. Environ 15 s et 1 860 jetons par appel : deux appels en parallèle,
   le meilleur gardé. *Fini : `generated.png` en 1920 × 640.*
6. **Extraire** : `bande.py extraire <generated.png> <hauteur> <bande.webp> --sol <sol> --ciel <ciel>` : le ciel retiré, la largeur
   de la page. Code 1 si la rangée du haut porte du sol (colline coupée) ou s'il reste du transparent sous la ligne du sol (trou) :
   un nouvel appel. *Fini : code 0.*
### Le prompt de la bande

Un repeint fidèle d'une image jointe : complexité basse, prompt réduit au sol et au style (`maquette-par-reference`, « Une page
refaite part de deux feuilles »), aucune couleur en hexadécimal, aucun objet nommé (un objet nommé revient). Kumo,
`maquette/prompts-images/bande-calendrier.txt` :

```
Repaint the attached image faithfully: the grassy ground at the bottom of a kawaii storybook page, <le sol : a light green hill
with round green bushes and small colorful flowers>, thick black outlines, flat bright colors, the same style and the same details
as the image. The blurry patches are places where things were removed: paint there only the same <grass, bushes and flowers>,
continuing what surrounds them, as the hill looks when nobody stands on it. Only <grass, bushes and flowers>, nothing else. The
ground fills the whole width and reaches the bottom edge, fully opaque. Above the ground the background is fully transparent:
plain empty space, nothing drawn above the hill. Same framing and same size.
```

## L'essai du format (2026-12-08, `gpt-image-2.6-sunburst`)

| Taille | Rapport | Verdict de l'API | Jetons |
|---|---|---|---|
| 1920 × 240 (bande du calendrier) | 8:1 | refusée : « Invalid size […] The maximum supported aspect ratio is 3:1 » | 0 |
| 1920 × 384 | 5:1 | refusée, même message | 0 |
| 1920 × 400 (bande des apps) | 4,8:1 | refusée, même message | 0 |
| 1920 × 640 | 3:1 | acceptée : effort bas 1 628 jetons (273 en sortie), medium 1 867 (512) | voir colonne |

Le plus allongé accepté : 3:1 (1920 × 640). 1920 × 960 n'a pas été essayé : moins allongé qu'un format accepté. Le lanceur
classe ce refus en `moderation` : c'est une taille refusée, pas une modération.

## Mesures (kumo, 2026-12-08)

| Page | y0 | Bande | Effacé | Ligne du sol | Appels gardés |
|---|---|---|---|---|---|
| Notre calendrier mimi | 832 | 1920 × 256 | 73 % | 164 | 6 appels, 10 724 jetons ; gardé : medium |
| Nos apps secrètes | 672 | 1920 × 416 | 86 % | 222 | 9 appels, 15 784 jetons ; gardé : medium |

## Ce qui a échoué (ne pas refaire)

| Essai | Défaut |
|---|---|
| Fond repeint par l'API sous masque | trous transparents ou noirs au-delà de ~40 % de trous ; traces de l'interface peinte |
| Effort bas sur une bande à 73 et 86 % effacés | restes flous : marguerite floue, objet brun sur un buisson, bulle translucide, taches noires aux jonctions |
| Effacés remplis sans appui en haut ni en bas | le vert de la colline tiré jusqu'au ciel sous un panneau ; le ciel tiré jusqu'au bas sous les ours, où l'API creusait une vallée de 66 px |
| Sol plein de l'entrée commencé à la ligne du contrôle | aucune tolérance : chaque creux de 1 à 15 px entre deux bosses passait en trou ; le sol plein commence à la dernière poche de ciel, le contrôle 16 px plus bas (`MARGE_SOL`, mesuré) |

## Les commandes

Scripts par leur chemin entier (`${CLAUDE_SKILL_DIR}/scripts/bande.py`), lancés par
`uv run -q --with Pillow --with numpy --with scipy python` ; inscrits au registre des pics (`reference/memoire.md`).

| Geste | Commande |
|---|---|
| Masque des effacés | `bande.py effacer <LxH> <effacer.png> [--element <image> <left,top,width,height>]… [--masque <png>]… [--elargir 16]` |
| Toile pour l'API | `bande.py preparer <page.png> <y0> <effacer.png> 1920x640 <toile.png> [--ciel #hex]` |
| Bande extraite et jugée | `bande.py extraire <generated.png> <hauteur> <bande.webp> --sol <sol> --ciel <#hex> [--largeur 1920]` |
| Tester | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -q -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |
