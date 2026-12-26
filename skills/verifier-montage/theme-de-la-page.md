# Thème de la page : la liste de contrôle

revu le : 2026-12-11

Voky (2026-12-11, écran 2 du Product Manager refait en quatre écrans) : « Je ne vois pas d'étiquettes. Les mêmes étiquettes. Je ne vois
pas les mêmes notions de couleur. Et même la notion de décor aussi […] Tu aurais normalement dû avoir un système de vérificateur
concernant le thème ». Cause : le montage avait repris l'habit nu d'une maquette filaire (places validées) au lieu de celui de la page.
Mesuré : 3 pastilles contre 15 au témoin, 0 titre en plaque sur 7, part du rouge du profil divisée par 3,8.

Qui le rejoue : un agent neuf (`sonnet`, effort `medium`, lecture seule) dès qu'une partie d'une page est remontée hors de son habit d'origine
(nouvelle disposition, maquette filaire, page refaite), avant de la montrer ; il compare au témoin d'avant, au mobile et aux autres pages
de la série. Exemple de rapport : `acme-site`, demande `PROMPT-20261211-001`.

Rendu : la page FR et EN à 1920 × 1080, `document.fonts.ready` ; une seconde capture avec `img, .bande, .ligne-nuages { visibility: hidden }`.
Zone : l'écran 2 (`.ecrans2` ou `.fiche-flux`). Attendu : la table `profils/<slug>.py` et le témoin du profil.

| Contrôle | Mesure | Seuil | Valeur attendue tirée de |
|---|---|---|---|
| T1 Titres habillés | Pour chaque `h2` : `background-image` ≠ `none`, ou genre `nu` dans la table | 100 % des titres | `fiche[i].titre.genre`, sinon `titre_genre` |
| T2 Couleurs des plaques | Dégradé calculé d'une plaque de verre = `verre` ; d'une bleue = `barre` | égalité RVB | `verre`, `barre` |
| T3 Sous-titres | Chaque clé de `sous_titres` rendue avec le fond de son genre | 100 % | `sous_titres[k].genre` |
| T4 Pastilles | Nombre d'éléments à fond coloré et rayon ≥ hauteur / 2 portant du texte | ≥ nombre du témoin (PM : 15) | styles à `capsule` × nombre d'usages, témoin |
| T5 Couleur des pastilles | Dégradé calculé de chaque pastille = `capsule` de son style | égalité RVB | `styles.<style>.capsule` |
| T6 Flèches | Nombre de `::after` de flèche entre étapes, couleur = `--fleche` | = nombre de `fleches` / `fleches_bas` ; couleur = `fleche_couleur` | table |
| T7 Puces | `--puce` de chaque `ul.puces` | = `puce` des zones | table |
| T8 Comparatif | Fond des `th` de ligne = `fond_etiquette`, des `td` = `cellule`, en-têtes en capsule si `entete.capsule` | égalité RVB | `tableau`, `styles.entete` |
| T9 Couleur du profil | Part de pixels de la teinte du profil (±12°, S ≥ 0,18, V ≥ 0,55), capture sans images | ≥ 70 % de la part du témoin, et > 0 sur chaque écran de 1 080 | profils.md « Couleur : » ; témoin. Pour CA (cyan proche du ciel) et PE (bleu proche de l'interface `#0058e0`), remplacer par T4-T5 |
| T10 Lueurs | `text-shadow` des h2/h3 = `LUEUR_DES_TEXTES` ; `box-shadow` des cartes et plaques contient la lueur des capsules et `OMBRE_VERRE` | égalité de chaîne | commun.py, compose-profil.py:21 |
| T11 Exemple présenté | Si `images.json` a `<clé>-exemple-fantome*`, un `data-image` de ce nom est posé dans l'écran 2 | présent | images.json |
| T12 Décor présent | Chaque objet d'`ignorer.json` situé dans l'écran 2 de la référence : visible (part non couverte par une carte ≥ 50 %) | 100 % des objets, ou retrait nommé | inventaire.json + ignorer.json |
| T13 Décor à sa place | Distance du centre de chaque objet au texte de son titre (nommé dans ignorer.json) ; aucun objet ne recoupe un texte | ≤ 150 px ; recouvrement 0 | ignorer.json (« à gauche de la plaque … ») |
| T14 Pas de décor orphelin | Aucun objet décoratif visible à plus de 300 px de tout titre | 0 | idem |
