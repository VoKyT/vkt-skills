---
name: tournee
description: Traiter seul, en maître, une liste de demandes de Voky : toutes les questions d'un coup au début, un agent par tâche, le travail réuni par un programme (`tournee.py`) avec un contrôle, la fin tenue par un verrou, puis un rapport. Use when Voky donne plusieurs demandes d'un coup et part (« fais ces 6 demandes »), quand une tournée est ouverte et que la session doit dérouler `suivantes`, ou quand Voky demande où en est une tournée. Boucle sans fin : à n'allumer que sur son message.
---

# Tournée : la liste de demandes

Voky répond une fois au début, puis lit un rapport. Le programme `~/.claude/bin/tournee.py` tient l'état, crée les copies de travail, réunit,
contrôle et verrouille la fin ; **il ne lance aucun agent : c'est toi, le maître**. Conception : `docs/superpowers/specs/2026-12-20-tournee-liste-et-boucle-design.md` ;
décision : ADR 0021 ; vocabulaire : `CONTEXT.md` § Tournées.

```
 liste ──► à faire ─► en cours ─► rendue ─► relue ─► réunie ─► testée (si écran)
                         ▲           │ défauts   │ conflit ou contrôle rouge
                         └───────────┴───────────┘            de côté (attend Voky)
```

## Ouvrir (quatre pas, avant tout agent d'exécution)

1. **Relever** : un agent en lecture seule par demande relève les faits et les questions, tous ensemble.
2. **Couper** : écris `liste.md` (dans l'état, `~/.local/state/tournees/<nom du dépôt>/` ; une fois la tournée d'avant fermée, sinon
   `fermer` l'archive). Un titre de tâche s'écrit `### <nom> : <titre>`, toujours avant `## Choix des agents`. Par demande : l'intention dans les mots de Voky, puis ses
   tâches. Une tâche tient en un passage d'agent (20 min au plus), porte des critères qu'on peut voir passer et dit après quelles tâches elle
   vient. La liste tient lieu de spec et de plan. Une demande trop grosse pour elle se dit au QCM et sort de la tournée.
3. **Un seul QCM de départ**, dans le tchat (`CLAUDE.md` § Mes questions) : les choix de chaque demande, les pages « qui comptent », et, pour un
   travail répété sur des semblables, « je fais le premier et les autres attendent ton regard » (recommandé) ou « je fais tout ».
4. **Écrire et ouvrir** : les réponses entrent dans la liste ; un `relecteur-de-plan` la conteste une fois ; l'analyseur (`choisir-modele`)
   écrit le tableau des choix (une fois, puis une fois par vague) ; puis `python3 ~/.claude/bin/tournee.py ouvrir <dépôt> <slug>` et
   `python3 ~/.claude/bin/tournee.py ajouter <dépôt> <liste.md>`.

Les scripts du projet, dans `<dépôt>/.claude/tournee/`. Ils se lisent dans les copies de travail : non commités, ils n'y sont pas.

| Fichier | Rôle |
|---|---|
| `controle` | exécutable, passé sur le travail réuni : code 0 = vert, 15 min au plus par passage. `ouvrir` avertit s'il manque ; **la première tâche de la tournée le crée** (au moins la compilation et les tests qui existent ; pour un dépôt de documents, son vérificateur) |
| `installer` | facultatif, exécutable : prépare chaque copie neuve (dépendances, liens), une seule fois, 15 min au plus ; raté, la commande est refusée avec la fin de sa sortie, et il repasse à l'appel suivant. Ce qu'il crée n'est committé que si la tâche le change ; il ne modifie aucun fichier suivi |
| `regenerables` | facultatif, un nom ou motif par ligne (`#` : commentaire) : les fichiers ignorés par git, ou créés par `installer`, qu'on peut perdre avec la copie. `node_modules`, `__pycache__`, `.venv`, `dist`, `.pytest_cache` et `*.pyc` y sont déjà. Tout autre fichier ignoré fait garder la copie |
| `apercu` | facultatif, exécutable : met l'aperçu en ligne après chaque réunion, sa dernière ligne est l'adresse ; refusé s'il contient `--prod` |

Ce que `controle` et `apercu` changent ou créent de non ignoré dans la copie de réunion est défait après eux, avec une note.

## Dérouler

Lance `python3 ~/.claude/bin/tournee.py suivantes <dépôt>`, fais chaque action rendue, recommence. Rien à rendre et des agents en vol : finis le tour, la fin
d'un agent te réveille ; **dès qu'il a rendu, `python3 ~/.claude/bin/tournee.py rendue <dépôt> <n>`**, sinon la tâche passe pour perdue.
Le verrou de fin ne te laisse pas finir tant qu'une action reste ; il lâche au troisième essai si rien n'a changé.

| Action | Ce que tu fais |
|---|---|
| `lancer <n>` | `python3 ~/.claude/bin/tournee.py lancer <dépôt> <n>`, puis un agent dans la copie dont il imprime le chemin |
| `corriger <n>` | `python3 ~/.claude/bin/tournee.py lancer <dépôt> <n>`, puis l'agent avec `rates/<n>.md` |
| `reprendre <n>` | **arrête l'ancien agent d'abord**, puis `python3 ~/.claude/bin/tournee.py lancer <dépôt> <n>` : l'agent repart dans sa copie |
| `relire <n>` | un vérificateur, puis `python3 ~/.claude/bin/tournee.py relue <dépôt> <n> ok -m "<message de commit>"` ou `python3 ~/.claude/bin/tournee.py relue <dépôt> <n> defauts <fichier>` |
| `reunir` | `python3 ~/.claude/bin/tournee.py reunir <dépôt>` **en arrière-plan** (le contrôle peut durer plus de 10 min) ; sa fin te réveille, et le verrou ne le redemande pas tant qu'il tourne. Il imprime `entree <n>`, `ratee <n>`, `garde <n> <fichier>` (copie gardée à cause de ce fichier), `note <texte>`, `apercu <url>`. Après une réunion tuée net, vérifie qu'aucun ancien contrôle ne tourne, puis lance la commande que donne le refus |
| `tester <n>` | les testeurs (`tester-comme-qa`) sur l'aperçu, puis `python3 ~/.claude/bin/tournee.py testee <dépôt> <n> ok <fichier>` ou `ko <fichier>` (leur rapport ; `ko` : la tâche est `ratee`) |
| `inventer` | (boucle) une vague neuve : `## La boucle sans fin` plus bas |
| `rapport` | le rapport (plus bas), `python3 ~/.claude/bin/tournee.py suivi <dépôt> <ID>`, puis `python3 ~/.claude/bin/tournee.py fermer <dépôt>` : le verrou lâche |
| `pause` | (boucle) finis le tour ; le veilleur te réveille quand le compte est permis |

- Les `lancer` partent ensemble, par rang ; **un seul agent par tâche**, une copie chacun, bornés par la mémoire libre (`lancer` refuse sous 4 Go) et le tour de Chrome.
- Un `ko` des testeurs renvoie la tâche à l'agent ; un défaut qui touche autre chose devient une tâche en tête de liste (`python3 ~/.claude/bin/tournee.py ajouter <dépôt> <fiche.md> --tete`). Une page courante se fait par un agent seul avec
  `regles/interface.md` ; une page « qui compte » suit `maquette-par-reference`, ses images payantes sur l'accord de Voky, sinon mise de côté.
  Juges : trois tours au plus.
- L'agent n'écrit jamais en dehors de sa copie ni ne committe : `relue ok` committe. Le programme appelle seul le détecteur de tests affaiblis ;
  si l'agent dit qu'un test n'était plus juste et ce qui vérifie maintenant, tu juges avec le vérificateur, puis
  `python3 ~/.claude/bin/tournee.py relue <dépôt> <n> ok -m "<message>" --test-accepte "<raison>"` (sans `-m` si la tâche a déjà un commit).
- Les lignes d'attribution demandées pour les commits se donnent devant la commande : `TOURNEE_ATTRIBUTION="<lignes>" python3 ~/.claude/bin/tournee.py relue …`.
- Des tâches de plus : `python3 ~/.claude/bin/tournee.py ajouter <dépôt> <fiche.md>`. Une note : `python3 ~/.claude/bin/tournee.py note <dépôt> "<texte>"`.

## Brief de l'agent d'une tâche

Type `ouvrier`, modèle et effort du tableau, ligne `Choix : <liste.md>#<tâche>`. Il ne voit que ce brief :

```
But : <la tâche, avec l'intention de Voky dans ses mots>.
Copie de travail : <chemin imprimé par lancer>. Tu n'écris que là ; tu ne committes pas, ne pousses pas, ne lances aucun agent.
À lire d'abord : <skills et règles de sa ligne du tableau>, <fichiers>.
Établi / écarté : <décisions du QCM, ce qu'une autre tâche fait>.
Critères (visibles) : <ce qui doit passer, ce qui prouve que c'est fini>.
Tests : seulement ceux de ce que tu touches, au premier plan ; jamais la suite entière.
Un test ne se supprime, ne se saute, ne s'allège pas. S'il n'est plus juste : dis pourquoi et ce qui vérifie maintenant.
Durée : N min au plus (20 au plus). Au-delà, rends ton état et ce qui reste.
Rendu : le résultat en une phrase, les fichiers changés, chaque preuve (commande et sortie utile), tes questions.
Choix : <liste.md>#<tâche>
```

Pour `corriger`, ajoute : « Défauts à corriger : `<état>/rates/<n>.md` (lis-le en entier). » Pour `reprendre` : « Ton diff dans la copie est le
point de reprise ; continue, ne recommence pas. »

## Brief du vérificateur

Rôle fixe `verificateur` (`sonnet`, effort `medium`), un agent neuf par tâche, en lecture seule sur la copie :

```
But : relire le diff de la tâche <n> contre son brief (ci-dessous), critère par critère.
Copie de travail : <chemin>. Tu n'y écris rien, hors tes fichiers de sortie.
Brief de la tâche : <recopié> ; critères : <recopiés>.
Fais : relis le diff entier ; rejoue les tests de la tâche (pas la suite entière) ; cherche un test supprimé, sauté ou allégé.
Sorties brutes dans <état>/preuves/<n>.md. Défauts dans <état>/preuves/<n>-defauts.md : un par ligne, le fichier, ce qui est faux, la preuve.
Durée : N min au plus.
Rendu : « ok » ou « défauts », puis le chemin des fichiers.
Choix : ~/.claude/reference/choix-agents.md#verificateur
```

`python3 ~/.claude/bin/tournee.py relue <dépôt> <n> defauts <état>/preuves/<n>-defauts.md` les range dans `rates/<n>.md`, que lit l'agent qui corrige.
Une preuve est une affirmation tant que tu n'as pas relancé la commande courte ou lu la sortie. Un défaut repart à l'agent qui l'a fait (`corriger`),
jusqu'à zéro.

## En route, sans Voky

- **Une question technique ou de goût qui se défait** : prends la recommandation, écris-la (`python3 ~/.claude/bin/tournee.py note <dépôt> "<texte>"`), elle sera au rapport.
- **Ce qui ne se défait pas, coûte, ou demande ses mains** (paiement, suppression, juridique, compte, mot de passe, magasins d'applications) :
  **mise de côté** : `python3 ~/.claude/bin/tournee.py cote <dépôt> <tâche> "<ce qu'il faut de Voky>"`, notification au téléphone ; les tâches qui en
  dépendent attendent, le reste continue.
- **Voky a répondu** : `python3 ~/.claude/bin/tournee.py decoter <dépôt> <tâche> ["<réponse de Voky>"]` remet la tâche en route ; la réponse va au journal
  et dans `rates/<n>.md`, que tu donnes à l'agent.
- **Jamais sans son ordre** : pousser, fusionner dans `main`, mettre en production, payer, supprimer ce que tu n'as pas créé, alléger un test.
  Une image payante attend son code.
- **Notifications aux jalons seulement** : questions du début, tâche de côté, vague réunie, pause, rapport. Un tour qui ne fait qu'avancer
  finit par une ligne d'état, sans notification ni lignes de fin de réponse. Aucun QCM ni réveil de 15 min en route.
- **Un message de Voky** qui corrige reçoit sa ligne de leçon (`lecons.py`) ; une demande neuve est transcrite et part en tête de liste.
- **Session relancée à la même place** (même session tmux ou même onglet) : ses tâches `en cours` passent seules `à reprendre` ;
  `python3 ~/.claude/bin/tournee.py etat <dépôt>` dit où on en est.
- **Session relancée ailleurs** : le verrou ne la connaît pas. `python3 ~/.claude/bin/tournee.py adopter <dépôt>` lui donne la tournée. Elle rouvre aussi une tournée
  fermée : Voky répond après le rapport, `adopter`, puis `decoter`.

## Le rapport

Chaque demande et son sort, cochée de ta main sur les preuves des fichiers (une revue cochée par demande, sous l'`ID` dans `taches_ia/<jour>`) ;
tes choix pris sans lui (le journal), à revoir ; les tâches de côté ; les tests acceptés après coup ; l'adresse de l'aperçu ; un agent neutre
passe une fois, ses idées vont au QCM et rien ne se construit ; le QCM de fusion. `main`, le push et la production attendent son code.

## La boucle sans fin

Même moteur, mais quand la liste est vide, c'est toi qui en inventes une neuve. Elle ne s'arrête qu'au « stop » de Voky.

**Ouvrir** : sur le message de Voky seulement (« allume la boucle sur <application> »), jamais de toi-même. Un QCM de départ, comme pour une liste.
Puis `python3 ~/.claude/bin/tournee.py ouvrir <dépôt> <slug> --boucle`. Le programme refuse hors d'une session tmux du registre de reprise (le veilleur
n'écrit que là). Les premières vagues viennent de ce qui est écrit (la spec du projet, `SPEC.md`), l'invention vient après.

**`inventer`** (liste vide, pas de stop), pas à pas :
1. Relis la spec et les ADR du projet, et `tournee.py etat <dépôt>` : ce qui est fait.
2. Un `agent-neutre` en lecture seule (`sonnet`, effort `medium`) suit le produit de bout en bout et propose des idées.
3. Filtre-les. Refuse une idée qui contredit la spec ou un ADR, qui retire une demande de Voky, ou qui touche à ce qui lui est réservé (liste plus bas).
4. Garde de 4 à 8 tâches, dans une fiche `<état>/vague-<n>.md` (format de `liste.md` : `### <nom> : <titre>`, intention, critères qu'on peut voir passer,
   `Après :`). Noms neufs à chaque vague.
5. Un `relecteur-de-plan` conteste la fiche une fois ; corrige.
6. L'analyseur (`choisir-modele`) écrit le tableau des choix de la vague.
7. `python3 ~/.claude/bin/tournee.py vague <dépôt> <fiche>` : refusé hors boucle ou hors de 4 à 8 tâches. Corrige la fiche, ne contourne pas avec `ajouter`.
8. Les idées gardées et refusées (avec la raison) vont dans `<état>/idees-boucle.md`. Au rapport, avant `suivi`, recopie-les dans `taches_ia/<jour>` de la
   copie de réunion sous le titre « idées de la boucle » ; `suivi` committe le fichier. **Jamais dans `PROMPTS_IA.md`**, qui ne reçoit que les mots de Voky.
   Pas avant : une copie de réunion modifiée gêne `reunir`.
9. Jalon « vague <n> réunie » : notification à phrase fixe (§ Notifications de `CLAUDE.md`), et dans la réponse ce qui est entré, l'adresse de l'aperçu, ce qui reste.

Un message de Voky en route devient une demande, transcrite, en tête de liste (`ajouter <dépôt> <fiche> --tete`), avant toute idée de la boucle.

**Ce que la boucle ne fait jamais** : fusionner dans `main`, pousser, mettre en ligne, payer (une image payante attend son code), supprimer ce qu'elle n'a pas
créé, alléger un test, utiliser le compte account-b. Elle ne tourne que sur acme : sur le compte protégé, `suivantes` rend
`pause` (voir plus bas). Bascule automatique en pause : elle va jusqu'à la limite, puis tout attend le reset. Bascule rallumée : `pause` à 97 % de la
fenêtre de 5 h ou de la semaine. Si le programme de compte manque ou tombe en panne, elle se met en pause : jamais elle ne continue à l'aveugle.

**`pause`** : finis le tour, sans notification de plus. `lancer` et `vague` sont refusés (code 3) tant qu'elle dure ; ce qui vole se rend, se relit et se réunit.
Seule la session qui a ouvert la tournée juge le compte et marque la pause : dans une autre session, `suivantes` et `etat` n'écrivent rien et rendent `pause`
si elle est marquée. Le verrou laisse finir ; le veilleur te réveille quand le compte est permis. `suivantes` ne
rend plus `pause` : reprends où tu en étais.

**« stop »** : Voky écrit le mot seul dans la session (« stop », « Stop. », « "stop" »), ou tu lances `python3 ~/.claude/bin/tournee.py stop <dépôt>` (boucle seulement : sur une liste il est refusé, `fermer` la finit) sur son ordre
écrit ailleurs. « stop la musique » ou le mot dans un rapport d'agent ne comptent pas. Le hook met `stop` dans l'état et te dit : « Boucle arrêtée ».
Dès lors : plus de `lancer` ni d'`inventer` ; `ajouter` et `vague` sont refusés (« La boucle est arrêtée », lance `suivantes`) ; les agents en vol
finissent leur tâche ; ce qui est relu se réunit ; puis `rapport`. Au `fermer`, les tâches `à faire` jamais lancées ne retiennent plus : le programme
les imprime (« jamais lancées : … »), mets-les au rapport. Une tâche en cours, ratée ou à reprendre, ou une copie restante, garde la règle (refus, ou `--quand-meme`).

**Le rapport de la boucle** : comme celui d'une liste, avec en plus les vagues (réunies, refusées), les idées filtrées et leur raison, ce qui n'a pas été lancé à
cause du « stop » (`fermer` les imprime), les choix pris sans Voky, l'aperçu, le QCM de fusion. `main`, le push et la production attendent son code.

## Fini quand

- Chaque demande est cochée ou mise de côté avec sa raison ; `python3 ~/.claude/bin/tournee.py etat <dépôt>` ne montre que des tâches réunies, testées ou de côté.
- Le rapport est écrit, `suivi` a écrit le bloc sous l'`ID`, la tournée est fermée et le verrou a lâché. `fermer` refuse tant qu'une tâche n'est
  ni finie ni de côté, ou qu'une copie reste, et les liste ; `python3 ~/.claude/bin/tournee.py fermer <dépôt> --quand-meme` ferme malgré tout : dis au rapport ce qui reste.
- L'arbre de Voky n'a pas bougé ; la branche `tournee/<AAAA-MM-JJ>-<slug>` attend son ordre de fusion.
