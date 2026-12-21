---
name: decor-en-calques
description: Découper au calcul le décor d'une page générée en un calque par groupe (inventaire, BiRefNet, analyseur), sans rien redessiner ; abandonnée le 2026-12-08 au profit d'isoler-par-redessin, gardée en secours. Use when Voky demande la découpe au calcul, quand une page déjà découpée ainsi se reprend (calques.json, montage.json : un groupe trop proche d'un autre à déplacer), ou qu'un texte peint dans le décor (une pancarte) doit passer dans une autre langue.
---

# Décor en calques

**Technique abandonnée au profit d'`isoler-par-redessin`** (Voky, 2026-12-08) : un élément s'isole en étant redessiné seul par l'API
depuis une découpe carrée de la page, car la découpe au calcul « laisse traîner des pixels en plus ». Ce skill est gardé en secours, pas
supprimé (« ne supprime pas encore notre technique précédente »). Depuis le même jour, une technique par skill (Voky, « 6a ») : le
fond se repeint par `repeindre-le-fond`, un élément s'anime par `animer-en-gif` ; ce skill ne garde que la découpe. Son
`commun.py` sert aussi ces deux skills, qui l'importent par chemin : il reste dans `scripts/` tant qu'ils s'en servent.

**Rien n'est redessiné** : un calque est fait des pixels mêmes de la page validée ; seul ce qu'il y a
derrière se repeint, par une retouche limitée à un masque. Né sur Recrutez nos profils (2026-11-19),
gardé par Voky : « ce nouvel algorithme, souviens-toi-en ». Appelé par `maquette-par-reference` au
montage de toute page entière jusqu'au 2026-12-08.

```
 page entière validée (maquette-par-reference ; 2e génération si faite depuis sa miniature)
   ├─► 0. fantomes.py --foncer : fantômes trop clairs ramenés au logo (acme-site)
   ├─► 1. inventaire.py : tous les éléments, classés petit, moyen, grand ; boîtes de l'interface
   ├─► 2. decouper.py : un calque par zone (BiRefNet), calques.json, trous.png
   ├─► 3. repeindre-le-fond : retouche API au masque → fond.png (la page hors des trous)
   ├─► 4. verifier.py : analyse (oublis, coupes nettes, recomposition), planche à regarder
   ├─► 5. montage : fond (ciel teinté par calcul) + calques + vrais textes
   ├─► 6. langues et pancartes : un groupe à texte peint par langue
   ├─► 7. animer-en-gif : chaque élément isolé animé en GIF sur place, l'original gardé
   └─► 8. verifier-montage : les contrôles de la page montée, jusqu'au code 0
```

## Les étapes

0. **Ramener les fantômes à leur clarté** avant la découpe : une page dont la luma du corps n'est pas à 100 ± 2 passe par
   `refonte/montage/fantomes.py <page> --foncer <sortie>` (acme-site, copie de travail `acme-site-code-site` tant que la
   refonte n'est pas dans `main`), corps ramené à 100 (Voky, 2026-12-01), le reste au
   pixel ; un GIF se mesure à son tour (`animer-en-gif`). **Rangs** : une page faite depuis sa miniature est la 2e génération
   (`maquette-par-reference`, « Trois générations au plus ») ; le rang du repeint et des GIF : `repeindre-le-fond`, `animer-en-gif`.
   Un élément que le montage élimine (petit ou moyen sans fantôme, hors sujet, marqué, ou dans l'écran 1 hors de la scène) ne
   prend pas de calque : il part au fond et se repeint avec les trous (`decouper.py --effacer` : détouré comme un calque, il part entier,
   parties non saturées reliées comprises, dans `trous.png`) ; `--ignorer` le garde au fond tel quel, sans repeint (tache de bord, reste d'interface).
1. **Inventorier** (`inventaire.py`) : il liste TOUS les éléments uniques du décor, nuages exclus (l'arrière-plan),
   et les classe (Voky, 2026-11-20 : « un agent ou un skill qui liste tout ce que comporte l'image […], fait un tri »).
   Taille, en part de la largeur de l'écran : petit sous 25 %, moyen jusqu'à 75 %, grand au-delà. **Petits et
   moyens s'animent tous** ; un grand reste au fond, fixe, sans découpe ni repeint (« des fonds un peu mal faits »).
   Un petit collé (moins de 40 px, entre pixels) à un grand ou à un moyen en fait partie (guirlande sur sa colline,
   étincelles d'un arbre). Regarder `inventaire.png` : taches de bord, restes de l'interface et petits posés sur un
   grand (ampoule d'une grande scène) passent dans `--ignorer` ; ils restent au fond. Boîtes d'interface SERRÉES, une
   par élément (celle de la barre prend aussi son halo : sinon le fond en garde un fantôme autour de la vraie barre,
   2026-11-20) ; la scène principale de l'écran 1 en ovale (`--ui-ovale`), sans toucher un élément voisin. La scène
   principale et les illustrations des panneaux sont des images à part (`maquette-par-reference`), jamais des calques ;
   peintes dans la page (page refaite), elles se découpent par `detourer-scene.py` (calcul, `--fond verre|ciel` ; `decouper.py` rend
   au fond une table claire) ou `decouper.py --zone` (Voky, « 4a », 2026-11-20 : peintes avec la page, elles en ont la netteté).
   Écran 1 = les 1080 premiers pixels au bureau. `inventaire.npz` dit à quel élément appartient chaque pixel : un calque ne sort
   jamais du territoire de son élément (tout pixel va à l'élément le plus proche) ; il garde aussi le fond retiré d'un élément (poche
   de ciel sous un buisson au bord de la page), que l'analyseur ne compte pas en oubli : tous deux comptent les mêmes morceaux.
   Une ombre violette de nuage peut sortir en petit élément (`e28` de Recrutez, pris pour des livres) : l'analyseur la dit
   « incomplet 0 % », elle passe dans `--ignorer`.
   Un objet aux parties claires (façade blanche, plateau lavande, écran bleu clair) se tient d'un seul tenant : un petit dans la
   silhouette détourée d'un moyen en fait partie (l'enseigne d'un bâtiment) ; le clair que cette silhouette met entre ses pixels
   colorés aussi, à 60 px d'eux au plus (au-delà : un îlot) ; le fond qu'un élément touche (petite poche de ciel) n'en est pas.
**Un élément, c'est un personnage ou un objet AVEC ses signes** (Voky, 2026-11-20) : traits d'expression, étincelles,
gouttes, cœurs, notes de musique disent son émotion ; ils bougent avec lui, dans son calque, même séparés de lui par
un vide. Un signe resté au fond pendant que son fantôme saute est un défaut (l'analyseur : « signe oublié »).

2. **Découper** (`decouper.py --inventaire inventaire.json --ignorer …`) : un calque par petit ou moyen, réduit à
   sa zone (boîte + 40 px, la même pour le détourage, les signes et l'analyseur) et à son territoire. L'îlot et tout
   nuage qui déborde restent au fond. Règles tenues par le script :
   - un nuage (blanc froid ou pur) du calque qui touche l'interface ou le bord de la zone retourne au fond ; un blanc
     chaud est un corps (chat crème couché sur son îlot) ; la teinte du ciel d'un objet, plus saturée que le ciel vu et tranchant
     sur lui (bas cyan clair d'une pièce de puzzle), n'est pas ce fond, ni le blanc qu'elle relie au nuage (symbole de la pièce) ;
   - ce que le détoureur laisse, collé au corps, le complète (bâton, buissons de l'îlot), sauf le ciel vu à travers
     lui (bordé par le calque, couleur ciel : entre les cordes d'une nacelle) ;
   - détaché, c'est un signe s'il flotte dans le fond ET tranche sur lui (35 d'écart ; une ombre de nuage s'y fond) ;
   - les miettes (bout de ciel, morceau fondu dans le fond, à 60 px et plus) se retirent APRÈS l'attribution des
     pixels disputés, qui peut en détacher ; jamais un morceau de l'élément lui-même (inventaire.npz) ;
   - un bout de fond collé au calque se retire : ciel pris par le détoureur au bord des buissons, s'il flotte à moitié dans
     le fond ou si c'est une plage pleine qui le touche sur un quart de son pourtour (un écran clair garde ses icônes), ou une poche de
     ciel entre le calque et le bord de la page que le fond borde aussi (pancarte de Recrutez ; `commun.poche_au_bord`) ;
   - le bord de la page n'est pas un bord de zone : un bâtiment coupé par la page garde sa façade ;
   - un reflet percé revient au calque : trou enfermé, sous 600 px, blanc, bordé de sombre (l'œil que BiRefNet perce) ou d'une couleur
     vive, cerné d'un halo pâle, s'il n'est pas un blanc froid (reflet d'un point d'interrogation jaune) ; un trou de ciel ou de nuage
     vu à travers un objet est froid (lavande, bleuté) ou coupé net, sans halo (anse d'une tasse), et reste transparent (`commun.reflets`) ;
   - un trou enfermé dans le corps (rose d'une joue, 16 px) le complète quelle que soit sa taille ; une image à part (`--zone`) garde ses
     parties claires enfermées (papier, écran, bulle), sauf le fond vu à travers, de la couleur du fond autour (`commun.parties_claires`).
   - image à part coupée par sa zone ou une exclusion : code 1 (`commun.bords_coupes`), voir « Détourer : juger une coupe » ; la zone s'élargit, l'exclusion
     contourne ; coupe voulue (voisins qui se touchent) : `--coupe-permise nom:côté=raison`, jamais pour garder un personnage tranché ;
   - les trous : chaque calque élargi de 12 px (`--marge`), l'interface (`--marge-ui`, défaut `--marge`) et les éléments effacés ; un
     nuage qui passe devant un calque (il continue hors des trous) garde ses pixels dans la marge, où seuls le bord mêlé du calque et
     2 px se repeignent ;
   - une boîte d'interface posée sur une surface lisse (texte d'une carte, champ, pilule : `--surface`, `"surface"` d'`interface.json`)
     est un trou exact, sans marge (12 px mordaient le bord de la carte, son ombre, sa lueur), écrit aussi dans `surfaces.png`
     (repeint au calcul par `repeindre-le-fond`).
   *Fini : chaque calque regardé sur orange, groupe entier, sans nuage voisin ni bout d'interface.*
3. **Repeindre le fond** : skill `repeindre-le-fond` (`trous.png`, `surfaces.png` → `fond.png`), jusqu'à son critère de fin.
4. **Vérifier, en boucle** : skill `verifier-decoupe`, appelé à la fin de chaque découpe jusqu'au code 0. **Analyser** (`verifier.py`) : oublis (morceau du décor qu'aucun calque ne couvre), coupes nettes
   (calque arrêté droit sur une boîte ou sur le bord de sa zone), groupes de l'écran 2 à moins de 384 px (une page d'un seul
   écran, 1088 px, n'en a pas),
   calque hors de son territoire ou qui porte moins de 90 % de son élément, miettes, reflets percés, recomposition contre la page,
   calque qui touche l'interface en bougeant (balayé par sa vie, lue dans `montage.json`).
   `a-regarder.png` montre les morceaux collés restés au fond : fond vu à travers le calque, îlot voulu, ou oubli ? *Fini : code 0. Une coupe
   nette ne se garde jamais, même « à regarder au montage » (une pièce de puzzle livrée avec un bout de la barre,
   2026-11-20) ; seul un écart justifié se nomme : grand groupe fixe, élément d'une scène fixe, paire écartée au montage.* Voky : « il faut qu'il y ait un
   analysateur qui voit ce qui va pas, parce que sinon je dois revoir à chaque fois ».
5. **Monter.** Racine, vies et apparitions : `animer-en-gif` § Les animations. Chaque calque en position absolue à sa place
   (`calques.json`, plus son décalage dans `montage.json`). Deux groupes à moins de 384 px (l'analyseur les nomme) :
   l'un se déplace (son ancienne place est déjà repeinte) ; sinon il part. `montage.json`, seule source du décalage et de la vie de
   chaque calque (`{"e20": {"dx": 25, "dy": 0, "vie": "saute"}}`), est relu par l'analyseur et par le montage. Le ciel du fond se
   plafonne (`repeindre-le-fond`, étape 3) ; le bord de chaque calque est déjà
   démêlé du ciel d'origine (`decouper.py`), sans quoi un fil foncé l'entoure sur le ciel plafonné. Tout texte est du vrai texte.
   Mobile : les mêmes calques se replacent entre les blocs (plan de la page).
6. **Langues et pancartes.** Une pancarte (mots courts peints sur un objet du décor, « Bienvenue dans l'équipe ») a une version
   par langue, fixe ou animée (`animer-en-gif`), chacune faite depuis la page en un seul appel (3e génération), jamais depuis une
   autre version. Un panneau de l'interface n'est jamais une
   image : vrai texte. Pour une page de rang 1, un groupe qui porte un texte peint se régénère par l'API, texte traduit (« Replace ONLY
   the French words « … » on the sign by the English words « … », keep everything else EXACTLY
   identical, transparent background »), puis `aligner.py` retire l'îlot que le générateur redessine et le pose sur la boîte du calque d'origine ;
   le montage bascule le calque selon la langue. Voky : « l'écran en anglais, il est super ». Sans texte
   peint, rien à régénérer : l'anglais ne change que les vrais textes.
7. **Animer en GIF** : skill `animer-en-gif`, pour chaque élément isolé (calque, scène, illustration).
8. **Vérifier le montage** : skill `verifier-montage` sur chaque artboard de la page, français et anglais, en boucle jusqu'au code 0
   (Voky, 2026-11-28 : « aucun personnage ne soit coupé de cette manière à nouveau ») ; ses planches se regardent de sa main.

## Ce qui a échoué (mesuré le 2026-11-19, ne pas refaire)

| Essai | Défaut |
|---|---|
| Fond « ciel et nuages seuls » par retouche entière, calque = différence avec lui | la retouche redessine tous les nuages : des pans entrent dans les calques |
| Calque = pixels saturés ou sombres, élargis | trous dans le blanc (lapin, chat, reflets), bords déchirés |
| Détourage ISNet | net sur un objet seul, rate les scènes à plusieurs |
| Zone élargie de 40 px autour des personnages | emporte le nuage voisin, coupe l'îlot (Voky : « mal coupé ») |
| Traits jaunes d'un fantôme laissés au fond | le fantôme saute sans son expression (Voky) ; un signe à moins de 60 px rejoint son calque |
| Défaut de l'analyseur remis « au montage » | pièce de puzzle livrée avec un bout de la barre et de l'anneau, qui touchait la barre en montant |
| Zones choisies à l'œil | des éléments oubliés : deux pièces de puzzle, trois traits jaunes (Voky) ; l'inventaire les liste tous |
| Grand groupe en calque (guirlandes et arc-en-ciel, 92 % de la largeur ; table, 82 %) | fond mal fait derrière lui, vu dès qu'il bouge (Voky : « des fonds un peu mal faits ») : il reste au fond |
| Une boîte pour titre, phrase et bouton ensemble | elle coupe le bâton et les fanions d'une guirlande |
| Nuages du calque passant derrière un bouton | coupés droit par la boîte (2 110 px de bord) : ils retournent au fond |
| Tout fond du calque relié à un nuage qui touche le bouton (2026-11-27) | le symbole blanc d'une pièce de puzzle et son bas cyan clair, reliés au banc de nuages par ce cyan pris pour du ciel, repartaient au fond (Projets) |
| Marge de 12 px repeinte entière autour d'un calque | le nuage où le fantôme est assis repeint en ciel : plaque sous lui (e04 de Projets, 2026-11-27) |
| Plateau d'une table (clair, uni) | ni détouré ni collé : reste au fond ; la scène apparaît sans sauter |
| « Un morceau bleu n'est jamais un signe » (2026-11-20) | fausse sur un élément bleu (nacelle d'une montgolfière bleue) ; cachait la cause : signes cherchés dans la marge de détourage (60 px), zone de 40 px |
| Miettes retirées avant l'attribution des pixels disputés | résidu de 15 px : la pointe d'un trait du puzzle voisin |
| Tout blanc relié au bord = nuage | le chat crème couché sur son îlot repartait au fond avec lui : seul son visage bougeait (canevas v46) |
| Pixels d'un voisin élargis de 3 px | son bord antialiasé gagné à l'égalité par la zone listée en dernier : territoire de l'élément le plus proche |
| Signe = morceau qui flotte, sans plus | une ombre lavande d'un nuage collée au fantôme : un signe tranche sur le fond |
| Calque gardant le ciel d'origine dans son bord antialiasé | fil bleuté autour de lui sur le ciel plafonné : `decouper.py` démêle le bord (`commun.demeler`) |
| Groupe anglais posé avec son îlot (le générateur le redessine) | l'îlot saute avec le groupe, qui rapetisse pour le faire tenir : `aligner.py` le retire |
| Façade blanche, plateau lavande, écran bleu clair comptés comme nuage ou ciel (Recrutez régénérée, 2026-11-20) | bâtiment en trois morceaux, table sans plateau ni écran : le clair de la silhouette compte pour l'objet |
| Recadrage du détoureur calé sur les seuls pixels colorés | 34 px au-dessus d'un écran clair, BiRefNet lâchait le plateau de la table : 120 px dans l'inventaire |
| Clair de la silhouette sans limite | l'îlot sous un arbre compté dans l'arbre (120 px sous ses pixels colorés) : 60 px au plus |
| Bord de la page compté comme bord de zone | la façade d'un bâtiment coupé par la page repartait au fond comme un nuage qui touche sa zone |
| Petite poche de ciel entre des nuages (pas une grande plage) | comptée comme élément, emportée par le détoureur avec les buissons d'un panneau : bout de fond, retiré |

## Les commandes

Scripts du skill par leur chemin entier (`${CLAUDE_SKILL_DIR}/scripts/…`) ; `commun.py` est
importé depuis leur dossier, et par chemin depuis `repeindre-le-fond` et `animer-en-gif`.

Tout process qui importe ce `commun.py` (script de ce skill, de `repeindre-le-fond` ou d'`animer-en-gif`, ou outil de paillasse :
`ailleurs/<script>`) passe par le **registre des
pics** (`creneau/`, `bin/creneau.py`, `reference/memoire.md`) : il réserve ⌈pic mesuré × max(1, entrée / plus grande entrée
mesurée)⌉ + 1 Go, plafonné à cette réservation (dépassé : arrêté, il le dit, relancé il passe seul), et note son pic à la fin. Un
outil jamais mesuré, ou dont l'entrée dépasse de plus de 10 % la plus grande mesurée, **passe seul** (toute la place, après les
passages en cours). Un outil qui attend depuis plus de 2 min ferme la **porte** : les nouveaux venus attendent derrière lui.
Mesuré sous 1 Go : ni attente ni verrou. N'en prennent pas : `--help`, `CRENEAUX=0`, un process lancé par un outil qui tient sa
réservation (`CRENEAU_TENU`). Lancer en arrière-plan (`run_in_background`) : une attente peut dépasser le plafond de 10 min d'un
appel. Messages sur stderr, préfixés `creneau :`, toutes les 30 s pendant l'attente (« attend un créneau de mémoire », « attend la
mémoire », « attend derrière la porte ») : ne pas le tuer ni le relancer ; en fin de passage seulement si le registre des pics
change (« mesuré », « monte à », « arrêté par son plafond »). `python3 ~/.claude/bin/creneau.py liste` montre pic, entrée et
réservation de chaque outil ; `creneau.py oublie <outil>` efface une mesure fausse. Codes comptés comme mesure : 0, et 1 pour
`verifier`, `plafonner-ciel`, `raccorder-ecrans` (résultat normal ; `commun.RESULTAT_EN_1`). Dossier : `CRENEAUX_DOSSIER` (défaut
`~/.cache/decor-en-calques/creneaux/`, partagé par tous les worktrees et sessions).

BiRefNet tourne sur la carte graphique (`carte.py`) quand la commande installe `onnxruntime-gpu` (celles du tableau) : 0,2 s par
passe contre 13 s sur le processeur. La découpe attend la carte tant qu'un lot ComfyUI la tient (verrou `~/ComfyUI/.lot.lock` de
`lot.sh`, port 8188) et le dit (« … attend la carte graphique ») : ne pas la tuer. Sans TF32, le masque de la carte est celui du
processeur à 1/255 près : **un rejeu se compare à 1 niveau d'alpha près, pas à l'octet** (une image posée faite sur le processeur
reste ; mesure dans `carte.py`). `DECOR_CARTE=0` force le processeur.

| Geste | Commande |
|---|---|
| Inventorier | `uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/inventaire.py <page.png> <sortie/> --ui … --ui-ovale …` |
| Découper | `uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/decouper.py <page.png> <sortie/> --zone nom=x0,y0,x1,y1 … --ui x0,y0,x1,y1 … --ui-ovale x0,y0,x1,y1 [--inventaire inventaire.json --ignorer e01,… --effacer e02,…]` (essai sur une page qui garde ses textes peints : `--garder-interface`) ; `--marge-ui N` : la marge des boîtes d'interface dans les trous (défaut `--marge`) ; `--surface x0,y0,x1,y1` : boîte posée sur une surface lisse, trou exact, dans `surfaces.png` (à passer à `remplir-trous.py --surfaces` de `repeindre-le-fond`) ; `--plein-poly nom:x1,y1,…` rend opaque, en pixels de la page, le halo clair d'une image à part entre son personnage et un bouton peint, hors interface : son bas passe sous le vrai bouton au lieu de s'arrêter droit au-dessus (scène de l'accueil, 2026-11-29) ; une zone de `--zone` est une image à part, découpée à toute largeur ; sans zone, zéro calque et les trous de l'interface |
| Détourer une image à part par calcul | `uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/detourer-scene.py <page.png> <nom.png> --boite x0,y0,x1,y1 --fond verre\|ciel\|aplat\|carte [--exclure x0,y0,x1,y1 …] [--verre x0,y0,x1,y1 --arrondi R] [--birefnet] [--controle <png>] [--coupe-permise nom:côté=raison …]` : `--fond verre`, scène sur un panneau lisse, `--verre` (le panneau entier) requis ; `--fond ciel`, sur le ciel et les nuages (`--jours` : le ciel enfermé entre des cordes reste transparent ; `--jours x0,y0,x1,y1`, seul celui d'un tenant avec la zone : une poche de ciel entre une loupe et un panneau se vide, la lentille de teinte ciel reste ; pas par défaut, un reflet bleuté ou un hublot ont sa teinte) ; `--fond aplat`, icône sur une pastille unie ; `--fond carte`, scène sur le nuage pastel d'une carte de l'accueil (palette du nuage relevée hors de la boîte) ; seuils par défaut : `SEUILS` du script ; `--exclure` retire un texte entré dans la boîte, sans traverser un personnage ; sortie standard : `{x, y, l, h}`, la place du fichier, qui garde 2 px transparents à chaque bord (`commun.MARGE_FICHIER`, comme les calques et les GIF) ; code 1 : voir « Détourer : juger une coupe » |
| Détourer : juger une coupe | code 1 (coupe par la boîte, une exclusion, le bord du `--verre` ou un retrait) : l'image ne s'écrit pas, seules les planches ; regarder la planche du côté (`<nom>-coupe-<côté>.png` à côté de la sortie, chemin sur stderr : la page au bord, en rouge ce que l'élément continue au-delà) ; voisin qui touche → `--coupe-permise nom:côté=raison`, vraie coupe → boîte ou exclusion à reprendre ; une permission couvre tout le côté : stderr compte ses segments, numérotés sur la planche, à regarder un à un |
| Détourer : partie claire ouverte | `detourer-scene.py … --plein x0,y0,x1,y1[,r]`, `--plein-ovale x0,y0,x1,y1`, `--plein-poly x1,y1,x2,y2,x3,y3[,…]` (un polygone : la queue triangulaire d'une bulle, sans marches) ou `--remplir x,y[,r]` (le clair d'un tenant avec ce point, contour ouvert de moins de 2 r px fermé ; une bulle à lobes ; refus s'il fuit jusqu'au bord) : la partie claire d'un objet laissée transparente devient opaque en pixels de la page, dans la boîte et le panneau, hors des exclusions |
| Détourer : fond collé | `detourer-scene.py … --retirer <sorte>:x0,y0,x1,y1[,seuils]` ou `morceau:x,y`, dans l'ordre, après les autres gestes (seuils par défaut : `commun.SORTES`) : `ciel`, `blanc` (la couleur reliée au fond : le dehors et les jours vidés par `--jours`), `nuage` (le nuage teinté qui borde le fond, son bord pâle, son blanc pur s'il ne touche pas l'objet : le liseré d'un socle reste), `verre` (fond verre, aplat ou carte : le verre lisse que BiRefNet joint, à moins de 10 du fond estimé), `fil`, `miettes` ; aucun retrait ne reprend ce que `--plein` et `--remplir` ont rendu opaque |
| Détourer : garde des retraits | code 1 si une zone ciel, blanc, nuage ou verre coupe un morceau de sa couleur (« retrait 1, droite » : le gardé au-delà du bord est d'un tenant avec le retiré, à travers 1 à 2 px pâles) ; ciel ou blanc qui prend un objet entier (un morceau qui touche le fond sur moins de 10 % de son aire, `commun.CONTACT_OBJET` : une partie blanche au bord d'un jour, le cadre d'une image voisine) : « retrait 1, objet », planche de la zone, `--coupe-permise` s'il doit partir ; `nuage` garde sans le dire un objet de sa couleur qui ne borde pas le fond (moins de 2 %) ; le contrôle de la boîte ôte ce qu'ôtent `--devant` et les retraits |
| Détourer : limite des retraits | un objet de la couleur qui borde largement le fond (plus de 10 % de son aire à 2 px du fond, 2 % pour `nuage`) part encore sans code 1 : la zone le contourne, et la planche de contrôle se regarde |
| Détourer : image posée devant | `detourer-scene.py … --devant <image.png>` (place dans `<image>.json`, la ligne JSON du détourage) : sa silhouette, élargie de 2 px, sort de l'image de dessous, qui sinon en garde une copie fixe sous le GIF |
| Détourer : icône ronde | `detourer-scene.py … --disque [N]` : recoupée au disque de sa pastille saturée, plus N px (3) ; le panneau peint qui entre sous elle en sort |
| Détourer : nuage pastel sur verre pastel | `detourer-scene.py … --fond verre --nuage` : le nuage lavande relié à la scène (où s'assoit un personnage), que le calcul voit à moitié et BiRefNet pas du tout, y entre, opaque ; un nuage détaché et le verre restent dehors |
| Analyser | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/verifier.py <page.png> <sortie/fond.png> <sortie/>` (lit `montage.json` s'il existe) |
| Poser un groupe traduit | `uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/aligner.py <calque.png> <traduit.png> <sortie.png>` |
| Tester les scripts | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |

## Coûts

- BiRefNet (`birefnet-general-lite`, 224 Mo dans `~/.u2net`) : local, environ 12 s par zone.
- Une langue : une image par l'API (effort medium) par groupe qui porte un texte peint.
