---
name: noter-les-blocs
description: Faire noter sur 10, par des juges neufs par écran (UI, ce qui se voit ; UX, ce qui se comprend ; esthétisme, ce qui est beau, seuil 7), chaque bloc d'un écran d'interface (en-tête, titre, panneaux, fenêtres, décor) d'après une grille écrite de 0 à 10, puis corriger jusqu'à plus de 7,5 partout avant de montrer à Voky. Use when une boucle de correction d'un écran d'application finit (maquette, artboard, page montée), avant de montrer un écran à Voky, ou quand Voky dit qu'un texte est trop collé, qu'un bloc peut être mieux présenté, qu'un bouton ne dit pas ce qu'il fait ou qu'il répète les mêmes remarques.
---

# Noter les blocs

Une application ou un site entier à réorganiser se juge d'abord par `juger-l-application` ; ici, un écran à la fois.

Voky (2026-12-12) : « c'est toujours moi qui te répète des trucs. Donc il faut un vérificateur autonome […] et c'est une fois
qu'on dépasse 75 sur 100 que là, tu me demandes mon avis ». Puis (2026-12-19) : « les agents ont tendance à écrire 70 sur 100
[…] on va rester sur 10 […] le but, c'est toujours de dépasser 7,5 sur 10 pour chaque juge […] un UI et un UX suffisent ».
Les contrôles mesurés (verifier, marges) disent ce qui est faux ; les juges disent ce qui peut être mieux, comme Voky le dirait.

## Un écran d'application se note d'abord avec `grille-application.md`

Voky (2026-12-29) : « chaque note de 0 à 10 n'est pas bien définie, à part juste parler d'erreurs visibles ». La note d'un écran entier est le nombre de « oui » sur dix questions
par rôle, tirées des écrans intérieurs de 22 applications connues (`normes-application.md`). Trois juges neufs par rôle, majorité par question : `python3 accord.py <dossier> <préfixe>`.
- **Mesuré le 2026-12-29** (8 écrans, 3 juges par grille) : l'ancienne échelle mettait 1 en beauté à un écran de Duolingo et 2 à un écran de leboncoin, contre 6 à notre liste de matchs, où
  la figurine couvre 5 % de l'écran. Ses juges s'accordaient (0,25 point d'écart) : **un accord ne prouve pas qu'une échelle est juste**, il faut aussi y passer des écrans qu'on sait bons.
- `grille-ui.md` et `grille-ux.md` servent ensuite à **lister les défauts à corriger**, bloc par bloc ; elles ne donnent plus la note d'un écran entier.
- Une question qui partage les juges sur plusieurs écrans se récrit ; une règle de Voky (textes centrés, 5 %, 10 choix) l'emporte sur une habitude des autres applications.

## Les deux juges et leurs grilles

- **Juge UI** (`grille-ui.md`) : ce qui se voit, une note par bloc. Les trois notes d'avant (espace, tailles, mieux faire)
  disparaissent : de 0 à 7, les manuels (tableau des tailles, règles d'air, 5 % de `marges.py`, rien de coupé ni mordu, texte
  centré ; un manquement plafonne à 6) ; de 8 à 10, « peut-il être mieux fait ? » en qualités vérifiables.
- **Juge UX** (`grille-ux.md`) : ce qui se comprend. Chaque bouton dit ce qu'il fait, un bouton « i » les décrit, l'utilisateur
  sait ce qui se passe et ce qui va se passer, états vides, d'attente et d'erreur expliqués, chaque signe a sa clé, aucune impasse.
- **Notes entières de 0 à 10, seuil plus de 7,5, donc 8.** Pas de demi-point : une note sans ligne écrite redevient la note
  moyenne qui ne dit rien. 7 = aucun défaut visible ; 8 = des qualités en plus, mesurées.
- Une grille se change dans son fichier, jamais recopiée dans un brief ; tout changement de grille repasse l'examen (plus bas).

- **Juge esthétique** (`grille-esthetique.md`, Voky, 2026-12-31) : est-ce beau, et est-ce à lui ? Trois juges neufs par écran entier, puis par planche de tous les écrans, application et site ;
  **seuil 7**. Il passe quand UI et UX sont à 8 ; ce qu'il fait corriger repasse devant eux.

## La boucle

1. Les contrôles mesurés d'abord, à zéro défaut (`verifier-montage`, `verifier.sh` du projet). Une note ne remplace pas une mesure.
   **La marge de 5 %** en fait partie (Voky, 2026-12-12 : « je veux qu'il y ait toujours un minimum de padding ») : chaque objet
   qu'on peut déplacer (titre, libellé, champ, bouton, carte) garde, de chaque côté, au moins 5 % du plus petit côté du cadre qui
   le contient (rectangle vertical : 5 % de sa largeur ; horizontal : de sa hauteur). Un script la mesure pour tous les objets,
   jusqu'au trait du cadre au pixel (kumo : `marges.py`), **sur l'encre d'un texte**, pas sur sa ligne (un titre de 22 px
   déborde sa ligne de 18), et **jusqu'aux bords clairs nets** (une barre rose sur du blanc), pas seulement les traits sombres
   (Voky, 2026-12-13 : le titre « super proche du haut de son cadre » passait, mesuré sur sa ligne au premier trait sombre) ;
   un signe posé à côté d'un texte (les cœurs d'un titre) est un objet comme un autre (« les cœurs bleus ils font partie aussi ») ; le juge regarde ensuite à l'œil (Voky, « 1a » : plutôt que trois
   agents par bloc qui listent, mesurent et jugent). Le cadre se lit dans la page (le plus proche parent peint ou bordé, la plaque
   du bloc, la fenêtre, la case d'une grille), pas sur l'image : mesuré au premier trait, « le cadre » devenait l'obstacle le plus
   proche, et l'exemple de Voky (titre à 3 px du trieur, onglets juste dessous) passait. Les voisins du même cadre ne sont pas son
   cadre : les rayons les traversent, leur écart reste au contrôle « texte qui touche un dessin ». Un bloc se place par la
   disposition (50 px), pas par les 5 %.
   **Les captures viennent de Playwright, sans export refait** (règle : `CLAUDE.md` § Agents, « Un test est proportionné ») : export 20 min,
   tour de juges 1 min 30 ; deux exports lancés pendant que les juges notaient ont été jetés (kumo, 2026-12-31). Un projet dont l'export est
   long porte son script de copie retouchée (kumo : `site/apercu-sans-export.py`). Le long d'un tour est la correction : liste courte, durée bornée.
2. La fiche de chaque écran : `noter-blocs.py <dossier vérifié>/<artboard>…` (kumo : `maquette/outils/`). Elle découpe chaque
   bloc (16 px autour), liste ses textes avec leur taille, les tailles hors de l'échelle du format et ses objets sous 5 %
   (`sous_5_pourcents`).
   La découpe automatique omet des blocs (écran 2, sommaire, onglets, étiquette) : comparer la fiche à la page entière avant de lancer les juges et la compléter (2026-12-25).
3. Deux juges par écran et par format, soit quatre pour une page : `juge-ui-bureau-<écran>`, `juge-ui-telephone-<écran>`,
   `juge-ux-bureau-<écran>`, `juge-ux-telephone-<écran>` (Voky, 2026-12-19 : « un juge UI mobile, un juge UI desktop, un juge UX
   mobile, un juge UX desktop ») ; chacun reçoit aussi la capture de l'autre format et note la cohérence dans sa grille (même
   contenu, mêmes boutons, mêmes fonctions), sans juge de cohérence à part. Tous simultanés, modèle et effort de leur
   rôle fixe (`sonnet`, effort `medium`, `sonnet`, effort `medium` ; description « Juge UI <écran> »,
   « Juge UX <écran> »), le brief ci-dessous avec sa grille ; le juge UX reçoit aussi les captures des états de l'écran qui en a (aide « i »
   ouverte, vide, attente, erreur) ; les blocs communs à plusieurs écrans (en-tête,
   titre, décor) se notent sur un seul. Il ne voit ni la conversation ni mes intentions : il juge l'écran comme Voky.
   **Seuls les blocs changés se notent** (Voky, 2026-12-13 : « on va juste changer le décor, donc t'as pas forcément besoin de revoir
   tous les éléments […] tu actives juste les juges dans les endroits qui ont été changés ») : la liste `<blocs à noter>` ne porte
   que les blocs dont le rendu a bougé depuis leur dernière note ; un écran dont aucun bloc n'a bougé n'a pas de juge.
   **Un changement global (tailles, police, couleurs communes) fait bouger tous les blocs : tout se renote**, chaque écran, fenêtre, aide et état
   (refus, attente), aux deux formats, avant de dire fini (Voky, 2026-12-26 : « faut relancer tous les juges ui et ux stp vu qu'on a changé toutes les
   tailles de polices non ? » ; seuls les deux écrans principaux avaient été notés, et une case sortait de 59 px de la fenêtre « Temps pour aller à la salle »).
   Toutes les captures données aux juges viennent de la même version : de vieilles captures mêlées ont donné de faux défauts le même jour.
   **Le juge reçoit aussi la page écran par écran**, comme un visiteur qui défile (Voky, 2026-12-27, « 122a ») : `ecran-<format>-<n>.png`, une capture par
   hauteur de fenêtre (1920 × 1080 et 393 × 852), prise en défilant, en-tête fixe compris. Le maître compte ces images avant de lancer : une page qui défile
   donnée par sa seule première image ne se note pas (2026-12-29 : 16 écrans dits « à 8 » dont les juges n'avaient vu que le haut). Il note les blocs, puis `écran par écran` : un titre séparé de ses
   cartes, un écran presque vide, un bouton trop loin de ce qu'il conclut. Un morceau découpé seul ne montre rien de cela.
   **Une note sous 8 n'autorise pas à réorganiser la page** : elle autorise la correction d'un défaut (air, centrage, coupe) ; une disposition déjà vue par
   Voky s'essaie en image et attend son code (étape 4).
   **Le même juge d'un tour à l'autre** (rappelé par `SendMessage` avec la nouvelle fiche, ce qui a été corrigé et les décisions
   ajoutées) : des juges neufs à chaque tour se contredisaient (cadre ôté, remis, ôté) et plafonnaient vers 70 sur 100 ; gardés,
   ils ont passé 75 sur 100 partout en trois tours (Voky, 2026-12-12 : « un juge unique pour un seul écran à la fois »).
   **Le 8 se confirme par un juge neuf, à l'aveugle** (Voky, 2026-12-27 : « Il a juste corrigé la première remarque du premier agent. Mais le 8 sur 10,
   on ne sait pas s'il est réellement atteint par un autre juge ») : le juge qui a demandé la correction la reconnaît et la note trop bien. Quand tous les
   blocs d'un écran sont à 8, un juge UI et un juge UX neufs renotent les blocs corrigés. Ils reçoivent la grille, les captures et les décisions de Voky,
   jamais les notes d'avant, ni ce qui a été corrigé, ni qui l'a demandé. La note du juge neuf compte ; sous 8, le bloc repart en correction (étape 4).
   **Fin de boucle : chaque juge nommé se ferme** (`TaskStop` par son nom), dans le passage qui rend le travail, et le rapport le
   dit ; des juges lancés par un sous-agent appartiennent à la session principale : `TaskStop` les refuse au sous-agent, qui les
   nomme dans son rendu, et le maître les ferme aussitôt (mesuré le 2026-12-18 : huit juges `juge-lj-*`) ; un juge gardé pour un tour suivant est nommé dans le rapport (Voky, 2026-12-18 : « Pourquoi il y a 10 tâches en cours ? » :
   dix juges `jugebase-*` ouverts depuis 13 h).
4. **Un meilleur style ou une autre présentation proposés par un juge s'essaient en image avant / après** (`classer-les-textes`, étape 3), bureau et téléphone : meilleur à l'œil,
   il s'applique (une disposition ou un niveau que Voky a déjà vus lui sont montrés d'abord) ; sinon il entre dans la liste « déjà écarté » du brief, pour ne pas tourner en rond.
   **Un essai se note avant d'être montré, à l'aveugle** : la version en place et chaque essai s'appellent « version 1, 2… » dans un ordre tiré au sort, et
   deux juges neufs (UI, UX) notent chaque version. L'essai le mieux noté se montre avec ses deux notes ; sous 8, on essaie d'abord ce que les juges
   proposent de mieux. Un essai qui note moins bien que l'écran en place ne se montre pas (2026-12-27 : onze essais montrés sans note, Voky : « La
   notation neutre d'un autre agent il dit que c'est à 8 ? » ; les premiers renotés valaient 6 et 7).
   Tout bloc sous 8 chez l'un des deux juges se corrige à la cause qu'il nomme, puis on reprend en 1. Un bloc à 8 ou plus garde
   ses remarques pour le rapport. Trois tours sans passer 7,5 : le dire à Voky avec les notes, pas boucler.
5. Montrer à Voky seulement quand tout est à 8 ou plus chez les deux juges neufs, avec le tableau des notes (bloc, note UI, note UX, la
   ligne de chaque grille appliquée).

## L'autre format

La cohérence bureau / téléphone a son skill, `accorder-les-formats` (Voky, 2026-12-30) : il passe avant les juges, qui reçoivent les choix du format de
référence comme décisions.

## Le brief du juge

Le même brief pour les deux juges ; seuls `<UI ou UX>` et la grille changent.

> Tu es un designer <UI ou UX> exigeant, sans lien avec celui qui a fait l'écran. Lis ta grille (`<grille-ui.md ou
> grille-ux.md>`) en entier, puis `<fiche.json>`, la page écran par écran (`ecran-*.png`, dans l'ordre) et chaque image de bloc (`image`), zoomées (juge
> UX : aussi les captures d'états jointes). Note chaque bloc de la liste `<blocs à noter>` sur 10 (juge UX : plus le bloc
> `écran entier`). Pour chaque bloc :
> 1. Relève chaque défaut de ta grille et classe-le : **grave** (on ne peut plus lire ou plus agir), **visible** (Voky le voit au
>    premier regard), **léger** (au zoom ou à la mesure). Chaque défaut dit où et de combien (px, rapport, libellé exact).
> 2. Compte-les, puis prends la plus haute ligne de l'échelle dont toutes les conditions tiennent. Pour 8 et plus, cite la qualité
>    mesurée qui la gagne ; sans elle, la note reste à 7.
> 3. Compare avant de donner 8 : chaque sorte de texte aux autres styles parmi les 21 (`~/.claude/regles/interface.md`), et le bloc à une autre
>    présentation. Un meilleur choix, ou une comparaison non écrite, arrête la note à 7. Déjà essayé et écarté, à ne plus proposer : `<liste>`.
> `sous_5_pourcents` et `tailles_hors_echelle` de la fiche sont des défauts visibles tant qu'il en reste. Ne regarde pas le code.
> Rends UNIQUEMENT ce JSON : `[{"bloc", "note": <entier 0 à 10>, "ligne": "<conditions de la ligne appliquée>", "comptes":
> {"graves", "visibles", "legers"}, "qualites": ["<qualité, mesure>"], "a_corriger": ["<gravité> : <défaut précis, où, de
> combien>"], "lecture": ["<ligne> : cru <rôle>, c'est <rôle>" (juge UI)], "non_vus": ["<état non vu>"],
> "styles": [<voir la grille>], "presentation": "<autre façon, la meilleure, raison>"}]`, sans complaisance : 8 veut dire « je le montrerais à un client sans rien dire ».

## L'examen du juge

Le brief se teste : `evals/` (privé, jamais publié) garde dix écrans figés, huit portant chacun un défaut déjà signalé par Voky,
deux sans défaut (les jumeaux), et leurs corrigés à part (`attendus/`, jamais montrés aux juges). Mesuré le 2026-12-16 sur
l'ancien brief sur 100 : 6/8 puis 7/8 après correction (`resultats/`). Les huit défauts sont des défauts UI : l'examen passe le juge
UI ; le juge UX n'a pas encore de cas (le premier à poser : « Lancer la nuit maintenant », 2026-12-19). Grilles sur 10 non encore
examinées (2026-12-19).
- **Quand** : après tout changement du brief ou d'une grille ; il mesure la non-régression sur des défauts que le brief nomme déjà.
- **Comment** : copier chaque `cas/<id>` trois fois dans des dossiers neutres du scratchpad (sans `evals/` dans le chemin) avec le
  brief et sa grille seuls ; 30 juges `medium` simultanés (~87 k jetons chacun) écrivent `rendu.json` ; rendus copiés en
  `resultats/<date>-tN/<id>-<k>.json`, puis `python3 evals/noter-examen.py resultats/<date>-tN`. Chaque « vu » et « raté » se
  relit à la main : le tri par mots se trompe dans les deux sens (relevé du 2026-12-16).
- **Nouvelle remarque de Voky sur un écran** : sa capture d'avant correction et sa fiche entrent en `cas/`, son corrigé en
  `attendus/` (phrase de Voky, bloc, mots, élément visé, jumeau = le même écran corrigé).
- Limite connue : c06 (libellé détaché de son bloc) ne se distingue pas de son jumeau, où « Plus de réglages » flotte déjà.

## Avant le premier tour : ce que les juges ont trouvé partout

Douze écrans d'application notés d'un coup (deux applications, 2026-12-23) : les mêmes défauts sur presque tous. L'auteur les
cherche lui-même avant d'appeler les juges, et le brief qui construit un écran cite cette liste.

- **Une carte a un titre qui se voit comme un titre** (H6 900), et ses autres lignes sont plus petites ou plus légères : lue sans la fiche, chaque ligne se dit
  « titre », « texte », « état » ou « note » sans hésiter (Voky, 2026-12-26, cartes « Tu as gagné chez … » toutes en H7).
- **Un bouton nomme son objet** : « Retirer Alex », « Masquer le code », « Envoyer mon signalement », jamais « Retirer », « Masquer », « Voir ».
- **Un même mot ne désigne pas deux objets** (« ton colis » : celui que j'envoie ou celui que je reçois ?), et deux écrans disent le
  même état avec le même mot (« en ligne » au tableau de bord, « en pause » dans la liste : contradiction).
- **Un renvoi nomme l'écran par son vrai titre** (« Profil, « Aide et contact » », pas « Aide », qui ouvre une autre fenêtre), et l'agent
  suit le chemin avant de l'écrire ; une consigne ne contredit pas l'état affiché ; un choix fait dit lequel, pas « 1 choisie » ;
  un bouton qui attend dit ce qu'il attend (2026-12-26, dix écrans).
- **Un état bloqué dit la même consigne en haut et au pied** ; un échec dit ce qui est sûr, ce qui ne l'est pas, et le geste suivant.
- **Un nom propre ne se coupe pas dans un bouton** (espaces insécables) ; plus long que le bouton, il passe au-dessus.
- **Titres de carte au niveau du titre de carte**, un tiers à la moitié de leur taille d'air dessous, plus au-dessus ; barres et liens
  d'une même rangée à la même hauteur à 360.
- **Le vide** : décor et phrase groupés et centrés dans la place libre, à 20 px au moins des bords.
- **La même graisse pour le même genre de texte, d'un écran à l'autre** (2026-12-26, dix juges, deux applications, 198 blocs sous 8 sur 551 au premier
  tour, presque tous pour ça) : bouton éteint, échec, liste vide, échéance, consigne, délai, étiquette. Le regard qui l'aurait vu : `grep` de chaque genre
  dans tous les écrans, avant les juges ; plusieurs agents par dossiers reçoivent cette table tranchée dans leur brief, pas après.
- **Deux tours, puis le juge neuf** : premier tour, correction par l'auteur, second tour par les mêmes juges, puis la note à l'aveugle de deux juges
  neufs (étape 3). Le brief de correction liste les refus déjà tranchés, sinon les juges les redemandent.
- **Un libellé changé casse les parcours réels** : chercher l'ancien texte dans `integration_test/`, `test/journeys/` et les autres
  dossiers de parcours dans le même passage (4 parcours sur 9 rouges pour ça seul), et comparer les textes en ramenant toute espace à
  une espace simple.

## Deux applications, deux sites, deux outils (FourthApp et FifthApp, 2026-12-26)

Environ 80 écrans d'application, 2 087 notes. Ce que l'auteur vérifie avant d'appeler les juges, car ils l'ont trouvé partout :

- **Une erreur dit sa cause et le geste suivant** ; pas de « Réessayer » quand le texte dit « Réessaie demain ».
- **Une attente a une phrase et une illustration**, et ses formes grises sont à la place exacte des vraies cartes.
- **L'aide « i » ne décrit que des boutons présents** dans l'état affiché.
- **Un bouton éteint garde sa taille, et sa raison est à côté de lui** ; une phrase d'état (compteur, « En ligne ») ne ressemble pas à un bouton.
- **Une confirmation qui efface ou retire met « Garder » en bouton plein** ; un seul bouton plein par écran.
- **Vide, erreur et réussite** : groupe centré en hauteur, décor dans les grands vides, un seul grand dessin.
- **Coupures** : « ? », « : », un mot seul, une date ou un nom composé ne commencent pas une ligne (espaces insécables).
- **Une donnée d'essai montre un cas possible** : la règle se lit dans la base, sinon le juge note une situation qui n'existe pas.

Pour conduire les corrections :

- **Deux cartes voisines** : même image, noms et valeurs à la même hauteur, le vide en bas de la plus courte. Étirer l'image ou centrer le
  texte de l'une crée le défaut suivant (trois allers-retours pour l'avoir demandé).
- **Une décision donnée au juge ne lève jamais une règle de Voky** (5 %, tailles) : un juge a passé à 8 une photo à 10 px pour 16 parce que je
  l'avais dite « décidée » ; il l'a signalé, la photo est passée à 18.
- **Un composant commun a un seul agent**, et tout écran qui l'emploie se recapture ensuite : un nom passé à la police des titres a fait
  retomber la boutique de 8 à 6.
- **La liste des corrections donnée aux juges se vérifie sur l'image** : une correction écrite mais pas branchée a coûté un tour.
- **Finir par compter les notes par script** (aucune sous 8), pas par les rendus.

## Seize correcteurs sur une application entière (32 juges, MyApp, 2026-12-26)

- **Photographier un site construit une fois**, servi par `vite preview`, jamais plusieurs serveurs de développement ni un correcteur par serveur : seize
  correcteurs avec photos et vérification des types en même temps ont saturé le PC (charge 137 pour 32 cœurs).
- **Une retouche s'essaie par style ajouté au site construit** (`page.addStyleTag`), sans reconstruire ; le maître contrôle types et essais une seule fois,
  tout réuni. Trois `tsc` au plus à la fois.
- **La moitié des défauts du second tour viennent des corrections du premier** : le correcteur regarde, avant de rendre, l'aide ouverte, l'autre format,
  360 px et l'allemand de chaque écran touché.
- **Les juges ne reviennent qu'une fois toutes les fenêtres photographiées** : une série coupée par sa durée a laissé 56 photos manquantes, et des blocs
  corrigés ont gardé leur vieille note.
- **Un libellé affiché et son nom lu à voix haute se changent ensemble** (« Choisir ce plan » s'annonçait « Choisir Auteur »).

## Un site entier noté d'un coup (68 juges, ACME, 2026-12-26)

- **Les captures d'abord, sûres, avant d'appeler les juges** : l'écran de chargement fini, chaque image chargée et décodée, mouvement réduit, sinon l'outil sort en
  erreur et reprend. PC saturé, 6 pages sur 23 étaient ressorties délavées ou sans images ; des juges ont noté 4 des cartes saines, un autre 8 des cartes qu'il ne
  voyait pas. Un état dans `non_vus` qui porte sur l'image même du bloc annule la note : reprendre la capture, puis faire renoter ce bloc seul.
- **Une capture pleine hauteur peut manquer une lueur peinte au défilement** : une lueur « absente » se vérifie dans la fenêtre, en défilant, avant de corriger.
- **Deux à trois captures à la fois**, pas cinq, quand d'autres sessions chargent le PC (`uptime` avant).
- **Un dossier de travail par juge** (`mktemp -d`) : le dossier temporaire est commun, un juge y a relancé le script d'un autre.
- **Aucun nom quand on en lance plus de vingt** (« Lock file is already being held ») : l'`agentId` suffit pour les rappeler (`subagents/*.meta.json`).
- **Le brief du second tour dit ce qui attend Voky** (texte, disposition, niveau H, décor) : défaut écrit `voky : ` et hors note. Le rapport dit alors combien de 8
  viennent d'une correction et combien de cette règle.
- **Chaque recadrage d'image demandé par un juge se regarde sur l'image entière** : trois corrections avaient montré le haut et coupé le visage en bas.
- **Un correcteur joue le contrôle de disposition de l'écran 1 avant de rendre**, et garde le même agent pour la dernière retouche : il connaît ses fichiers.

## Cinquante-cinq correcteurs réunis par patches (106 juges, MyApp, 2026-12-27)

- **Entre la réunion des corrections et les juges, le maître regarde une planche de TOUS les écrans, aux deux formats** (six écrans de bureau, dix de téléphone par
  image). Essais verts, trois défauts neufs s'y voyaient : un mot allongé (« Actions ») posé sur le message, une carte coupée sur ses deux bords, un
  dessin décollé de son titre dès qu'il passe sur deux lignes.
- **Les pièces communes (barre, fenêtre, message passager) d'abord, dans leur propre lot** : une page corrigée avant elles se recorrige.
- **Le correcteur ne touche pas aux fichiers de langues** : il rend ses mots en JSON (clé, langue, texte), un script les réunit, refuse deux valeurs pour une
  clé, une variable perdue, un tiret cadratin. 26 langues et 55 agents sans un conflit de fusion.
- **Le patch se prend dans l'arbre de l'agent (`git diff`), pas dans son rendu** : onze patches annoncés écrits n'existaient pas.
- **Un dossier par agent (`mktemp -d`), correcteurs compris** : cinq ont lancé le script d'un autre, l'un l'a appliqué dans le mauvais arbre.
- **Un mot plus long se vérifie dans sa boîte** : le brief demande, pour chaque libellé allongé, sa largeur et la place qu'il a.

## Une application, son outil et son site jusqu'au bout (FourthApp, 2026-12-27)

Trois passages de juges neufs par écran ; ce que le troisième trouvait encore :

- **Un même geste, un même mot, partout** : le mot tranché s'écrit dans une table donnée à chaque correcteur, puis un `grep` de l'ancien mot, essais, outils de
  capture et parcours compris (« Voir le motif » / « Lire la réponse », « adresse » / « enseigne »).
- **La raison d'un bouton éteint est juste sous lui, par une forme commune** : posée page par page, une page sur cinq n'en avait aucune.
- **Un bouton dit ce que la page d'après permet**, et un nombre dans un bouton dit de quoi (« 28 en attente », pas « 28 »).
- **Près d'une suppression ou d'un envoi, une phrase dit la suite** ; une consigne à lire avant d'agir est en 600, pas en 300.
- **Un écran allégé se brife avec ses cotes d'air** (kumo, 2026-12-29 : « Trouver un moment » passé de 12 à 7 choix, noté 5 et 6) : un seul pas entre groupes, 6 à 8 px
  entre un titre et ce qu'il annonce, l'air du dessous toujours plus petit que celui du dessus, pas plus de 90 px de vide nu (le dessin déjà présent s'agrandit), le haut du contenu
  ancré pour qu'il ne saute pas d'un état à l'autre. Un choix pris se voit à son remplissage, pas à la seule couleur de son contour.
- **Une date ne se coupe pas entre le jour, le numéro et le mois** : chaque fenêtre se photographie avec la plus longue (« Mercredi 30 septembre »), aux deux formats.
- **Une barre collée au bas du téléphone cache ce qu'il faut lire pour décider** : elle défile avec la page.
- **Une ligne à flèche sans dessin garde à gauche le même vide que la flèche à droite**, sinon son texte n'est pas au milieu.
- **Une confirmation ajoutée change l'état à photographier** : la série de captures se revoit dans le même passage.
- **Les captures partent après la fin de la reconstruction** : effacer l'ancienne sortie d'abord, sinon les premières images montrent l'ancien écran et font
  baisser des notes à tort (deux rubriques).

## Une page de présentation (SixthApp, 2026-12-29)

Voky : « J'ai pas l'impression qu'elle est 100% belle et qu'elle peut être mieux notée ». Chaque bloc valait 6 ou 7, la page entière 5 chez les quatre juges.
- **Un bloc neuf ou remplacé (un film à la place d'une image) fait repasser les juges avant de montrer la page**, avec une note `page entière` en plus des blocs.
- **Ce que l'auteur vérifie d'abord** : l'ordre de lecture (l'idée et la démonstration, les étapes numérotées sous un titre « Comment ça marche », le secondaire,
  l'invitation à télécharger en dernier, jamais les mentions) ; les titres descendent dans cet ordre (H2, H4, H5, H6), le secondaire n'est jamais plus gros que l'essentiel.
- **Une phrase d'état sans fond ni cadre** (« Bientôt sur… » en aplat arrondi se prend pour un bouton), et dite une fois, pas sur chaque carte.
- **Un écran d'application montré se lit** : avec son titre et une légende au-dessus, sur toute la largeur au téléphone ; la capture des juges montre un instant parlant.
- **Tous les titres de partie au même niveau, le même air entre toutes les parties**, et le sujet (« boîtes surprises ») nommé dès l'ouverture : quatre tours l'ont redit.
- **Le pied de page se vérifie comme un bloc** (trois juges, 2026-12-30) : nom de groupe un niveau au-dessus des liens, plus près de son premier lien que du
  groupe d'avant, rangées d'un groupe plus serrées que les groupes, colonnes de même largeur au bureau.
- **Mesurer les 5 % depuis le bord intérieur du cadre, par script, à 393 et à 360 px**, avant les juges : ils ont refusé un titre à 16,5 px pour 17,4.
- **Les captures du téléphone en densité 2** : en densité 1, un juge mesure à 3 px près et refuse à tort.
- **S'arrêter quand les juges neufs se contredisent** (légende dessus ou dessous, trois faits en lignes ou en colonnes) : ce qui reste est un choix de Voky.

## Pièges

- Le juge note l'image, pas l'intention : chaque décision de Voky (contrôles compacts, échelle des tailles, lueurs du style
  maison, ordre de l'en-tête, contraintes d'un dessin) se liste dans le brief sous « ne les note PAS comme défauts », sinon il la
  note à chaque tour (kumo, 2026-12-12 : 44 px tactiles et tailles réclamés contre l'avis de Voky). Le brief commun s'écrit
  une fois dans un fichier, chaque agent reçoit seulement sa fiche et ses blocs.
- Un bloc commun (en-tête, titre, décor) se note sur un seul écran ; ses défauts se corrigent pour tous.
- Les tailles se lisent dans la variable CSS du format (une seule source, `montage.css` à kumo), jamais recopiées dans le brief.
- **La correction demandée par un juge se compare aux demandes de Voky dans `PROMPTS_IA.md` avant de partir** : un juge voulait couper en deux
  la puce que Voky a voulue sur une ligne (ACME, Recrutez, 2026-12-27).
- **Trois passages de juges neufs au plus par partie, puis on s'arrête** : un défaut resté visible qui touche un niveau, un mot ou une
  disposition déjà vus par Voky devient un essai en images à son choix, pas un quatrième passage (même jour : dix parties sur onze finies
  ainsi ; deux juges neufs s'écartent d'un point sur la même image).
- **Un juge voit aussi les défauts du décor, hors de sa partie** : un trait d'un pixel « léger » se zoome, il peut être un vrai défaut de la page
  (même jour : deux moitiés de nuage en miroir, joint visible à 8 largeurs sur 14 ; 4 px de recouvrement au lieu de 1).
