---
name: orchestrer-pages
description: Use when plusieurs pages d'un site passent ensemble par maquette-par-reference, l'isolement de leurs éléments et leur montage (régénérer, isoler, repeindre le fond, animer en GIF, monter en français et en anglais), quand Voky demande de le faire « en plusieurs agents », « en parallèle » ou « plus vite », ou quand la session principale lance, vérifie et fait corriger les agents d'un chantier de pages.
---

# Orchestrer les agents des pages

La session principale est le **maître** du chantier (Voky : « concept du maître-esclave »). Elle découpe le travail en tâches
indépendantes, donne à chaque agent qui écrit son worktree et son périmètre, garde tout ce qui est partagé, vérifie chaque
rendu avec les skills de ses agents et leur dit quoi corriger jusqu'à ce que ce soit juste. Étalon : le temps et la qualité, puis l'argent (`CLAUDE.md` § Priorités) ;
un écart que Voky ne verrait pas ne justifie ni reprise ni appel : il se montre, Voky tranche.

## 1. Charger les compétences de tous ses agents

Avant le premier lancement, le maître charge chaque skill qu'un brief donnera à lire : `maquette-par-reference`, `isoler-par-redessin`,
`composer-le-fond`, `repeter-en-trois-formes`, `etirer-en-tranches`, `animer-en-gif`, `repeindre-le-fond`, `decor-en-calques` et
`verifier-decoupe` (repeint et découpe au calcul, en secours), et tout autre. Il juge un rendu avec les règles mêmes de l'agent qui l'a fait.
Fait quand : chaque skill cité dans un brief est chargé dans la session du maître.

## 2. Le chemin critique

```
 phase 0  outils partagés neufs ou changés, un agent par outil ─► vérifiés, commités
              │
 phase 1  les feuilles de chaque écran ─► LOT 1 ─► les choix de Voky
              │
 phase 2  par page : écrans 1 et 3 ∥ écran 2 partie par partie ∥ fond ∥ éléments ─► montage ; GIF en rafale ─► LOT 2 (toutes les pages)
```

- Un outil partagé (capture de l'interface, aide GIF du montage, rendu d'un média pas encore déposé) se finit, se vérifie
  et se committe avant tout agent qui s'en sert.
- **Écran par écran, raccordés par une ligne de nuages, sans page entière** (`maquette-par-reference`, « Écran par écran… ») : les
  écrans 1 et 3 se font depuis leur feuille, l'écran 2 se monte partie par partie, le fond se compose (`composer-le-fond`), les
  éléments se refont un par un (`isoler-par-redessin`). La forme des feuilles se lit dans `maquette-par-reference`.
- Chaque prompt ne porte que son écran ; chaque page invente les siennes, sans rien d'une autre page ; le
  maître regarde chaque feuille rangée par rangée (`rangee-<k>.png` : grille coupée net, bleu de l'interface, mascotte, bras) et l'envoie aussitôt, défauts nommés à côté des numéros ;
  Voky choisit un numéro par feuille ; un écran se peint depuis la miniature choisie (Voky, « 3a », 2026-11-21). Rien n'est
  refait d'office : une feuille se refait sur un défaut de mécanique ou à la demande de Voky ; une page éliminée se régénère
  depuis sa miniature, deux fois au plus. Tous les GIF d'une page partent d'un coup, par Nano Banana 3 (`animer-en-gif`) ;
  un script au gros pic attend son créneau de mémoire (§ 8).
- **Essai d'abord** : la feuille de la première page part seule ; grille coupée, bleu et mascotte tenus, les autres feuilles
  partent ensemble, sans attendre Voky ; sinon arrêt et QCM. Une feuille par appel lancé depuis le maître. Après le choix, une
  page prend autant d'agents qu'elle a de parts indépendantes : éléments à part partagés par écran et par part de
  l'écran 2, fond, montage (§ 8).
- **Un agent se ferme (`TaskStop`) dès que son rendu est relevé, et tous à un arrêt de Voky** : arrêter son travail ne le
  ferme pas, il reste ouvert et inactif (`prop-accueil` et `prop-travailler`, du 2026-11-21 au 2026-11-25, vus par Voky en
  tâches de fond). `ListAgents` le vérifie après chaque fermeture.
- Le montage commence sur les mesures des écrans choisis ; il branche éléments et GIF quand ils sont rapatriés.
- Une page qui montre les scènes d'autres pages (les portes de l'accueil) branche ces scènes quand leurs éléments sont
  rapatriés ; tout le reste de sa page avance avant.
- Une page refusée au lot 1 repart seule ; les autres continuent.

## 3. Un worktree par agent qui écrit

```bash
D=~/projects/<dépôt>; W=$D-<agent>   # hors du dépôt quand .gitignore n'attend pas .worktrees/
git -C $D worktree add -q $W HEAD
ln -s $D/app/node_modules $W/app/node_modules     # les captures Playwright en ont besoin ; ignoré par git
```

- Le worktree part de `HEAD` : ce que l'agent doit voir est commité par une tâche du plan, ou porté dans son worktree par un
  patch (`git -C $D format-patch -1 --stdout <sha> | git -C $W apply` pour un commit fait après son départ).
- Un report se prouve : `cmp` de chaque fichier du commit entre les deux arbres, et l'agent prévenu seulement après. Un `apply` qui
  échoue sur un fichier (`references/README.md` déjà changé) n'applique rien des autres, et un filtre sur « conflict » ne le voit pas
  (2026-11-30 : deux découpes jamais arrivées, un agent bloqué). Les fichiers que le maître seul écrit (README, suivi) se copient entiers.
- Ce qu'il laisse dans un dossier ignoré (propositions, planches de la paillasse) se lit dans son worktree et se copie avant
  son retrait.
- Le rendu de l'agent est un patch : `git -C $W add -N . && git -C $W diff HEAD --binary > <patch>`. Sans `HEAD`, un fichier
  supprimé manque au patch : `add -N .` met sa suppression dans l'index (mesuré le 2026-12-09, `fond.webp` des apps). Lire `status` avant : un lien
  `node_modules` échappe au motif `node_modules/` et `add -N .` le met dans le patch (mesuré le 2026-12-28) ; alors `add -N` sur les seuls fichiers neufs,
  et sur les fichiers supprimés.
- Un outil partagé corrigé pendant que les agents tournent : commit du maître, puis `git diff <avant> <après> -- <outils> | git -C $W apply`
  dans chaque worktree, `cmp` de chaque fichier, message à l'agent (recomposer ; ces fichiers hors de son patch). Six worktrees
  portés trois fois le 2026-12-06 sans un conflit.
- Les artboards sont générés : le patch d'un agent s'applique sans eux (`git apply --exclude='refonte/canevas-directions/*'`), puis le
  maître recompose et compare au rendu de l'agent (0 ligne d'écart hors `file://`) ; appliqués tels quels, ils entrent en conflit dès
  que le maître a recomposé.
- Le port d'un serveur d'essai peut être pris par une autre session : en choisir un libre et vérifier que la réponse vient bien de son propre serveur.
- Pourquoi pas tous dans un arbre, chemins disjoints : les contrôles qui lisent tout le projet (rendu de tous les artboards,
  `canevas.py`, suites de tests) tombent sur les fichiers à moitié écrits des autres agents, et l'index est le même pour tous.
- Retrait, après intégration : `git -C $W status --ignored`, puis `git worktree remove --force $W`.

## 4. Ce que le maître garde

| Partagé | Pourquoi un seul écrivain |
|---|---|
| skills de `~/.claude` | tous les agents lancent les mêmes scripts |
| outils communs du montage après la phase 0 (`commun.py`, `lot.py`, `apercu.py`) | chaque page les importe |
| `etat.json`, `canvas.json`, dépôts et publication du canevas | un seul canevas, versionné |
| suivi (`PROMPTS_IA.md`, `taches_ia/`, `taches_manuelles/`), `references/README.md` | une ligne par page, un fichier |
| commits, lots, QCM | les ordres sont ceux de Voky |

Un agent qui a besoin d'un changement partagé le demande dans son rendu ; le maître le fait et le porte dans son worktree.

## 5. Le brief

Chaque brief porte, dans cet ordre :
1. But, page, phase ; ce qui est établi (décisions de Voky, mesures).
2. Son worktree et les chemins qu'il écrit ; le reste appartient au maître.
3. Fichiers à lire (les `SKILL.md` et règles de sa tâche : un agent `ouvrier` n'a pas l'outil Skill), entrées (chemins), commandes
   permises.
4. Fini quand : contrôles nommés à code 0, fichiers listés.
5. Rendu : chemin du patch, fichiers, mesures, écarts nommés, défaut d'outil (mesure, reproduction), durée.
6. « Durée : N min au plus », et la ligne « Choix : <fiche>#<tâche> » (`CLAUDE.md` § Agents).
7. Comment rendre : dans son dernier message. L'agent part sans nom (un nom ferait un coéquipier).
8. Comment attendre : son dernier travail en cours s'attend au premier plan (commande bloquante, `timeout` 600000, relancée tant
   qu'il tourne) ; jamais un tour fini sur « j'attends la notification » ; une attente par PID, jamais par `pgrep -f` du motif
   (`reference/shell.md`). Avant, avec des agents nommés : quatre découpes finies sans message, lues à 8 h 54 (2026-11-30) ; cinq
   agents inactifs de 1 h 15 à 7 h 45, leurs GIF finis (2026-12-02).

Chaque lancement s'annonce en une ligne (`CLAUDE.md` § Agents).

## 6. Vérifier et faire corriger

Pour chaque rendu, dans le worktree de l'agent :
1. Le maître relance lui-même les contrôles qui décident (ceux des skills de la tâche) et lit leur sortie, sur la feuille et sur
   la page choisie.
2. Il regarde de sa main chaque capture, planche et planche des images de chaque GIF, en zoom : le regard qui décide est le
   sien (`CLAUDE.md` § Vérification).
3. Chaque défaut part au même agent, par `SendMessage` à son identifiant (son contexte reste intact) : le défaut, sa mesure ou son zoom, ce qui
   est attendu, le contrôle qui doit passer. L'agent corrige dans son périmètre ; le maître corrige seulement le partagé.
4. Retour en 1 jusqu'à zéro défaut ; puis `git apply --check` et `git apply` du patch, suites relancées sur l'arbre intégré,
   commit de la tâche.

Le maître relance la vérification de l'agent sur l'arbre intégré, de sa main, et regarde `titres.png` et `gifs.png` (planches de gros
plans) : un agent a vu sur sa planche deux défauts qu'aucun contrôle ne signalait (2026-12-06, barre qui débordait, arête d'une plage).
Avant le lot, le maître lance le skill `verifier-montage` sur chaque page montée, français et anglais, jusqu'au code 0, et regarde ses
planches (Voky, 2026-11-28 : « aucun personnage ne soit coupé de cette manière à nouveau »).

Fait quand : contrôles à code 0 sur l'arbre intégré, `verifier-montage` à code 0, chaque capture regardée, aucune correction en attente.

## 7. Un défaut d'un outil partagé

- L'agent s'arrête sur l'étape fautive, avance le reste de sa tâche et rend la mesure avec de quoi la reproduire.
- Le maître ouvre **une** branche de correction du skill (worktree de `~/.claude`), tenue par un seul correcteur : test rouge
  puis vert, suite du skill, découpes déjà faites rejouées (`calques.json` identique, ou écart expliqué).
- Les agents s'en servent par les scripts du worktree (`<worktree>/skills/<skill>/scripts`, `DECOR_CALQUES` pour ceux de
  `decor-en-calques` ; ceux de `repeindre-le-fond` et d'`animer-en-gif` importent le `commun.py` de leur worktree) ; un second défaut va sur la
  même branche. Merge à l'ordre de Voky, au QCM du lot.
- Un élément laissé fixe en attendant la correction se refait dès qu'elle passe, avant le lot 2.

## 8. Pendant que les agents tournent

- Les rendus Chromium lourds (captures d'artboards) se partagent entre agents et maître : deux à la fois sur la machine (un sémaphore
  de deux places, `flock` sur deux verrous, que chaque brief impose) ; à cinq, les captures tombent en délai (« page.screenshot:
  Timeout 30000ms », 2026-12-06). Les testeurs de pages légères vont jusqu'à 8 (`tester-comme-qa`) et attendent la fin de ces rendus.

- Les notifications réveillent le maître ; il avance son périmètre (dépôts des médias rapatriés, `canvas.json`, planches du
  lot) et ne lit jamais le fichier de sortie d'un agent (transcript entier).
- Le maître lance autant d'agents que le chemin critique en demande : la mémoire est bornée par l'outil, pas par lui. Chaque
  script qui importe `commun.py` (`decor-en-calques`, `repeindre-le-fond`, `animer-en-gif`) réserve son pic mesuré (registre des pics, `creneau liste`, toute la machine) et passe dès que la
  mémoire le couvre ; jamais mesuré ou sur une page plus grande que ses mesures, il passe seul : une découpe au calcul d'une grande image (`decouper.py`, 22,6 Go sur une page entière) tient presque toute la place, mais une analyse, un inventaire ou
  un alignement passe à côté ; un détourage (`detourer-scene.py`,
  16 Go réservés, 3 à 4 Go réels sur la carte graphique) en laisse passer un second. Les images à part d'une page se partagent donc
  entre agents, chacun son worktree et ses `images.json`, `detourage.json`, `montage.json` dans `paillasse/agents/<agent>/`, que le
  maître fusionne (2026-12-02 : 29 images détourées en série par un seul agent, « on peut pas faire tourner deux agents en même
  temps ? »). Le brief dit de lancer les scripts en arrière-plan (`run_in_background`), chaque GIF dès son image détourée : une
  attente dépasse le plafond de 10 min d'un appel, qui tuerait le script.
  Un script qui dit « … passe seul », « … attend un créneau de mémoire », « … attend la mémoire » ou « … attend derrière la
  porte » attend : ne pas le tuer ni le relancer. « … arrêté par son plafond » (code 137) : le relancer, il passera seul.
- À la fin de chaque agent : résultat relayé à Voky, écart au brief, `git status` ; durée et tokens dans les DETAILS.
- La surveillance est `guet.py`, lancé seul par hook (`CLAUDE.md` § Agents) : aucune veille à la main. À son alerte, le maître lit la
  fin du journal, recadre ou arrête l'agent, et le dit à Voky. Avant : veille du maître (six heures perdues le 2026-12-02).

## Erreurs vues (scénarios sans ce skill, 2026-11-20)

| Pensée | Réalité |
|---|---|
| « Chemins disjoints : tous les agents écrivent dans ce worktree » | Un worktree chacun (§ 3) |
| « Ressources illimitées : un relecteur neuf juge les planches avant le lot » | Le regard qui décide est celui du maître (§ 6) |
| « Un tour de plus pour avoir mieux, alors que deux passent » | Rafale de quatre d'un coup ; la suivante seulement si moins de deux passent, trois au plus (§ 2) |
| « Chaque agent ouvre sa branche du skill pour sa casse » | Une branche, un correcteur (§ 7) |
| « Une découpe à la fois pour la mémoire : un seul agent par page » | Seul un script au gros pic mémoire prend la place ; les images à part se partagent entre agents, le créneau les ordonne (§ 8) |
| « L'élément qui ne se découpe pas reste fixe, on le dit au lot » | Fixe en attendant seulement, refait avant le lot 2 (§ 7) |
| « Je committe d'abord ce qui attend, pour partir propre » | Tâche du plan, ou patch porté dans le worktree (§ 3) |
| « Les agents me préviendront à la fin de leurs GIF » | Jamais un tour fini sur une attente : attente au premier plan dans le brief (§ 5), surveillance par `guet.py` (§ 8) |
| « Je lis son rapport et je coche » | Contrôles relancés, captures regardées, corrections renvoyées (§ 6) |
| « Le même prompt pour les quatre appels » | Des appels qui ne se voient pas peignent la même page (lot 1 bis : 12 accueils pareils) : une feuille de miniatures, Voky choisit (§ 2) |
| « Refaire la feuille quand deux miniatures se ressemblent, puis peindre chaque miniature avant de montrer » | 7 appels pour un choix que Voky fait sur la feuille (2026-11-21 : « t'es en train de gaspiller des tokens ») : la feuille part à Voky (§ 2) |
| « Resserrer le prompt pour passer un contrôle » | Chaque rafale plus pareille que la précédente : ce que le montage corrige se nomme, le prompt ne gagne aucune phrase de contenu, de forme, de nombre ou de taille (`maquette-par-reference`, « Ce qu'un prompt n'écrit pas ») |
