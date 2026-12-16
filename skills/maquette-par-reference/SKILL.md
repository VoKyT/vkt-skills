---
name: maquette-par-reference
description: Reproduire une image de référence en page Claude Design jusqu'à ce que la capture soit superposable, en bureau et en mobile, avec Codex pour les images. Use when Voky demande de reproduire ou répliquer une référence ou un mockup, de faire la version mobile d'une page, de faire générer par Codex une mascotte, une icône, un logo ou un fond détouré, ou de faire une page « comme la landing d'ACME ».
---

# Maquette par référence

Une page est finie quand elle est **superposable** : sa capture, posée contre sa référence, ne
montre plus que des écarts nommés, la taille des textes et les boîtes qu'elle resserre comprises (« Les règles de Voky »).
Tout le reste de ce skill sert ce critère.

Née sur l'accueil kawaii d'ACME (2026-11-18), validée par Voky : « ce sera notre manière de
créer nos applications ».

## Les règles de Voky

- **Tout texte se centre dans son cadre** (titres, pastilles, paragraphes, cellules, boutons) : le prompt le demande, le montage
  le tient (Voky, 2026-12-15 : « c'est moche quand c'est resté à gauche » ; règle de `CLAUDE.md`, § Design).
- **Libellés et décor suivent `CLAUDE.md` § Design** : air sous chaque grand libellé, rien ne mord sur un texte, grand libellé
  plus grand qu'un petit à toutes les largeurs et dans son propre bloc, vides du fond décorés (nuages, étoiles) comme la
  référence (Voky, 2026-12-15).
- **Trois générations au plus sur un même contenu.** Une génération d'image qui reprend une image (retouche, image
  jointe en entrée, repeint sous un masque) en abîme les éléments : pixels en trop ou en moins, couleurs qui
  dérivent, fantômes qui grisent (Voky, 2026-11-19 : « ça nique toutes les couleurs »). Un contenu passe par trois
  générations au plus, la première comprise ; au-delà, tout se régénère à neuf depuis le contexte et les règles
  (Voky, 2026-11-20 : « si on dépasse 3, eh bien, vaut mieux tout régénérer »). Chaque image du README des
  références porte son rang (1re, 2e, 3e génération). Une page qui ne va pas, ou qui reçoit un élément nouveau, se
  régénère à neuf depuis ses écrans validés ; une reprise ne touche que les couches du fond composé (skill `composer-le-fond` ; masque sous des groupes par
  `repeindre-le-fond` en secours). Un écran 1 ne se recommence pas
  sous un masque dans la page entière : l'outil y peint jusqu'au bord et re-rend toute l'image, l'écran 2 gardé au pixel
  coupe ses formes net (sept essais sur sept, 2026-11-20) ; la page se régénère à neuf (Voky, « 1a »).
- **Tout se découpe dès la première génération.** Dès qu'une page entière sort, tous ses groupes d'éléments,
  décor, personnages, illustrations du contenu, passent en calques ou en images à part (skill `isoler-par-redessin` ; découpe au calcul de `decor-en-calques` en secours)
  et se rangent, avant toute autre génération : isolés une fois depuis la première page (redessinés seuls d'après elle, une
  génération de plus), ils ne sont jamais remplacés par une génération suivante ; le fond se compose ensuite en couches (skill
  `composer-le-fond` : ciel CSS, nuages en trois formes, bande du sol d'un seul tenant), plus repeint sous un masque (Voky,
  2026-11-20 : « dès la première génération de la page, il faut penser à découper toutes les parties nécessaires
  […] comme ça, lorsqu'on fera d'autres générations, on aura les éléments qui ne seront pas abîmés »). Un ciel trop
  foncé se refait à la génération, pas au calcul : plafonné, le ciel de Recrutez laissait des plaques bleues
  déchiquetées le long du halo de la barre (2026-11-20). Une fois isolé, chaque élément s'anime en GIF sur place, son original fixe gardé
  (skill `animer-en-gif` ; Voky, 2026-11-20 : « tu peux le transformer en gif et le mettre dans notre page en pensant à
  stocker l'original »).
- **Le contexte et les règles, rien d'autre** (fiche de contexte avant tout prompt : skill `fouiller-le-contexte`). Le prompt de page donne l'histoire de la page et ses règles (ciel,
  nuages, couleurs) avec leurs valeurs exactes, et aucun autre nombre (« Ce qu'un prompt n'écrit pas ») ; il ne
  place aucun groupe et ne dit à aucun fantôme quoi faire, hors des trois listes de neuf idées choisies avec Voky : l'outil invente (Voky, 2026-11-19 : « ne lui dis pas
  de mettre un fantôme par-ci, par-là […] il faut que ça vienne de lui-même, tu dois juste lui donner le contexte »).

- **La référence se copie, ses tailles de texte se ramènent au tableau.** Places, couleurs, formes, bords et effets se recopient ;
  chaque texte prend une valeur du tableau des tailles (`CLAUDE.md` global, § Design), la plus proche de celle que l'image a peinte
  ou de celle que son rôle conseille (Voky, 2026-12-14 : « si tu vois qu'il y a du 35 en référence, tu vas prendre du H4 », 33,8 ;
  jamais 76 mais 75,9). Avant, les tailles peintes passaient telles quelles (Voky, 2026-12-07 : kumo peignait son titre à 83 px
  et ses événements à 15 px) ; le titre de Notre approche, lu à 117 px, prend 113,9. Les rôles sont des conseils, le niveau se
  choisit à l'endroit ; boutons et champs à la hauteur de leur texte. Les boîtes se resserrent autour de leurs textes. Le reste de
  l'image prime sur la lisibilité et sur les 44 px de cible tactile ; un écart jugé risqué se signale en une ligne dans le rendu.
- **Le contenu est le vrai.** Une image générée invente ses textes et ses projets : la page porte
  les vrais, dans la langue du site. C'est le seul écart voulu.
- **Codex en panne, on s'arrête.** Si l'outil d'image ne répond plus, arrêter et appeler Voky, qui
  connecte un autre compte.
- **Les pages par l'API, les éléments par Codex.** Une page (la page entière, ses écrans 1, 2.1, 2.2)
  passe toujours par l'API (`scripts/generer-image-api.sh`), jamais par Codex : ce sont de grandes
  images, et tout s'y joue (Voky, 2026-11-19). Les places de Codex (16 images par 12 heures) servent
  aux éléments tirés de la référence : images à part, décors. Plafond fermé, ces éléments passent
  aussi par l'API, et l'on revient à Codex dès qu'une place se rouvre ; le registre se lit avant
  chaque image (le lanceur l'annonce). Une image que Codex ne sait pas rendre ou qu'il refuse seule
  passe par l'API.
- **L'outil suit le genre d'image** (Voky, 2026-12-11 : « tous les objets qui sont grands […] qui prennent […] la largeur entière
  […] la colline […] ça reste sur Nano Banana 3, parce que les résultats des collages ils sont propres » ; « tous les kits qui sont
  extensibles […] à l'API de OpenAI /codex, parce que ils doivent respecter le côté kawaii cute animé, ce que n'arrive pas à faire
  nanobanana3 ») : tout objet par OpenAI ou Codex (pages, éléments, objets neufs, plantes, kits extensibles) ; Nano Banana 3 pour les
  GIF et les grands objets qui prennent toute la largeur de la page (la colline). Une seule source : `OUTIL` de
  `scripts/verifier-appel.py`, qui refuse un appel par le mauvais outil ; un autre écart se montre à Voky avant d'être fait.
- **Complexité basse pour toute image de l'API ; effort selon le genre, jamais bas** (`gpt-image-2.6-sunburst` ; Voky, 2026-12-09) :
  une page ou une feuille de miniatures en `max` (`--page`, `--feuille`), un écran seul en `xhigh` (`--ecran`) (« les grandes
  images, elles comportent 9 éléments […] il faut un effort vraiment maximal ») ; un élément (décor, isolement, kit, forme, bande)
  en `medium`, et un premier essai qui ne convient pas repart aussitôt un cran plus haut, jamais un second essai au même effort :
  `--effort-haut` (high), puis `--effort-extra` (xhigh), puis `--effort-max` ; `--effort-bas` s'arrête en code 2. Un « effort max » de Voky vaut pour l'objet qu'il nomme : une illustration de case, même tirée d'une page dite en max, part en `medium`, et `--effort-max` ne se passe jamais à la main sur un lot d'éléments (2026-12-11 : 28 vignettes de 187 px en max, sans essai medium, 16 fois le prix). **Un vérificateur neutre juge chaque appel payant avant l'envoi** (`scripts/verifier-appel.py`, Voky, 2026-12-11 : « il ne faut pas qu'il y ait de gaspillage d'argent ») : le bon outil (GIF, décor, colline : Nano Banana 3), une taille au plus égale à la zone d'affichage × 2, un effort au-dessus du genre seulement avec `--essai-rate=<dossier de l'essai raté au cran du dessous>` (son `job.json` au cran juste en dessous, son `rejet.txt` : le défaut vu à la taille d'affichage ; un essai vaut pour tout son lot), jamais max sous 400 px sans `--ordre="<citation datée de Voky pour CET objet>"` ; un élément payant refusé tant que Codex a des places (`--codex-impossible=<raison>` sinon) ; refus en code 3, décision au journal `verifications.jsonl` du registre. Ce qui contourne les lanceurs vérifiés (routeur d'images ou API d'images appelés en direct, clé lue par `gcloud … get-key-string`, génération d'image de Canva ou de Blender sans accord de Voky) est refusé avant l'appel par le hook `bin/verrou-payant.py` (Voky, « 3a »). L'essai : medium rend la même finition, 4,7 fois moins cher. Les GIF partent
  en high (`animer-en-gif` : medium coupait les oreilles de Yier, mesuré). Complexité `--complexite-moyenne` ou `--complexite-haute`
  sur demande seulement (medium du 2026-12-07 au 2026-12-08, high avant). Défauts fixés dans les scripts (`commun.EFFORT`, `commun.COMPLEXITE` de `decor-en-calques`, copiés dans
  `generer-image-api.sh`). Effort `xhigh`
  essayé le 2026-11-20 sur 32 pages : « il donne la même qualité et puis il consomme un peu plus » (Voky ; 4 799 jetons de sortie
  par page contre environ 2 700) ; complexité `xhigh` refusée en 400. Aucun
  plafond d'appels payants : « autant que nécessaire ». Détail : [PROMPTS-CODEX.md](PROMPTS-CODEX.md).
  L'API refuse (`insufficient_quota`, `organization_spend_limit_exceeded`) : seul Voky relève la limite de dépenses
  OpenAI ; toute image s'arrête, le reste se finit, la tâche manuelle du dépôt s'écrit et se dit ; une page ne passe
  pas sur Codex sans son accord (2026-11-25). Le plafond de Codex (`MAQUETTE_IMAGES_MAX`) ne se relève pas et ne se
  demande pas. Le rendu dit la route et les jetons facturés.
  Un refus 429 de cadence se relance seul (six fois au plus, attente croissante, `MAQUETTE_RELANCES_429`) : une rafale de
  six pages lancées ensemble en reçoit ; un refus de quota s'arrête (2026-11-20). Un envoi resté sans réponse 300 s
  (`submit_unknown`) se relance une fois : il a pu être facturé.
- **Retirer des blocs dont la place doit être reprise : skill `redecrire-un-ecran`** (Voky, 2026-12-07) : un agent neuf
  redécrit la page, qui se régénère de la description, sans l'image d'avant. Un objet remplacé par un autre, proportions
  gardées : la page se peint depuis l'image choisie, jointe, le changement écrit dans le prompt.
- **Un élément de design se choisit sur une feuille de neuf, jamais recopié d'un autre projet** (Voky, 2026-12-07 : « tu as mis le
  même design de case vide que ce qu'on avait déjà fait dans le projet Acme. Moi je voulais que tu me génères une grille de 9
  choix ») : case vide, icône, bouton dessiné ; le modèle d'un autre site que cite Voky est une piste parmi les neuf.
- **Des cartes de même taille demandent un objet qui en a vraiment autant** (Voky, 2026-12-07 : « il faut vraiment des contextes qui
  permettent de justifier la présence de 4 cases ») : les quatre couleurs d'un jeu de cartes, les pièces d'un puzzle, les alvéoles
  d'une ruche, des briques empilées ; jamais un décor où l'on pose des cartes (valise, tableau de liège : « plus bof »).
- **Voky place lui-même les blocs dans un éditeur de disposition** quand il sait ce qu'il veut (Voky, 2026-12-10 : « un HTML auquel je
  puisse modifier […] étirer les zones ») : un artefact où l'en-tête, les panneaux, le titre et les personnages se glissent et s'étirent
  sur un écran de 1920 × 1080, vrais textes aux tailles d'usage, bord rose quand un texte déborde, disposition enregistrée dans la base
  de l'artefact (lue par `db_get`) ; modèle : kumo, `maquette/outils/editeur-disposition/`. La disposition se range dans le dépôt
  (`maquette/dispositions/<page>-bureau.json`), seule source pour les feuilles et le montage.
  Une application de kumo, de son explication à ses grilles et à ses dessins : skill du projet `nouvelle-application`.
- **50 px entre deux blocs, et entre un bloc et chaque bord de l'écran, au bureau** (Voky, 2026-12-10 : « il doit avoir un espace entre
  chaque objet […] les bords de l'écran aussi […] haut, gauche, droite et bas ») : en-tête, panneaux, titre, personnages ; deux
  personnages aussi à 50 px l'un de l'autre (« 41b »), mesurés sur leur dessin visible. Le téléphone reste à décider.
- **Le design ressemble à ce dont parle l'application : son champ lexical** (Voky, 2026-12-10 : « si l'application, ça parle de
  calendrier, alors notre calendrier doit ressembler à un calendrier […] il faut que tout ait un rapport avec le calendrier ») : avant
  la feuille, 10 objets au plus, dissemblables, tirés des 50 mots les plus associés au sujet : un par bloc, le titre porté par
  l'objet de son bloc, le décor jusqu'à 10, validés par Voky (skill `objets-du-champ-lexical`) ; le prompt habille chaque bloc de son
  objet et sème le décor. Laissée sans eux, la feuille
  habille tout de nuages (5 propositions sur 8, kumo, calendrier) ; seul le calendrier à spirale a plu.
- **Tout se voit de face**, l'interface surtout : jamais un bloc en diagonale ni en perspective (Voky, 2026-12-10 : « j'aime bien quand
  on voit les choses de face […] surtout pour des applications comme ça »).
- **Le titre de la page se pose sur l'objet du champ lexical de son bloc**, pas sur un nuage par défaut, avec une marge intérieure (padding)
  généreuse entre ses mots et le bord de l'objet (Voky, 2026-12-10 : « il faut pas que le titre il soit trop recroquevillé »).
- **Une feuille de miniatures cherche la créativité du placement : son prompt ne place rien** (Voky, 2026-12-10 : « quand on cherche
  la créativité, il faut que tu notes de ne pas influencer. Quand on cherche la créativité du placement, généralement c'est dans les
  grilles […] de 4 miniatures ») : aucun « on the left », « on the right », « at the top right » ni ancrage sur un bloc ; seul l'en-tête du
  site garde sa place. Le contenu repris d'une description de page se donne sans sa place (`sans_place` de `prompts.py` chez kumo) ;
  avant l'appel, chercher dans le prompt les mots de lieu (left, right, top, bottom, under, above, corner). Mesuré le 2026-12-10 : avec
  « on the left » et « on the right », les huit propositions mettaient la même carte à gauche et le même mois à droite.
  Une disposition que Voky a placée lui-même (éditeur de disposition en artefact, blocs déplacés et étirés à la main) se donne telle
  quelle, et la feuille cherche alors la créativité de tout le reste (Voky, 2026-12-10 : « je te montre où est-ce que j'ai envie de
  placer tous les trucs […] après tout le reste, l'intelligence générative va créer lui-même »).
- **Une page refaite part de deux feuilles de quatre miniatures, et Voky choisit** (Voky, 2026-12-07 : « on va arrêter désormais
  les grilles de 9 cases. Je préfère que tu fasses 2 grilles de 4 cases. Les résultats ils seront meilleurs ») : huit idées toutes
  différentes, quatre par feuille (`decouper-feuille.py --grille 2x2`, `--premier 5` pour la seconde) ; chaque miniature est presque
  à la taille d'une page : 1907 × 1066 sur une feuille de 3840 × 2160, presque un écran de bureau. **Une miniature choisie
  sert de page telle quelle**, repeinte seulement pour une erreur flagrante ou un changement (Voky, 2026-12-07 : « il n'y a
  même pas besoin d'agrandir l'image »). **Un repeint depuis une image jointe** (erreur flagrante, objet changé)
  se lance en complexité basse (le défaut), avec un prompt réduit aux textes, aux personnages et au style : les lignes de scène
  (vue large, objets à ajouter, ciel, décor) l'emportent sur l'image, même « the draft wins » écrit, et le générateur ajoute
  ce qu'elles décrivent (kumo, le café : un soleil et des étoiles ajoutés, la caméra reculée ; écart à l'original 46,5
  avec le prompt de page, 15,8 avec le prompt réduit, en `low`). Mesuré sur quatre images, `low` ≤ `medium` ≤ `high` à chaque
  fois (écart moyen : hublot 17,0 / 18,7 / 19,4 sur trois essais ; baleine 14,5 / 14,8 / 15,1 ; glycine 24,5 / 25,5 / 27,1 ;
  café 46,5 / 68,2 / 70,5), l'effet faible quand le prompt colle à l'image. Une image inventée garde `medium`. Une icône ou un logo garde une feuille de neuf.
  **Une page à disposition placée par Voky se propose une case par image, en effort max** (`--page`, 3840 × 2160 ; kumo,
  2026-12-10 : « ça commence à faire de la merde en grille de 4 cases. On va générer ça en une seule case effort max ») : sur les deux
  feuilles de quatre du calendrier, aucune des huit n'était choisissable. **Les tailles de police se mesurent sur chaque image
  générée** (kumo, 2026-12-10 : « Les tags des polices, c'est vraiment les trucs les plus importants ») : le prompt les dit en px,
  en rapports au titre de la page et en largeur des textes repères ; sur l'image, une boîte serrée par texte repère, la largeur de
  l'encre, puis `scripts/mesurer-texte.mjs` (kumo : `maquette/outils/mesurer_tailles.py`) ; un écart de plus de 25 % ou un texte
  aussi grand que le titre de la page est un défaut. Avec les seuls px, les textes sortaient 1,5 à 2,1 fois trop grands et le titre
  d'un bloc dépassait celui de la page. Les rapports et les largeurs remettent l'ordre (titre de page le plus grand) ; les
  tailles absolues restent 1,3 à 2,1 fois trop grandes, en 3840 × 2160 comme en 1920 × 1088, et demander des tailles 1,7 fois
  plus petites n'y change presque rien (4 pages mesurées, 2026-12-10) : les nombres du prompt ne règlent pas la taille peinte. Un
  brouillon joint les règle : la disposition capturée sans les personnages, ses textes réduits du grossissement mesuré (kumo,
  `editeur-disposition/brouillon.mjs`, ÷ 1,35) ; aux vraies tailles, × 1,2 à 1,5 ; réduit, × 1,0 à 1,3 (2026-12-10). Aucun texte ne sort sous ~14 px en 1920 de large : réduire
  davantage les petits textes du brouillon n'y change rien (10 px peint 13 à 15) ; d'une image à l'autre, un texte varie de ~10 %. La règle d'avant, pour mémoire :
- **Jusqu'au 2026-12-07, une page refaite partait d'une feuille de neuf miniatures, et Voky choisissait sur la feuille** (Voky, « 1b », 2026-11-20 : « On
  fait déjà une planche qui contient plusieurs miniatures et ensuite on la découpe » ; 2026-11-21 : « je veux 9 miniatures, donc une
  grille de 3×3 cases […] tout en ne dépensant qu'une seule image », « 3a ») : un appel peint neuf propositions de la page en grille,
  aussi différentes que possible (idée, arrangement, décor, fantômes de l'écran 1) ; `scripts/decouper-feuille.py` la coupe et la
  numérote ; la feuille numérotée part aussitôt à Voky, qui choisit un numéro ; une seule page entière se peint depuis la miniature
  choisie, jointe ([PROMPTS-CODEX.md](PROMPTS-CODEX.md), § 6). Le montage recopie chaque panneau peint (forme, couleur, bord, ombre).
  Pourquoi la feuille : des appels indépendants d'un même prompt ne se voient pas (lot 1 bis : 12 accueils pareils) ; dans une
  seule image, l'outil les fait différentes. Pourquoi le choix sur la feuille : trois feuilles refaites d'office et quatre pages
  peintes avant de montrer, 7 appels pour un choix que Voky fait sur la feuille (2026-11-21 : « t'es en train de gaspiller des
  tokens »). Une feuille ne se refait que sur un défaut de mécanique (grille mal coupée) ou à la demande de Voky. L'écran 1 aussi
  s'arrange autrement d'une miniature à l'autre (« 5a ») ; les neuf ont la même taille (trois rangées de même hauteur, écrit dans
  le prompt : la feuille de l'accueil en `medium` avait des rangées de 1 137 à 1 474 px) ; la page peinte depuis la miniature
  garde blocs et scènes et enrichit le décor autour (« 6a »).
- **Trois feuilles par page, une par écran** (Voky, 2026-11-23 : « on va faire 3 générations. Une génération écran 1, 9 miniatures,
  une génération de 9 miniatures écran 2, une génération de 9 miniatures écran 3 ») : chaque prompt ne porte que son écran (son
  contenu, ses neuf idées, le monde utile), et Voky choisit un numéro par feuille ; la page en grand se peint depuis ses trois
  miniatures. Pourquoi : une feuille de pages entières, tout le contenu et trois listes d'idées dans un seul prompt, a peint le
  contenu en double et des décors en schémas (« tu commences à faire de la merde quand t'as trop d'informations »).
  L'écran 2, le plus chargé, se propose en quatre images seules, une proposition par image, effort `xhigh` (`--ecran`,
  1920 × 1824), l'information au minimum : une phrase par élément, les longs textes attendent le montage ; `max` seulement si
  `xhigh` déçoit (Voky, 2026-11-25 : « il est en train de faire la merde quand il y a trop d'infos […] 4 générations de une seule
  case à la fois », puis « j'aime vraiment beaucoup […] désormais, on va faire ça […] l'effort extra high, comme ça consomme
  moins » ; avant : deux feuilles de quatre en `max`, huit idées). L'écran 1 et l'écran 3 gardent neuf miniatures. L'écran 2 se
  génère sans idée dictée depuis le 2026-11-25 (Voky : « avec le strict minimum afin de voir toute la créativité de l'API ») : le
  prompt garde le contenu et ses règles, le même pour les quatre images. Avant, en feuilles.
  **Exception, l'écran 2 d'une page de profil** (Voky, 2026-12-01 : « les écritures sont toutes petites, on voit rien ») : il se
  peint depuis sa fiche, ses vrais textes en entier et ses schémas écrits à l'avance (`enquete-profil-metier`, étape 4 bis), en
  **quatre images** `--page` de quantité de texte voisine (Voky, 2026-12-01, « 15a » : « quatre combinaisons qui ont à peu près les
  mêmes quantités d'informations ») : sections 1 et 2 ; sections 3 et 4 ; « Le prix » seul, le TJM en vedette, peint « 400 €* » et
  « par jour », sa note HT juste dessous (Voky, « 1d », 2026-12-02 : « excl. VAT » allongeait l'anglais), objet précieux et brillant, avec les formats, l'essai et la facturation ; « Le cadre » (lieu, contrat, garanties), la section 6 et « Vos questions », section à part entière. Le prix en 1920 × 1280
  (« 18a », mesuré : cases lisibles, hauteur d'x ~20 px), les trois autres en 1920 × 2560. Mesuré sur les
  six profils, en caractères : 1 240 à 1 470, 1 360 à 2 300, ~330 pour le prix, 1 280 à 1 480. Une section neuve se range en
  comptant ses caractères, jamais plus de ~2 300 par image (`PARTS_ECRAN2` de `prompts_pages.py`, prompts `ecran2-fiche-<clé>-s12`,
  `-s34`, `-prix`, `-s567`) ; une seconde seulement sur un défaut nommé (section,
  case ou texte absent, texte courant plus petit que l'essai lisible du QA, règle du monde enfreinte), deux en défaut : QCM. Premier essai (Recrutez) : huit présentations inventées (cartes-nuages, chemin vers « Votre équipe », bouton
  « Recruter » central, bannière « Bienvenue dans votre équipe ! »), mais des montgolfières (sujet refusé), un profil par ligne
  sur une miniature et le bouton « Recruter » perdu sur une autre : ce que le prompt ne dicte plus se contrôle sur la feuille.
  Mesuré à la première série (Recrutez, 2026-11-23) : chaque miniature suit son idée, le contenu de l'écran 2 n'apparaît qu'une
  fois, les décors de l'écran 3 sont trois scènes sans lien, et les rangées ont enfin la même hauteur ; trois feuilles coûtent
  environ 55 000 jetons (16 300, 22 200 et 16 300).
- **Un prompt sans instruction ne cite aucun sujet, ni à faire ni à refuser** : l'outil invente seul, et une montgolfière qu'il
  imagine de lui-même est permise ; reste « rien hors du sujet de la page », sans liste (Voky, 2026-11-25 : « j'ai juste pas envie
  de citer de montgolfières, j'ai envie qu'il soit le seul à y penser tout seul »). La liste « no train ride, […] no castle » et
  les refus propres à une page sont retirés de tous les prompts.
- **Neuf idées par écran, écrites par Claude, avant la feuille** (Voky, 2026-11-23 : « tu vas me lister 9 idées […] pour l'écran 1,
  et ensuite 9 idées pour l'écran 2, ensuite 9 idées de différents éléments de décor de l'écran numéro 2 […] on choisira celui qu'on
  préfère ») : trois listes de neuf (écran 1, écran 2, décor de l'écran 2), chaque idée dans le sujet de la page vu par le visiteur,
  montrées à Voky ; la feuille en peint une ligne par miniature (miniature k = la k-ième idée de chaque liste) ; Voky choisit par
  écran ; la page en grand mélange ses choix (miniatures jointes, le prompt dit quoi prendre dans chacune). Pourquoi : laissée à
  elle-même, la feuille donnait neuf variantes d'une même disposition (Recrutez : profils en rangées sur deux feuilles entières).
  Un mélange joint les morceaux recadrés des miniatures (l'écran 1 de l'une, l'écran 2 d'une autre), jamais les miniatures
  entières : trois mises en page complètes se contrediraient. Une forme que Voky a choisie sur une miniature se nomme dans le
  prompt de la page (« j'aime bien […] ce système de flèches ») : la règle des exemples de forme vaut pour ce qu'on n'a pas choisi.
  Mesuré à la première feuille à idées (Recrutez, 2026-11-23) : les neuf miniatures suivent chacune leur ligne, et la série
  tient deux par ligne, la dernière case de la largeur d'une colonne.
- **Aucun pixel généré en entrée, sauf la miniature de la page, la mascotte choisie par Voky, jointe sans bras, la découpe carrée de
  notre page qu'`isoler-par-redessin` fait redessiner, et la capture du bureau fini pour sa version téléphone, personnages compris**
  (étape 7) (Voky, 2026-12-08, « 1a ») (« Une
  mascotte kawaii ») : une image générée jointe transmet sa clarté et son flou
  (fantômes 105, 106, 92) ; une capture de l'interface jointe fige la place de chaque bloc (lot 1, quarante-sept pages, aucun
  panneau déplacé). La miniature est la 1re génération, la page la 2e, un GIF ou le repeint des trous la 3e.
- **Un personnage d'un univers existant se joint nu, et son visage et son corps s'écrivent trait par trait** : la seule référence jointe est sa
  vue sans accessoire (le turnaround, le duo quand ils vont par deux), jamais un dessin officiel qui porte casquette ou sac, que
  l'outil recopie ; le prompt dit ce que le personnage n'a pas (pas de nez, rien sous la bouche, pas de jambes noires) autant que ce
  qu'il a (Kumo, 2026-12-07 : casquettes, points sous la bouche et jambes de Yier toutes noires sur les essais ; « ce qu'on met en input, ce sera
  seulement la version duo »). Seule autre image permise : la découpe carrée de notre page validée, le personnage au milieu,
  qu'`isoler-par-redessin` fait redessiner seul (Voky, 2026-12-08, « 1a » : les essais sortent fidèles, sans accessoire).
- **L'orthographe peinte ne compte pas dans l'interface** (Voky, 2026-11-20 : « on s'en fiche des fautes d'orthographe parce que
  tout ça, on va les refaire avec nos polices à nous ») : titre, panneau, description sont posés en vrai texte au montage. Une
  faute dans un texte peint du décor (pancarte « Bienvenue dans notre équipe ») se corrige en régénérant cet élément seul
  (skill `decor-en-calques`, étape 6).

## Ce que chaque page porte

Les retours de Voky depuis le 2026-11-18, chacun venu après une page déjà montée. Les tenir sur la
référence avant de la garder, puis sur la capture avant de livrer.

- **Un décor à elle.** Le décor de chaque page raconte son sujet : deux pages n'ont jamais la même
  scène. Une référence générée depuis celle d'une autre page hérite de son décor ; le prompt
  demande donc une scène neuve.
- **Un décor qui parle du sujet, partout.** Chaque scène montre le métier de la page (créer nos
  logiciels, construire celui d'un client, rejoindre son équipe, photographier) ou un repos (dormir,
  se balancer, se poser) ; chaque objet en est un symbole (écran de code, engrenages, valises).
  Refusé, hors sujet : train, jumelles, anniversaire, rendez-vous amoureux, peinture, montgolfière de
  promenade, moulin, château, île de cristal (Voky, 2026-11-19 : « il faut qu'il y ait un lien avec
  le contexte des solutions logicielles qu'on propose »). Avant de garder une page, chaque scène se
  justifie en une ligne : que dit-elle au visiteur de cette page ?
- **Le sujet vu par le visiteur, jusque dans l'écran 1.** L'histoire de la page dit ce que le visiteur vient y faire, pas ce que
  nous faisons : Recrutez, « une entreprise recrute le profil dont elle a besoin, un seul suffit », pas « nos fantômes rejoignent
  des équipes ». Écrite de notre côté, aucune des neuf miniatures ne montrait un recrutement (Voky, 2026-11-21 : « il n'y a pas
  cette notion de recrutement […] Il faut que les gens, ils ont envie de recruter un de profils de notre équipe »).
- **Chaque groupe, une idée à lui.** Dans une page, chaque groupe du décor est d'une sorte à lui et fait une chose
  à lui, qui fait penser à autre chose : un bâtiment d'entreprise une fois, une réunion autour d'une table une fois
  (Voky, 2026-11-20 : « il faut que ça soit chacun un truc différent qui fait penser à autre chose »). Refusés sur le
  lot de Recrutez : deux bâtiments d'entreprise (bas de l'écran 1 et bas de l'écran 2 ; les deux coins du haut de
  l'écran 2), deux tablées de trois fantômes en réunion ; gardés, trois fantômes qui travaillent ensemble à côté d'un
  arbre qui porte un signe de code. Le prompt le dit ; avant le lot, la planche se relit groupe par groupe.
- **Un personnage dans chaque élément du décor**, qui fait quelque chose (le sujet de la page, ou un repos) : un bâtiment, un
  objet ou un arbre seul se refuse (Voky, 2026-11-20 : « ils veulent rien dire », « on pourra même pas animer ça »).
- **Une série qui peut grandir, deux par ligne** : les éléments d'une série appelée à grandir (profils, produits, portes vers les
  autres pages) se posent deux par ligne, jamais un seul par ligne ; un dernier élément seul sur sa ligne garde la largeur d'une
  colonne, jamais toute la ligne (Voky, 2026-11-23 : « que le contenu soit dispersé en deux éléments par ligne […] ça fait moche » ;
  « il faut que la case qui est en impair, elle soit de la même largeur qu'une colonne » ; neuf miniatures de Recrutez sur neuf en
  avaient un par ligne). Une série fixe, les étapes d'une méthode, prend la disposition que la page invente (« c'est quelque chose
  qui sera fixe […] il n'y a pas besoin de mettre une série de deux éléments par ligne »). Écrit dans le prompt.
- **Deux éléments de décor dans l'écran 3, indépendants, à 20 % au moins l'un de l'autre** : un près de chaque bord, l'invitation
  au contact entre eux, chacun sur son nuage, sur le sujet de la page ; jamais les étapes d'une histoire ni un schéma à flèches
  (Voky, 2026-11-23 : « il faut que les éléments du décor soient indépendants » ; 2026-11-25 : « il n'y a pas besoin de mettre 3
  éléments, tu peux en mettre 2, c'est assez […] Il faut absolument respecter le 20% […] sinon ça fait moche »). Écrit dans le
  prompt ; mesuré sur la feuille : 28 à 37 % de la largeur entre les deux scènes, neuf miniatures sur neuf (interface repeinte en
  ciel, puis `ecarts-groupes.py`). Trois scènes de front ne tenaient pas : 67 à 110 px pour un seuil de 255.
  **À l'essai depuis le 2026-11-25** (Recrutez, Votre logiciel sur mesure) : un seul élément de décor sur toute la largeur, en
  bas, avec plusieurs fantômes sur le sujet de la page, l'invitation juste au-dessus sur sa forme, sans idée dictée (Voky :
  « un élément unique qui va faire la largeur entière de la page […] ne lui donne aucune instruction à l'API » ; « juste l'élément
  en bas qui prend la largeur entière […] avec plusieurs personnages […] en rapport avec le contexte du titre de la page »). Les
  deux scènes à 20 % tiennent jusqu'au verdict de Voky.
- **Le contenu de l'écran 2 n'apparaît qu'une fois** : jamais une colonne, un menu ou un objet qui redit les éléments à côté de
  leurs cartes ; l'idée de présentation EST la carte (Voky, 2026-11-23 : « une colonne auquel il y a déjà les 5 profils et […] une
  deuxième colonne et une troisième colonne qui contient les profils. En fait, tu fais des répétitions »).
- **L'écran 1, la scène seule** : sur le ciel et les nuages, aucun autre élément de décor, de un à cinq fantômes, le nombre
  variant d'une proposition à l'autre (neuf miniatures pour cinq nombres) (Voky, « 10a », « 3d », 2026-11-20 : « si t'en mets 5 à chaque fois […] ça fait un peu de
  la merde » ; « at most five ghosts » a donné cinq sur 20 écrans 1 mesurés sur 24). Le prompt de la page en grand le redit
  (« at the top, only the main scene of the first draft, with the same ghosts and no more ») : écrite dans le seul prompt des
  feuilles, la règle a laissé quatre petites scènes sur l'écran 1 de l'accueil (« décor enrichi autour des blocs ») puis deux
  fantômes de plus sur celui de Votre logiciel sur mesure (un second morceau, avec ses fantômes, fondu dans la scène), 2026-11-21
  et 23 (Voky : « c'est la deuxième erreur »). Un mélange ne joint qu'un morceau par écran.
- **Une barre sur toute la largeur**, centrée, la même marge à gauche et à droite (x 104 à 1816 sur 1920 au bureau) :
  peinte sur les trois quarts de la largeur, elle a été refusée (Voky, 2026-11-20 : « qu'il prenne la longueur entière
  de la page […] il faut que ça soit centré »). Le prompt la décrit en mots, toute la largeur, le logo à un bout et le
  bouton de contact à l'autre, sans coordonnées : en coordonnées seules, l'outil l'a peinte de x 55-1400 à 42-1875 (huit pages).
- **Dix personnages au plus dans le décor de l'écran 2, cinq mascottes au plus dans l'écran 1** (Voky, 2026-11-19),
  fantômes et animaux comptés, sans les
  illustrations du contenu ni l'écran 1 : le contenu a déjà les siens, et au-delà le visiteur ne
  comprend plus rien (Voky, 2026-11-19 : « si on dépasse, c'est qu'il y a un problème »). Compter sur
  le décor tiré, qui n'a plus que le fond, avant de garder une page ; trop, une retouche en retire,
  mise en page gardée, puis on recompte.
- **Une interface bleue** : le grand titre, chaque titre plus petit et chaque bouton (onglet actif et « Nous contacter » compris)
  en #0058e0, le bleu du logo ; le nom « ACME » toujours en deux tons, « AC » en noir et « ME » en bleu (Voky,
  2026-11-21) ; jamais violet, le violet reste aux nuages (Voky, « 1b », 2026-11-21 : « la couleur principale,
  j'aimerais que ce soit le bleu foncé […] les nuages ils sont bien violets »). Sans cette phrase, l'outil peint le grand titre en
  violet (douze miniatures sur douze, 2026-11-21), et souvent les boutons. Écrite dans chaque prompt de page et de feuille, avec
  sa suite : les petites étiquettes et le décor prennent les autres couleurs vives de la palette (sans elle, tout est sorti bleu).
- **Un ciel turquoise clair, des nuages violet très clair, un décor vif.** Le ciel est un bleu turquoise clair :
  #a2e0f5 est la limite la plus foncée, à ne jamais dépasser ; plus clair si le contexte le demande, mais le ciel
  visible porte ce ton (Voky, 2026-11-19 : « le bleu turquoise le plus foncé à ne pas dépasser »). **25 % de l'écran en ciel
  visible, à 5 points près (20 à 30 %)**, sur chaque miniature et chaque page : `scripts/mesurer-ciel.py` le mesure, code 1
  hors norme (Voky, 2026-12-07, sur kumo : « cette règle des 25 % de background, c'est vraiment excellent », pour
  ACME aussi ; moins, la page est trop pleine : une page agrandie à 12 % ; plus, trop vide : des cartes dans le ciel
  ouvert, 32 à 45 %). Le prompt ne peut pas écrire le nombre : il demande une page pleine mais aérée, où le ciel se voit
  autour des blocs et du décor et entre eux ; la page agrandie depuis une miniature en garde moins que la miniature. Ni blanc ni gris, ni le bleu vif du 2026-11-18, qui
  assombrissait la page et cachait le décor. Les nuages ne prennent jamais le ton du ciel : blancs, nuancés d'un
  violet très clair (#e0d3f9, de #ebdff9 à #d0b8fa, mesurés sur l'accueil choisi ; « violet vraiment très clair »).
  Ces valeurs s'écrivent dans chaque prompt de page. Les couleurs vives vont
  aux seuls éléments du décor et à l'interface.
  La palette se répartit : rouge, orange, jaune, vert, cyan, bleu et magenta paraissent tous, aucune famille de teintes ne
  couvre la plus grande part de l'image, le violet reste aux nuages (Voky, 2026-11-25 : « que les nuances de violet, je trouve
  que c'est moche » sur deux miniatures sur huit, quand l'exemple de palette du prompt citait « lavender » et « coral pink »).
- **Un schéma peint s'explique seul** : chaque étape nommée, avec une phrase courte qui dit ce qui s'y passe, les flèches dans le
  sens de lecture ; écrit dans le prompt, et vérifié sur l'image (Voky, 2026-11-23 : « Le schéma doit être facile à comprendre » ;
  2026-11-25 : « il faut que les schémas soient bien explicatifs. Note ça pour l'API » ; les flèches de la boucle de Votre logiciel
  sur mesure étaient sorties dans le mauvais sens).
- **Une série qui grandit se pense pour grandir** : le prompt dit que d'autres éléments viendront, six au plus par page, les
  suivants sur une page qu'on tourne (flèches et points, jamais de numéro) (Voky, 2026-11-25 : « un jour j'en aurai peut-être 12
  […] un système de tourner la page […] maximum 6 projets par page »).
- **Une série dont chaque élément a sa couleur** (les profils, les produits) : la couleur vit dans le contenu, le prompt la donne
  à chaque élément ; sans elle, l'outil en réutilise (Voky, 2026-11-25 : trois couleurs pour six profils). Un produit prend la
  couleur de son icône (« une couleur propre à elle, en fonction de son logo »), et chaque carte a sa personnalité : cadre,
  matière, détails à elle.
- **L'équipe porte les six couleurs de ses profils** : là où l'équipe paraît (les six fantômes de l'écran 1 de Projets), chaque
  fantôme se distingue par la couleur de son profil, sous la forme que l'outil invente, pas forcément l'objet de son métier ; un
  symbole de métier qui paraît est dans la couleur de son profil (`</>` en bleu), jamais échangé ; couleurs lues dans le contenu
  des profils (Voky, 2026-11-25 : « le crochet slash crochet […] ça devrait être plutôt couleur bleue », puis « juste de respecter
  les 6 couleurs […] sans forcément utiliser les outils qui représentent leur travail […] je veux le laisser s'exprimer
  librement dans sa créativité » : six objets de métier sur neuf miniatures sur neuf, quand le prompt les imposait).
- **Chaque écran 1 réunit les six couleurs de l'équipe**, côte à côte et bien visibles, dans sa scène principale, sous la forme que
  l'outil invente (Voky, 2026-12-01 : « dans l'écran numéro 1 de la page nous contacter, on voit cette notion de toutes les couleurs
  de l'équipe […] c'est absent dans la landing page ») ; écrit dans chaque feuille d'écran 1 (`SIX_COULEURS` de `prompts_pages.py`
  chez ACME), sans forme dictée. **Le prompt nomme ce qui porte ces couleurs** : les accessoires, les objets et le décor autour
  des fantômes, jamais leur corps, qui garde le gris de la mascotte (2026-12-13 : « les six couleurs de l'équipe » sans support nommé
  a peint en couleurs les fantômes de deux feuilles sur quatre, neuf miniatures sur neuf ; Voky : « essaie de voir ce qui va pas dans
  les prompts […] Mis à jour le nécessaire pour que ça se reproduise plus »). Une miniature choisie dont un fantôme sort du gris
  (une photo dans la scène comprise) se reprend en nommant son gris dans la description de la reprise.
- **Un exemple de Voky ne s'écrit pas** : un exemple qu'il donne en parlant (« par exemple un […] ») illustre son idée ; écrit dans
  un prompt ou un skill, l'outil le peindrait partout (Voky, 2026-11-25 : « n'indique pas ça dans le skills, parce que sinon il va
  faire des […], alors que justement je ne veux pas »).
  Un ciel se mesure par la part de ses pixels sous la limite, carte rouge à l'appui (`plafonner-ciel.py --mesurer --ecart 2
  --carte <png>` du skill `repeindre-le-fond`) : une médiane sur une bande étroite a caché la bande bleu foncé du haut de deux
  pages (2026-11-20). Au-delà de 2 L* sous la limite, la page se régénère ; en deçà, son ciel se plafonne au calcul après la
  découpe (Voky, « 2a »). Un grand décor lisse bleu clair compte comme ciel : la carte se regarde avant de refaire. Une page
  qui peint ses panneaux se mesure en `--ouvert 40` : l'outil y peint l'ombre des panneaux et des boutons, plus foncée que la
  limite, que l'interface recouvre (six propositions de l'accueil en code 1 sans l'option, 2026-11-20).
- **Des teintes à proposer se posent par calcul**, sur le ciel seul d'une page déjà générée (`scripts/teinter-ciel.py`),
  et se mesurent avant l'envoi : au moins 9 en Lab entre deux propositions. Une teinte se nomme par sa valeur
  dominante mesurée sur toute l'image, jamais par une bande du haut : le turquoise choisi a été annoncé #bdeaf6,
  il mesurait #a2e0f5 (2026-11-19). L'API suit l'hexadécimal écrit dans le prompt plus que l'image jointe. Quatre ciels générés à 1,6 à 3,2 l'un
  de l'autre ont été jugés « trop ressemblants, on a gaspillé des tokens » (Voky, 2026-11-19).
- **Des groupes espacés, à 20 % de l'écran.** Dans l'écran 2, deux groupes du décor (une scène, un personnage
  seul, un objet, un arbre seul) sont séparés d'au moins 20 % de la largeur de l'écran : 384 px au bureau,
  79 au mobile (Voky, 2026-11-19 : « 20 % de la longueur de l'écran, d'espace entre chaque
  groupe d'éléments »). Se tient au montage, en déplaçant les calques du décor : la génération ne le tient pas (Voky, « 1a », 2026-11-19). L'écran 3 le tient dès la génération depuis qu'il n'a que deux scènes, une près de chaque bord (2026-11-25, « Ce que chaque page porte ») ; le montage le vérifie encore. Se mesure sur le décor tiré : `scripts/ecarts-groupes.py` (code 1 si une paire est
  trop proche ; la distance est la plus courte entre les pixels de deux groupes, ciel et nuages écartés).
  Les groupes gardent leur taille, grands comme au départ : jamais rapetissés pour tenir. Un groupe sans place
  se déplace ; s'il ne tient toujours pas, il part, et ça se dit dans le rendu (Voky, 2026-11-19 : « je veux que
  les éléments du décor soient grands […] n'hésite pas à enlever au lieu de réduire la taille »).
- **Une scène de mascotte à elle, à plusieurs personnages.** La mascotte est la même partout et fait
  autre chose sur chaque page, une action qui dit le sujet. Elle n'y est pas seule : d'autres
  personnages du même univers jouent les autres rôles, celui qui travaille et le client qui demande de
  l'aide. Un personnage seul qui fait un geste ne s'explique pas ; ceux d'à côté donnent le contexte
  (Voky, 2026-11-18). Une équipe se montre à plusieurs, aux tâches différentes. Sa pose d'accueil
  reste à l'accueil.
- **Une mascotte kawaii.** Un petit fantôme noir aux bras très courts et ronds, sans coude, sans
  poignet, sans doigts, jamais musclé : plus il a d'articulations, plus il est humain, moins il est
  mignon (Voky, 2026-11-19). Chaque prompt qui montre un fantôme le dit ([PROMPTS-CODEX.md](PROMPTS-CODEX.md)).
  Son corps est #6b625b, la clarté des références brutes : luma médiane du corps à 100, 110 au plus (cible + 10), sur chaque
  page et chaque image de chaque GIF (`refonte/montage/fantomes.py` dans acme-site) ; les générations en chaîne
  l'éclaircissaient (Voky, 2026-11-20) ; foncé à 77 (#564b44), on n'en distinguait plus les yeux (Voky, 2026-12-01 : « un noir
  un peu clair », comme les références). Hors de sa clarté, il y est ramené au calcul avant la découpe (`fantomes.py --foncer`,
  cible 100) : la page ne s'élimine pas pour ça.
  La mascotte jointe aux prompts de feuille et de page est dessinée **sans bras** : le corps et le visage de la mascotte choisie
  par Voky (`references/sources/mascotte-deux-bras.png` chez ACME, « 1b », 2026-11-21 : « Il est trop mignon, on dirait un
  personnage dans le monde kawaii »), ses bras retirés (`refonte/medias/mascotte/mascotte-sans-bras.png`) ; la phrase de la mascotte donne les
  deux bras (« never more than two arms »). Pourquoi : une pose jointe se recopie, et l'outil ajoute les bras dont la scène a
  besoin. Le logo (un bras levé, une bosse à droite) donnait un bras derrière le dos ; la mascotte aux deux bras levés, des
  fantômes aux bras levés qui tiennent en plus un objet (trois scènes zoomées) ; sans bras, presque tous les fantômes de quatre
  scènes zoomées en ont deux (Voky, 2026-11-21 : « une mascotte sans les bras. Essaye pour voir ? »). Le logo du site ne change pas.
- **La mascotte dans chaque illustration.** Un objet seul (une fenêtre d'application, un appareil
  photo) ne donne aucun contexte au visiteur ; la mascotte qui s'en sert, si (Voky, 2026-11-19). Une
  porte vers une autre page montre la scène de l'écran 1 de cette page.
- **Un titre courbé.** Le titre de la page suit l'arc de la référence, en vrai texte, avec sa lueur
  externe blanche ([ARTBOARD.md](ARTBOARD.md), « Titre courbé »). Un titre droit se corrige, il ne
  se range pas dans les écarts.
- **Un texte ne flotte jamais sur le ciel nu** : une invitation, un titre de section se posent sur une forme à eux (nuage, plaque,
  ce que l'outil invente), écrite dans le prompt (« on a beautiful puffy shape of its own […] never straight on the bare sky ») ;
  « une plage calme » ne suffit pas, le ciel en est une (Voky, 2026-11-25 : « le texte […] directement dans le ciel. Je trouve que
  c'est moche de ouf […] du bleu foncé qui est sur du bleu turquoise »).
- **Une lueur externe blanche** autour de chaque élément qui porte un personnage et de chaque élément du décor de l'écran 2 (Voky,
  2026-11-23 : « les éléments qui contiennent un personnage ou les éléments de décor de l'écran 2, ils ont une outer glow blanc »),
  écrite dans le prompt et vérifiée sur la page découpée (`refonte/montage/lueur.py` chez ACME : code 1 si un élément de
  l'écran 2 n'en a pas ; la page de Recrutez validée le 2026-11-20 n'en avait sur aucun de ses quatre calques) ; et derrière le titre et derrière l'illustration principale, tous ses
  personnages compris, aussi forte que sur la référence. Au montage, la lueur de chaque GIF et de son original est proportionnelle à son
  plus petit côté (celle de la scène de l'accueil à 353 px, bornée ; `commun.lueur` chez ACME ; Voky, « 3a », 2026-11-28) ;
  un élément qui continue dans le fond au pixel n'en porte pas (sinon une bande blanche le traverse).
  Au montage, tout ce qui se pose porte sa lueur blanche, proportionnelle à sa taille : titres, sous-titres, petits textes, liens,
  capsules, boutons, cartes (Voky, 2026-12-01 : « tous les éléments, ils doivent avoir un outer glow blanc […] désormais », « J'en veux
  sur toute la page ») ; une valeur par taille, en un seul endroit (`commun.LUEURS_TEXTE` et `commun.lueur` chez ACME).
  Exception, Voky (« 1a », 2026-12-02) : l'illustration posée dans une case qui porte déjà sa lueur (fenêtre de case, `data-fenetre`) n'en
  prend pas, sauf la part qui sort de la case ; sa lueur tombait sur le blanc de la case, invisible (avant/après regardé sur le QA).
  **Une lueur ne se fait jamais en `filter` (drop-shadow, blur) sur une page qui s'anime** (Voky, 2026-12-15 : « ça fait 2 fois de suite
  qu'on a ce problème de lueur blanche qui ralentit tout ») : un filtre se recalcule à chaque image des animations voisines. Une
  image (GIF, WebP animé, décor) porte sa lueur cuite dans ses pixels (kumo : `site/cuire-lueurs.mjs`) ; un bloc (carte, plaque,
  bouton, pastille) la porte en `box-shadow`, un texte en `text-shadow`. Un `filter` ne reste permis que sur une petite image fixe
  (logo, icône : rien mesuré, 16,1 ms avec ou sans) et le temps d'un survol. Mesuré deux fois :
  9 animations à lueur en filtre, 10 s de travail du navigateur pour 6 s (corrigé par la lueur cuite, 2026-12-14) ; quatre cartes à
  lueur en filtre, 424 ms par image sous Safari au téléphone, 16 ms en `box-shadow` (2026-12-15). Chrome ne voit pas le second : la
  fluidité se mesure sous WebKit (Playwright `webkit`, 393 × 852, densité 3), moins de 20 ms par image (kumo :
  `site/verifier.mjs fluidite`) ; un projet qui sert ses pages porte cette mesure dans son vérificateur.
  **`box-shadow` et `text-shadow` ne sont pas gratuits pour autant** : des ombres floues empilées sur chaque carte et sur chaque
  texte figent le défilement sous WebKit (ACME, 2026-12-16 : 6 ombres par carte, 8 par texte héritées de la racine ; page
  témoin de 60 cartes 11,8 → 61,8 images/s sans elles). La lueur d'un bloc qui se répète se cuit en image de 9 tranches
  (`border-image`, rendue une fois à l'export) ; un texte posé sur une carte blanche n'en porte pas (invisible : moins de 20 niveaux
  d'écart mesurés). **Une lenteur se corrige sur toutes les formes de l'effet** (`filter`, `box-shadow`, `text-shadow`), se mesure
  sous WebKit sur une page de chaque famille, et ne se dit réglée qu'après (2026-12-16 : `drop-shadow` seul corrigé et mesuré sous
  Chromium ; Voky : « je pensais que c'était histoire réglée, mais c'est pas réglé en fait »).
- **Un titre d'écran 1 brillant** : relief éclairé sur l'encre seule, pas sur le contour blanc (Voky, « 1a », 2026-11-28 : essai C,
  `commun.BRILLANT` chez ACME) ; un titre plat se corrige (`verifier-montage`, contrôle 3).
- **Des boutons brillants** (glossy) : dégradé vertical, reflet clair en haut, ombre de leur teinte, et la lueur blanche autour (Voky,
  2026-12-01 : « que les boutons doivent être glossy ») ; `commun.brillant` chez ACME.
- **Rien en double.** Un bloc qui résume ce que la page détaille juste en dessous se retire : une
  rangée de cartes au-dessus des panneaux des mêmes profils.
- **Les panneaux d'une même série ont la même taille** (profils, produits, portes, étapes), aucun plus grand qu'un autre
  (Voky, « 13b », 2026-11-20 : « doivent juste avoir une taille égale ») ; tenu au montage, en CSS, jamais écrit dans un prompt
  (« three panels of the same size » a donné trois colonnes, 4 Projets sur 4). Les tailles du décor n'en dépendent pas.
- **L'écran 1 présente, l'écran 2 détaille.** L'écran 1 dit à quoi s'attendre en défilant : titre,
  phrase, scène, et un bouton vers une autre page ou une invitation à défiler. Les éléments eux-mêmes
  (projets, profils, portes vers les autres pages) n'y sont pas, pas même en rangée de cartes : ils
  vivent dans l'écran 2 (Voky, 2026-11-19, sur la page Projets).
- **L'écran 1 ne renvoie pas à lui-même.** Pas d'étiquette qui redit le nom de l'onglet, que l'onglet
  actif dit déjà ; pas de bouton vers la suite de la même page, mais une invitation à défiler, flèche
  vers le bas (« Faites défiler pour voir nos projets »). Un bouton mène à une autre page (Voky,
  2026-11-19).
- **Aucun nombre qui vieillit.** Un texte ne compte jamais une liste appelée à grandir : « Nos profils
  pour renforcer votre équipe », pas « Cinq profils… » ; « Les produits que nous avons imaginés »,
  pas « Trois produits… ». L'outil d'image compte de lui-même : le prompt le lui interdit
  ([PROMPTS-CODEX.md](PROMPTS-CODEX.md)). Les étapes d'une méthode ne sont pas une liste qui grandit.
- **Réplicable en anglais en changeant les textes** (Voky, 2026-11-19) : tout texte de l'interface est du vrai
  texte ; un groupe du décor qui porte un texte peint a son calque par langue.
- **Un pied minimal**, généré avec la page : seulement les liens obligatoires (« Mentions légales »,
  « Confidentialité », « Cookies »), petits, pris dans la scène, rien d'autre (Voky, 2026-11-19 :
  « le strict minimum qui invite à aller consulter les mentions légales »). Les images 2.1, 2.2 n'en
  ont pas ; la page entière le porte en bas.

## Ce qu'un prompt n'écrit pas

Ce qu'un prompt de feuille ou de page écrit, l'outil le peint à la lettre, sur toutes les propositions (lot 1 bis, 32 pages
refusées, 2026-11-20 : « T'as généré pour la landing page 12 fois la même chose ») :

| N'écrit jamais | Mesuré au lot 1 bis |
|---|---|
| un nom interne (« porte », « panneau », « bandeau ») : dire ce que fait le bloc (« a link to the page « Projets » ») | « door » : des portes en arche ou à battants, 12 accueils sur 12 |
| un exemple de forme (flèches, chemin, zigzag, grille) | « a process with arrows » : des flèches, 12 Votre logiciel sur 12 |
| un nombre (ni « ten characters », ni « 384 pixels », ni coordonnées), sauf ceux que Voky a voulus : les fantômes de l'écran 1, de un à cinq (ou le nombre qu'une page fixe : six pour Projets, son équipe) ; une série deux par ligne ; deux scènes de décor dans l'écran 3, à un cinquième de la largeur l'une de l'autre | « at most five ghosts » : cinq sur 20 écrans 1 sur 24 |
| une taille de panneau, « folds into one column » | « of the same size » : trois colonnes, 4 Projets sur 4 |

- Une rafale suivante ne resserre jamais le prompt pour passer un contrôle : ce que le montage corrige (fantômes clairs, ciel à
  2 L* ou moins, panneaux inégaux, barre, écarts entre groupes) se nomme au lot, il n'élimine pas. Seul un défaut de mécanique
  (gouttières absentes, taille, page qui ne suit pas sa miniature) ajoute une phrase sur cette mécanique.
- **Un prompt tiré d'un prompt validé se relit par diff, phrase à phrase, avant l'appel** : chaque phrase retirée est une règle
  retirée, à remettre ou à remplacer (2026-12-11, feuille de quatre exemples du Product Manager : sans « texts big and very readable » ni
  la phrase de la mascotte, textes petits et fantômes aux lunettes roses ; Voky : « tu lui as donné un mauvais prompt je pense »).
- Relecture avant l'appel : `grep -nwiE "doors?|panels?|bands?|arrows?|grids?|columns?|five|ten|pixels?|[0-9]+" <prompt>` ne rend
  que la phrase des fantômes de l'écran 1 (mots entiers : les couleurs #… ne sortent pas).

## Être créatif : le décor s'invente, il ne se recopie pas

- **La créativité passe en premier** (Voky, 2026-11-21 : « je mets en priorité la créativité, faut insister sur la
  créativité ») : le prompt de feuille l'écrit en tête (« Creativity comes first »), et entre deux propositions, la plus créative
  l'emporte (l'arbre dont les nuages portent les cartes, choisi parmi six feuilles). Chaque page invente sa feuille : aucune image
  ni aucune mise en page d'une autre page ne s'y joint (« faut que ça reste créatif et que ça ne s'inspire pas des autres pages »).

- **Le brief en entier dans chaque prompt de feuille et de page** : les six lignes du brief de style (README du design system,
  « Le brief de style »), mot pour mot en anglais, la phrase de l'illustrateur et celle des petites scènes partout
  ([PROMPTS-CODEX.md](PROMPTS-CODEX.md), § 6). Réduite à « vibrant saturated colors », la feuille de l'accueil est sortie bleue et
  turquoise, sans décor (Voky, 2026-11-21 : « elle est passée où toutes nos idées […] je vois que du bleu et du turquoise, mais je
  vois pas d'autres couleurs vibrantes »).

Voky, 2026-11-19, sur les pages entières de l'accueil et de Votre logiciel sur mesure : « t'as
vraiment été créatif […] je kiffe de ouf », « refais pareil la prochaine fois pour les prochains
travaux ». Ce qui a marché, à refaire à chaque image qui peint un décor :

  Chaque feuille d'écran les porte aussi : découpée par écran, la phrase de l'illustrateur et de la palette n'était restée que dans
  le décor de l'écran 3 et de la page (prompts relus le 2026-11-25, Voky : « il faut que tu vas regarder si tu as remis les mêmes
  instructions de style […] dans chaque écran »).
- **Le contenu se recopie, le décor s'invente.** Les images validées se joignent pour leur contenu
  seulement, et le prompt dit que leurs fonds sont des brouillons à jeter. Sans cette phrase, l'outil
  garde le décor de chaque image jointe à sa place : trois grues sur une même page (Voky : « pas du
  copier-coller »).
- **L'histoire de la page en une phrase**, pas une liste d'éléments : « a joyful workshop in the sky
  where we build custom software ». Une liste se recopie, une histoire s'invente.
- **L'outil en illustrateur** : « very creative, surprising, rich and vibrant, as a talented
  illustrator would paint it ».
- **Chaque élément une seule fois**, chaque sorte de groupe aussi (« Chaque groupe, une idée à lui »), et rien de
  l'écran 1 ne revient plus bas.
- **Une page animée, pas seulement décorée** : tout le long de la page, des petites scènes où les
  fantômes vivent le sujet de la page ou se reposent, scènes que l'outil invente seul, « beaucoup de choses à regarder », comme un livre d'images où l'on cherche des
  détails. Des objets posés seuls ne suffisent pas (Voky, 2026-11-19 : « que ça soit animé quoi, pas
  juste la déco »), et animé veut dire « animé, mais il y a un contexte » (même jour) : une fête, un
  voyage ou un loisir sans rapport avec la page se refuse. « Animée » est dans le brief de style
  d'ACME depuis ce jour, en anglais comme le reste : « Lively ».
- **Le décor se génère avec le contenu**, jamais seul : un fond sans contenu sort vide, faute de
  contexte (Voky).
- **Pas peur de l'espace sans texte en bas de page** : une scène calme et pleine de vie, qui donne
  envie de sourire, se regarde jusqu'au bout (Voky : « tant qu'il y a du contenu créatif agréable à
  regarder, et bien tranquille, ça passe »). La page se montre en entier.
- Un texte que l'outil peint dans le décor (une pancarte « Bienvenue dans l'équipe ! ») se garde s'il dit
  la page ; son groupe s'isole en calque et se génère dans chaque langue, texte traduit, le reste identique
  (Voky, 2026-11-19 : « isoler ce groupe d'éléments du décor et le générer juste en anglais »).
- Le pied sort sobre (trois liens sur les nuages) : c'est le strict minimum demandé ; le rendre plus
  joueur se demande en le décrivant comme une partie de la scène.
- Pour mesurer : gardés par Voky, un studio sur une île où des fantômes développent, un fantôme
  photographe et sa lampe, un fantôme qui dort sur un croissant de lune, des fantômes à valises qui
  entrent dans l'entreprise d'un client ; refusés, hors sujet, une montgolfière, un moulin, un château
  (Projets), une île de cristal (accueil), un train, un anniversaire, un rendez-vous amoureux, un
  peintre (Votre logiciel sur mesure).

## Une page plus haute qu'un écran

**Écran par écran, raccordés par une ligne de nuages, sans page entière** (Voky, 2026-12-13 : « cette technique de page entière
dessinée en grand […] j'ai envie qu'on arrête de faire ça et qu'on se contente juste de mettre la ligne de nuage […] on pourra juste
se concentrer sur un écran à la fois. C'est-à-dire l'écran 1, ensuite les différentes parties de l'écran 2, et ensuite l'écran 3 ») :
- L'écran 1 et l'écran 3 se font chacun depuis leur feuille de neuf ; l'écran 2 se monte partie par partie, contenu en HTML.
- Entre deux écrans, une ligne de nuages couvre la jonction (ACME : `commun.ligne_nuages`, contrôlée par `nuages.mjs`).
- L'écran 1 et l'écran 3 se reprennent en grand **sans interface peinte** (l'interface vient en HTML), et l'image se pose **entière**,
  comme la miniature choisie : jamais descendue ni rognée pour faire de la place au texte ; c'est le texte qui se resserre, à la place
  qu'il a dans la miniature (Voky, 2026-12-13 : « tu n'as pas mis le bas de la photo qu'on a choisi ? regarde la référence » : l'image
  descendue de 140 px perdait son tapis et ses poteaux). Avant de montrer, la miniature et l'écran monté côte à côte.
- L'image d'un écran se pose en fond CSS (`background`), pas en `<img>` : une `<img>` plein écran est une image posée pour
  `verifier-montage` (lueurs du titre, coupes), qui exclut alors toute la zone du titre de sa mesure.
- Le fond de l'écran 2 se compose (`composer-le-fond`) : ciel en couleur, trois nuages (`repeter-en-trois-formes`), les objets du
  sujet (`objets-du-champ-lexical`). Le contexte qu'apportait la page entière vient de la fiche de contexte (`fouiller-le-contexte`)
  et des objets du champ lexical.
- Ce qui suit (page entière 1920 × 3840, page en grand depuis les trois miniatures) reste pour mémoire et pour les pages déjà montées.

Le vocabulaire de Voky (2026-11-19, écran 3 le 2026-11-23) : **écran 1**, ce que le visiteur voit en arrivant ; **écran 2**,
le contenu qui vient en défilant ; **écran 3**, le bas de la page : les éléments du décor, la phrase de conclusion qui invite à
cliquer sur le bouton, puis les mentions légales. Jamais « premier écran », « partie du bas », « écran du haut » ni « du bas ».

```
 page entière, 1920 × 3840, une image par page
┌───────────────┐ 0
│ écran 1       │ son décor validé, gardé tel quel
├───────────────┤ 1080
│ écran 2       │ deux hauteurs d'écran, le contenu des images 2.1, 2.2
│               │ validées, sur un décor neuf d'un seul tenant
├───────────────┤ vers 2760
│ écran 3       │ éléments du décor indépendants, phrase de conclusion
│               │ et son bouton, puis les mentions légales
└───────────────┘ 3840
```

1. **Les écrans d'abord, une image 16:9 par hauteur d'écran** : l'écran 1, puis les images 2.1,
   2.2 de l'écran 2, chacune aussi dense que l'écran 1 et complète, générée avec l'écran 1 et l'image
   précédente jointes. Elles fixent le contenu et sa taille ; Voky les valide. Une image longue
   demandée d'emblée est composée comme une affiche, « comme si c'était du mobile » (Voky, 2026-11-19).
2. **Puis la page entière, contenu et fond ensemble**, 1920 × 3840 pour toute page : les écrans
   validés joints pour leur contenu seulement (une page refaite : sa miniature, puis la mascotte sans bras), l'écran 1 gardé avec son décor, et sous lui un décor
   neuf d'un seul tenant, inventé, où chaque élément ne sert qu'une fois et où rien de l'écran 1 ne
   revient ([PROMPTS-CODEX.md](PROMPTS-CODEX.md), § 5). Pourquoi : des images empilées montrent leurs
   coutures et répètent leur décor ; un fond généré seul est vide, il lui manque le contexte du
   contenu (Voky, 2026-11-19).
3. **Le montage** isole chaque groupe du décor de la page entière (skill `isoler-par-redessin` ; découpe au calcul de
   `decor-en-calques` en secours), compose le fond dessous en couches (`composer-le-fond` ; repeint au masque par
   `repeindre-le-fond` en secours), anime les groupes (`animer-en-gif`)
   et pose les vrais blocs dessus. L'artboard montre toute la page entière : la scène du bas
   se regarde, le pied la termine (Voky, 2026-11-19). Un ajout se pose sur cette scène.
4. **Limites** : une image fait au plus 3 fois sa largeur et 3840 px. Bureau : 1920 × 3840, soit
   3,5 écrans. Mobile : une page de téléphone est 6 à 15
   fois plus haute que large, une seule image ne la couvre pas ; méthode à trancher avec Voky au
   moment du mobile.
- **Une page dont tout le contenu tient dans l'écran 1 n'a pas d'écran 2.**
- **Repasser une page montée aux tailles d'usage** (ACME, profils, 2026-12-10 et 11) :
  - Seul l'écran 2 d'une page longue change ; les écrans 1 et 3 sont de la vitrine et gardent leurs grandes tailles
    (Voky : « l'écran numéro 1, c'est des écrans de landing page […] On retaffe que les écrans 2 »).
  - Jamais réduire la page peinte d'un bloc : ça donne une colonne étroite de mobile (Voky : « c'est comme si tu as fait un truc du
    style mobile »).
  - Un écran de 1 080 px par groupe de parties, choisi par Voky sur la maquette basse fidélité (Voky, 2026-12-11 : « on scrollera par
    chapitre […] Je t'assure que ça rentre », « il faut juste réduire un peu les espaces ») : jamais une partie par écran d'office, jamais un
    défilement continu. La maquette porte les vrais textes ; on ne joue que sur le blanc, jamais sur les tailles ; un texte à côté d'une
    vignette se centre en hauteur sur elle. Profil pilote : 4 écrans pour 8 parties.
  - Seul le bureau se refait : le mobile garde sa version actuelle, qui s'adapte déjà bien (Voky, 2026-12-11 : « on va garder la
    version actuelle […] c'est juste le desktop qu'on est en train de refaire »). Un mobile tiré du bureau se fige avant.
  - Mesurer avant de proposer : une maquette filaire des vrais textes aux tailles d'usage, en grilles sur 1920 px, rendue dans
    Chromium, donne la hauteur en écrans. Profils : 8,6 écrans peints, 3,7 sans image, 4,3 vignette à côté,
    5,2 vignette dessus. Modèle : `acme-site`, `paillasse/essai-polices/mesure-agent/` (non suivi).
  - Mesurer aussi le format (largeur ÷ hauteur) et la taille de chaque illustration et GIF avant de choisir les vignettes : profils,
    157 images de 0,5 à 8, toutes plus grandes que leur vignette.
  - **La maquette filaire fixe les places, jamais l'habit** (Voky, 2026-12-11 : « Je ne vois pas d'étiquettes […] les mêmes notions
    de couleur […] la notion de décor ») : au montage, titres en plaque, pastilles, couleur de la série, flèches, puces et décor de la page
    se gardent ; avant de montrer, le contrôle « thème de la page » (`verifier-montage`, `theme-de-la-page.md`) par un agent neuf.
  - **Une illustration se génère au format exact de sa place** (Voky, 2026-12-11 : « tu vas pas mettre du 16:9 dans un carré. Il
    faut que tu remplisses carrément l'espace blanc ») : la place remplit d'abord le blanc de sa carte en CSS ; un agent la mesure dans
    Chromium (largeur × hauteur) ; la taille d'appel garde ce format à 0,5 % près, côtés multiples de 16, au moins le double de la
    place, dans les limites de l'API ; une place au-delà de 3:1, ou dont la hauteur suit le texte (à remesurer par langue), se dit avant
    l'appel. Modèle : `acme-site`, `paillasse/ecran2-chapitres/maquette/` (`mesure-places.mjs`, `construire-places.py`).
- La page entière se régénère à neuf (jamais par retouches) quand son contenu change ou dépasse la réserve, ou quand Voky veut voir le décor
  autour d'un ajout.
- Limites de `gpt-image-2.6-sunburst`, mesurées les 2026-11-18 et 19 : côtés multiples de 16, bord de
  3840 px au plus, forme de 3 pour 1 au plus, entre 655 360 et 8 294 400 pixels. À remesurer si le
  modèle change.

## Avant la première page

- Formats : bureau **1920 × 1080** et mobile **393 × 852** ; pas de tablette (Voky, 2026-12-05).
- Une **référence bureau** par page, dans `references/` du projet. S'il n'y en a pas, la faire
  générer par Codex depuis le brief de style de Voky et le logo ([PROMPTS-CODEX.md](PROMPTS-CODEX.md)).
- Un canevas Claude Design et un fichier d'état qui note l'adresse du canevas et, pour chaque image
  déposée, son identifiant et son fichier local ([ARTBOARD.md](ARTBOARD.md)).
- Un **rendu local** qui capture un artboard à un format, sert ses images depuis l'état et refuse
  débordement, police manquante et image cassée. Dans `acme-site` : `npm run refonte:rendu`
  (`app/scripts/refonte-rendu.mjs`) ; ailleurs, repartir de ce script.

## Le rangement, dans le dépôt du projet

Chaque image a une place, et une image qui ne sert plus se supprime.

```
<projet>/
├── references/
│   ├── <page>.png, <page>_2-1.png, <page>_mobile.png…   ce qu'on reproduit (écran 1, images de l'écran 2)
│   ├── sources/        l'original PNG de Codex de chaque image servie (image à part, décor)
│   └── README.md       une ligne par image : à quoi elle sert, son prompt
├── <maquette>/prompts-images/    un .txt par image gardée
├── <maquette>/medias/            les WebP que les artboards servent
└── paillasse/…/gen/              sorties brutes de Codex, non suivies par Git
```

- Une image **gardée** : son original dans `references/` ou `references/sources/`, son prompt à côté,
  sa ligne dans le README, le tout committé avec la page.
- Un **essai remplacé** : son dossier de sortie, son prompt et son aperçu se suppriment aussitôt.
- *Fini : chaque `generated.png` restant a une copie suivie (`cmp`), et rien d'autre ne traîne.*

## Les étapes, pour une page

Chaque étape finit sur son critère. Le bureau d'abord, en entier.

1. **Lire la référence.** Classer chaque chose visible : décor (ciel, nuages, bâtiments, personnages
   de fond), image à part (mascotte, icône, logo d'une carte), ou balisage (barre, titres, textes,
   boutons, cartes). Relever aussi ses effets : l'arc du titre, chaque lueur externe. *Fini : chaque
   élément visible a sa classe, chaque effet est noté.*
2. **Faire générer les images à part** par Codex, une image par élément, sur fond transparent, le
   logo et la référence joints ; un élément tiré de la page validée : skill `isoler-par-redessin` (Voky, 2026-12-08). *Fini : chaque image a été regardée sur un fond coloré, son contour
   est net, elle est convertie en WebP et déposée sur le canevas.*
3. **Tirer le décor de la référence** (de l'écran 1 et de l'écran 3 pour une page plus haute qu'un écran ; plus de page entière depuis
   le 2026-12-13, « Une page plus haute qu'un écran ») :
   Codex ou l'API retire l'interface et la mascotte de la référence et
   laisse la scène à sa place. *Fini : posé contre la référence, le décor a ses éléments aux mêmes
   endroits.*
4. **Relever les mesures** sur la référence : repère de conversion de l'image vers le format, boîte
   de chaque bloc, rôle de chaque texte (sa taille d'usage, « Les règles de Voky »), contour utile de chaque image.
   *Fini : chaque bloc a sa position et chaque texte son rôle, relevés et non estimés.*
5. **Monter l'artboard** à ces mesures ([ARTBOARD.md](ARTBOARD.md)).
6. **Boucler** : rendre, comparer, regarder, corriger. Noter à chaque passe ce qui différait.
   *Fini : superposable, les points de « Ce que chaque page porte » tenus ; les écarts restants
   tiennent en une liste que Voky lira.*
7. **Mobile** : envoyer la **capture du bureau fini, telle quelle, personnages compris**, à l'API (genre `page`, 784 × 1696 pour
   393 × 852), avec le logo et la référence des personnages pour leurs traits ; l'écran 1 puis chaque image de l'écran 2. Le prompt
   demande une **adaptation fidèle** : chaque élément, chaque personnage, chaque pose, geste et détail gardé, rien ne se perd, rien
   ne s'ajoute, seules les places et les tailles changent (Voky, 2026-12-14 : « tu laisses les deux ours en bas et tu génères la
   version mobile et c'est ensuite plus tard qu'on va les enlever » ; « aucun détail ne doit se perdre ») : personnages effacés de la
   capture, kumo les a vus revenir debout, sans leur geste du bureau, et une fois à la place du logo ; modèle :
   `prompts.prompt_telephone` de kumo. Une page peinte posée telle quelle (une connexion) sert directement ; une page montée sert
   de modèle de disposition, ses éléments du bureau reposés à leur rapport aux personnages. La ranger dans
   `references/<page>_mobile.png`, `<page>_mobile_2-1.png`… ; refaire les étapes 3 à 6 sur ces références. *Fini : deux artboards
   superposables à leurs deux références.*
8. **Livrer** : passer les contrôles du projet (rendu, mots interdits, tests), publier sur le
   canevas, envoyer à Voky chaque comparaison finale, lister les écarts, appeler `PushNotification`.

## Les outils

| Geste | Commande |
|---|---|
| Une image par Codex | `scripts/generer-image.sh <prompt.txt> <dossier neuf> [références…]` : le voile d'alpha de Codex (1 à 15 sur toute la toile, plein à 240-254) y est retiré par `scripts/nettoyer-alpha.py`, l'original en `generated-brut.png` |
| Une image par l'API (une page ; un élément quand Codex est fermé) | `scripts/generer-image-api.sh <prompt.txt> <dossier neuf> <taille> --genre=<genre> --destination=LxH [--essai-rate=<dossier>] [--transparent] [références…]` (vérifié avant l'envoi : `verifier-appel.py`) |
| Référence contre capture | `scripts/comparer.sh <référence> <capture> <sortie.png> [cote\|pile] [l:h:x:y]` |
| Taille d'un texte | `node scripts/mesurer-texte.mjs <mesures.json> "<adresse Google Fonts>"` |
| Contour d'une image détourée | `scripts/contour-alpha.sh <image>…` |
| Teinte posée sur le ciel seul | `uv run -q --with Pillow --with numpy python scripts/teinter-ciel.py <page.png> <ciel #hex> <sortie.png> <teinte #hex>` |
| Feuille de neuf miniatures coupée à ses gouttières (code 1 sans deux gouttières dans chaque sens) | `uv run -q --with "Pillow>=10.1" --with numpy python scripts/decouper-feuille.py <feuille.png> <dossier> [--egales]` : `miniature-1.png` à `-9.png` (de gauche à droite, puis de haut en bas), `feuille-numerotee.png`, à envoyer à Voky, et `rangee-1.png` à `-3.png`, pour la regarder rangée par rangée (jamais en moitiés : la rangée du milieu y est tranchée, Voky, 2026-11-21) ; signale des rangées de hauteurs inégales |
| Écart entre les groupes du décor | `uv run -q --with Pillow --with numpy --with scipy python scripts/ecarts-groupes.py <décor.png> [y0]` |

Les scripts lourds (`teinter-ciel`, `decouper-feuille`, `ecarts-groupes`, `nettoyer-alpha`, `comparer`, `contour-alpha`) réservent
leur mémoire et se mesurent d'eux-mêmes au registre des pics (`creneau :` sur stderr) : [reference/memoire.md](../../reference/memoire.md).

Les prompts qui ont marché, et ce que Codex fait de travers : [PROMPTS-CODEX.md](PROMPTS-CODEX.md).
Le relevé, le montage et leurs pièges : [ARTBOARD.md](ARTBOARD.md).
