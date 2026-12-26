---
name: ecran2-en-quatre-ecrans
description: Monter l'écran 2 d'une page de profil ACME en quatre écrans de 1 080 px illustrés (mesure des places, 24 illustrations, exemple de livrable, décor isolé, WebP animés, vérifications, canevas), d'un bout à l'autre, en appelant les skills de chaque étape. Use when un profil de la refonte (acme-site, refonte/montage) passe à l'écran 2 en quatre écrans, quand une session de nuit fait les profils sans Voky, ou quand un profil déjà passé se refait.
---

# L'écran 2 en quatre écrans

Prouvé sur le Product Manager (PM), validé par Voky le 2026-12-12 (`PROMPT-20261211-001`, merge `e59eb94`). Un profil = un passage
complet des 12 étapes. Spec : `docs/superpowers/specs/2026-12-12-ecran2-quatre-ecrans-profils-design.md`.

**Avant tout** : les outils (`refonte/`) sont dans la copie de travail `acme-site-code-site` tant que la refonte n'est pas dans
`main` ; `CLAUDE.md` du dépôt ; `cd refonte/montage` ; tests par
`uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider`.

**Qui fait quoi.** Seul : un commit par étape. En agent d'une session maître (la nuit) : pas de commit, pas de `etat.json`, pas de
canevas ; ni `test_*.py` ni `fixtures/` touchés ; le maître rapporte le diff, lance l'agent du thème (étape 10), dépose, publie
(skill `maquette-sync`, canevas `canevas_directions` d'`etat.json`) et écrit l'onglet, un profil après l'autre. `paillasse/` n'est pas
suivie, donc absente d'un worktree : travail dans `paillasse/ecran2-<slug>/` du worktree, modèles du PM lus en chemin absolu
(`~/projects/acme-site/paillasse/…`), dossiers copiés par le maître avant de retirer le worktree.

## La page, identique pour les six profils
- 4 écrans, 8 parties, dans cet ordre (`ecran2_parties.DISPOSITION`) : 1 quand, missions · 2 exemple (gauche) | prix (droite) ·
  3 arrivée, cadre · 4 comparatif, questions. Activé par `ecrans2_fond` dans `profils/<slug>.py` (y des 4 tranches du ciel).
- L'habit vient de la table du profil : titres en plaque (genre), pastilles (`pastilles.py` : mesurées, sinon claires reprises du
  profil et vive tirée de sa couleur), puces, flèches, comparatif. Jamais une couleur du PM chez un autre profil.
- Le prix se pose sur le trophée sans fond commun aux six (`TROPHEE`) ; l'image de l'exemple dans une carte de verre.
- Tailles de texte d'usage (48, 24, 16, 13, 10 ; prix 96). Un écran trop haut perd du blanc, jamais une taille.

## Les étapes
1. **Fiche de contexte** du profil (skill `fouiller-le-contexte`) dans `paillasse/ecran2-<slug>/contexte.md` : métier, ce que raconte
   chaque partie, le sens de chaque objet ; sources : `refonte/contenu/profils.md` § du profil, ses clés « Schéma, <titre> » (scènes déjà
   écrites par case). *Fini : fiche écrite avec ses sources.*
2. **Page sans images et places** : `ecran2-places.py <slug>` monte la page sans images aux places du PM (`compose-profil.py --mesure`),
   FR et EN, la mesure (`mesure-places.mjs`) et écrit `ecran2-places/<slug>.json` (une image au-dessus de son texte grandit du plus petit
   blanc des deux langues). *Fini : fichier écrit ; un écran > 1 080 px arrête le script en le nommant : réduire le blanc, jamais une
   taille ; encore trop haut, arrêt dit au rapport.*
3. **Scènes** : pour chaque place, le champ `scene` écrit à la main dans `ecran2-places/<slug>.json` (`ecran2-places.py` le garde
   quand il remesure), une phrase en français tirée de la fiche, du « Schéma » de la partie et du texte de sa carte (`texte`) ;
   `sans_fantome` : objets seuls. *Fini : 24 scènes, chacune une action du métier, jamais deux fois la même idée.*
4. **Prompts** : `prompts-ecran2.py <slug> <sources>` (un `<sources>/<nom>/prompt.txt` par place, `lancer.tsv` : nom, prompt, taille
   d'appel, mascotte jointe, place ; le foulard à la couleur du profil ; skill `maquette-par-reference`, § Ce qu'un prompt n'écrit pas). *Fini : aucun mot de lieu, aucun nombre hors du rapport de forme,
   aucun texte peint demandé.*
5. **24 illustrations** : `lancer-ecran2.sh <slug> <sources>` (s'il réclame `--codex-impossible=<raison>`, le passer : sans effet au lanceur ; lit `lancer.tsv` ; `--genre=objet-neuf`,
   taille d'appel `a_generer`, `--destination` = `place_px`, mascotte sans bras jointe si la place a un fantôme), effort medium ; modèles du PM :
   `refonte/prompts-images/profil-product-manager-e2-*.txt` ; corps des fantômes ramené à 100 (`fantomes.py --foncer`).
   *Fini : chaque image regardée ; ratée : un cran d'effort de plus, une fois, avec `--essai-rate` ; encore ratée : la place garde
   l'image la moins mauvaise, nommée au rapport (le profil continue).*
6. **Exemple de livrable, écrit en code** (Voky, 2026-12-12, « 2a » : « un exemple de livrable animé », sans décor ni personnage,
   « dans un cadre ») : `refonte/montage/exemples/<slug avec _>.py` (`html(langue, w, h)`), une interface en HTML et CSS animés (boucle
   de 14 s, état final immobile en mouvement réduit) dans la fenêtre commune `exemple_code.fenetre()`, préfixe de classes propre au
   profil, jamais de `<section>` (la page la met en `position:absolute`). Modèles : `qa_engineer.py` et les cinq autres. Contenu : clés
   « Exemple » et « Exemple, contenu » ; les données de détail (clients, montants, dates) s'inventent, bornées par
   `exemple_code.FICTIF` (le contrôle 7 ne les lit pas). Captures : `capture-exemple.mjs` (état final et une image par pas).
   Un profil sans ce fichier garde l'image générée de l'ancienne méthode (modèles `refonte/prompts-images/modeles-ecran2/`).
   *Fini : FR et EN regardés de ma main, état final et boucle ; rien de coupé, chiffre ou texte à plus de 6 px d'un trait
   (contrôle 11 : un chiffre dans un cercle de 24 px le touchait).*
7. **Import** : `importe-ecran2.py <slug> <sources>` (saute le trophée commun) (`<sources>/<nom>/generated.png` et `prompt.txt`). *Fini : test, chaque place a son image.*
8. **Décor et ciel de l'ancienne page** : sources `references/profil-<slug>_ecran2-1.png` à `-4.png` ; à isoler : les traits (signes)
   de chacun des 8 titres (hauteur 62 px) et 2 objets en bas de l'écran 4 (150 à 180 px), objets ≤ 96 px ailleurs ; jamais un
   personnage ni un panneau. Chacun redessiné seul (skill `isoler-par-redessin`, API en effort medium),
   importé par `importe-decor-e2.py <slug> <sources>`, posé par `ecrans2_decor` (forme : celle du PM). Le ciel : `fond-ecrans2.py <slug>`
   propose les 4 y de `ecrans2_fond` (tranches coupées sous une ligne de nuages, le moins de décor hors du ciel). Code 3 (du décor
   reste dans les tranches : TPO, chargé administratif, marketing manager, mesuré le 2026-12-12) : la meilleure proposition est prise, le
   profil continue, et le rapport du matin montre ses 4 tranches à Voky. *Fini : sur orange sans voisin ni liseré ; posé sans
   toucher carte ni texte.*
9. **Page complète** FR et EN. *Fini : suite verte ; écran 1, écran du bas, mobile et autres profils inchangés (empreintes).*
10. **Thème** : un agent neuf (`sonnet`, effort `medium`) suit `verifier-montage/theme-de-la-page.md` (14 points) sur les captures des 4 écrans.
    *Fini : 14 points conformes.*
11. **Animations** (skill `animer-en-gif`) : les places au champ `anime` vrai du fichier de places, 8 images de 400 ms par Nano Banana 3.
    Arborescence : `<anim>/<nom>/prompt.txt`, `contexte.md`, `original-source.png` (l'image fixe), `planche.png`, `sortie/element.webp`.
    Modèles du PM : `refonte/prompts-images/profil-product-manager-e2-*-anime.txt` ; fiches et rejets :
    `~/projects/acme-site/paillasse/ecran2-chapitres/gif/e2-*/`. Réglages : zone = la place (px CSS), classe
    la plus proche, sans × 2 (le vérificateur tranche) ; place plus large que haute → `--grille=2x4`, planche au rapport place ÷ 2 ;
    plus haute → `--grille=4x2`, planche au rapport place × 2 ; rapport le plus proche parmi 1:1, 2:3, 3:2, 3:4, 4:3, 9:16, 16:9 ;
    `--fond=opaque` (une fenêtre de case) ; PM : 187 × 140 → 2x4 en 2:3, 187 × 289 → 4x2 en 4:3, 372 × 140 → 2x4 en 4:3 ; servies en WebP animé couleurs pleines
    (WebP dans l'artboard, MP4 à l'export du site : `lueurs-sans-lenteur` ; `decouper-planche.py` garde les cases en couleurs pleines, `animer-gif.py --reposer --fenetre` écrit `element.webp`,
   `pose-anime-ecran2.py <slug> <nom> <sortie>` pose `<nom>-anime.webp` à la place × 2 au plus, jamais agrandi), l'image fixe en
   mouvement réduit ; puis `fantomes.py <webp> --foncer <webp>` et réencodage qualité 90 si un corps sort de 90 à 110. *Fini : chaque animation bouge (`mouvement.py`), corps à
    100 ± 10, places sans animation écrites dans la table.*
12. **Livrer** : `verifier_montage.py` FR et EN à zéro défaut (skill `verifier-montage`), `npm run typo:check`, coût mesuré
    (`cout-ecran2.py <slug> <dossiers…>`) ; puis, au maître : dépôt des médias (`depot.py`), publication des deux artboards (lecture
    d'abord), captures dans un onglet du brouillon. *Fini : les 4 écrans regardés de ma main ; coût écrit au rapport.*

## La nuit, plusieurs profils
Skill `orchestrer-pages` : un agent par profil, chacun dans son worktree. Le plus long d'abord (QA Engineer), en entier ; sa porte
(étapes 9, 10 et 12 franchies, coût mesuré) ouvre les autres en parallèle. Un profil qui échoue s'arrête ; le rapport du matin dit
où. Un écran trop haut la nuit : le profil s'arrête, le CSS commun d'`ecran2_parties.py` n'est jamais touché (il change les six).
Limite de 5 h ou hebdomadaire atteinte : skill `relancer-apres-limite` ; la reprise part du registre (`progress.md`) et des
dossiers déjà écrits, jamais d'un appel payant refait. Durée : environ 2 h pour le premier profil, 2 h pour les quatre en parallèle. Voky, le matin : regarde les pages, change l'exemple s'il en préfère un autre, décide du merge.

## Leçons du PM (2026-12-11 et 12)
- Un objet peint avec son propre ciel (trophée, exemple) ne se pose jamais tel quel : redessiné sans fond, ou mis dans une carte.
- Une animation n'est jamais étirée au-delà de sa taille (île de l'écran du bas : 1 215 px servis à 1 925, flou).
- Les 256 couleurs d'un GIF font des taches sur les dégradés : WebP animé.
- Classe la plus proche de la zone, sans × 2 (le × 2 envoyait l'île en 8K).
- Les illustrations d'un lot en medium ; max seulement pour la feuille d'exemples.
- Un élément remplacé (l'exemple généré par l'exemple en code) emporte tout ce qui le servait : fantômes numérotés ou non, leurs GIF,
  cadre, pastille. Cela se prouve en mesurant les images qui recouvrent la nouvelle boîte, et non sur une capture : le mobile du
  Marketing Manager a gardé deux fantômes animés `exemple-fantome-1` et `-2` sous la carte, et c'est Voky qui les a vus (2026-12-12).
