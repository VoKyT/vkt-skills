---
name: tester-comme-qa
description: Tester à la place de Voky, comme un QA engineer, chaque fonctionnalité créée ou corrigée, avec deux navigateurs : Playwright, plusieurs testeurs à la fois, pour tout ce qui ne demande pas son vrai compte ; son Chrome (claude-in-chrome), une session à la fois, pour le parcours connecté ; d'après un fichier de tests du projet (chemin, attendu, obtenu, capture, statut). Use when une fonctionnalité est livrée sur l'aperçu ou le serveur de dev, avant de la montrer à Voky, ou quand Voky dit « teste » ou « essaie à ma place ».
---

# Tester comme un QA

Voky (2026-12-18) : « C'est toi qui dois tester à ma place […] il faudra un agent qui teste […] tu dois faire vraiment comme un QA
engineer ». Voky n'essaie plus : seul un constat de goût lui revient.

## Quand

- Fin de chaque fonctionnalité créée ou corrigée, une fois l'aperçu ou le serveur de dev à jour, avant de la montrer à Voky.
- Voky dit « teste », « essaie à ma place ».
- **D'abord : qu'est-ce qui a changé ?** Affichage seul (style, disposition, texte, image) : seuls les écrans touchés se regardent, aucun test du serveur,
  d'agenda, de connexion ou de paiement. Serveur touché : ce qui a changé et ce qui l'emploie se teste (Voky, 2026-12-31 : « on gaspille trop de tokens en
  lançant des gens qui vérifient si quelque chose est cassé […] si on change du front-end, je vois pas pourquoi il faut vérifier du back-end »).

## Quel navigateur

Voky (2026-12-20) : « tu définis d'un côté quand est-ce qu'on va utiliser Claude in Chrome et quand est-ce qu'on va utiliser Playwright ».
Une question par test : **faut-il le vrai compte de Voky ou de vraies données ?**

| Le test | Navigateur |
|---|---|
| Page publique : liens, menu, textes, deux langues, formulaire jusqu'au bouton | Playwright |
| Téléphone 393 × 852, balayage de largeurs, débordements, tailles de texte | Playwright (taille exacte ; Chrome ne descend pas sous 1 426 px) |
| Safari (`--browser=webkit`), réseau coupé, mouvement réduit | Playwright, le seul qui sache |
| États rares d'un écran connecté : vide, erreur, session expirée, liste pleine | Playwright, API simulée (mode simulé du projet, ou `route`) |
| Connexion Google ou Microsoft, consentement, choix du compte | Chrome : Google refuse les navigateurs automatisés |
| Le parcours connecté avec les vraies données, l'effet chez un tiers (Google Agenda) | Chrome |

- **Playwright d'abord, Chrome pour le reste** : une fonctionnalité connectée se découpe, ses états et ses formats simulés en Playwright,
  un seul passage court en Chrome pour prouver le vrai chemin. Un écran simulé ne prouve jamais que la vraie API répond.
- Doute : Playwright, et l'entrée dit ce qui reste à voir en Chrome.

## Qui

- **Playwright : autant de testeurs que de groupes de pages sans lien, jusqu'à 8 navigateurs sur la machine** (mesuré le 2026-12-20 :
  1 page en 5 s, 8 ensemble en 14 s, 0,5 Go chacun ; mesure de pages légères : les captures de pages lourdes, les artboards, restent à 2 rendus, et un testeur attend
  leur fin). Agent `testeur-playwright`, qui porte son modèle, son effort et ce skill.
- **Chrome : une seule session à la fois, chacune son tour**, tenu par le hook `tour-chrome.py` :
  - le premier geste prend Chrome ; une autre session est refusée et apprend qui l'a ;
  - elle lance `python3 ~/.claude/bin/tour-chrome.py attendre` **en arrière-plan** : la commande finit quand son tour vient, ce qui la
    réveille ; pendant ce temps elle fait ses tests Playwright ;
  - **`python3 ~/.claude/bin/tour-chrome.py rendre` est le dernier geste de tout passage en Chrome** ; oublié, le tour se libère après
    10 min sans geste. `etat` dit qui l'a et qui attend.
- Testeur Chrome : un agent général, `sonnet`, effort `medium`, un seul par session (ses agents partagent
  les onglets). Outils `claude-in-chrome` absents de la session : `reference/chrome.md`, « Autres faits mesurés » (jamais par SECOURS).
- **Avant de lancer le testeur Chrome sur une page derrière une connexion**, vérifier dans l'onglet que la session existe (l'API du site
  répond autre chose que 401) ; sinon la session principale la fait (garde-fou « Connexion » ci-dessous), sans le demander à Voky (2026-12-18 :
  16 tests laissés `BLOQUÉ` et Voky prié de se connecter, alors qu'un clic suffisait).
- Brief borné en durée (§ Agents de `CLAUDE.md`).

## Le fichier de tests du projet

`TESTS_QA.md` à la racine (index de liens, créé au premier test et dit), une page par jour `tests_qa/<AAAA-MM-JJ>.md`, comme
`TACHES_IA.md` et `taches_ia/`. Relu juste avant d'être écrit. **Plusieurs testeurs ensemble : un fichier chacun**,
`tests_qa/<AAAA-MM-JJ>-<groupe>.md`, sinon l'un écrase l'autre. Les captures (`tests_qa/captures/`) restent hors de git : la ligne
va dans `.gitignore` au premier test (64 Mo au premier passage, acme-site, 2026-12-18). Une entrée par test :

```markdown
### <fonctionnalité> · <bureau | téléphone>
- ID : PROMPT-<AAAAMMJJ>-<NNN>
- Navigateur : Playwright | Playwright (Safari) | Playwright (API simulée) | Chrome
- Chemin : <URL directe>
  1. <clic, saisie…>
  2. …
- Attendu : <ce qui s'affiche, ce qui répond, en combien de temps>
- Obtenu : <constat> · capture `<chemin>`
- Statut : À TESTER | OK | KO | BLOQUÉ
```

- Le testeur crée son fichier s'il manque et écrit les entrées **avant de tester**, d'après la demande (`PROMPTS_IA.md`) et le plan (`taches_ia/`).
- Format : bureau et téléphone par défaut (mêmes fonctions aux deux) ; un seul format se justifie dans l'entrée.
- Attendu **observable** : un texte, un état, une durée ; « ça marche » n'est pas un attendu.
- Les semblables ont leur entrée : autres états (erreur, vide, chargé), états combinés (carte d'erreur sur le contenu le plus
  chargé), autres pages où l'objet paraît.
- Statuts : `OK` ; `KO` (défaut renvoyé à l'agent qui l'a fait, avec capture et scénario) ; `BLOQUÉ` (connexion demandée,
  « Blocked » après deux tentatives).

## Comment tester avec Playwright

Outil : `playwright-cli`, une commande par geste, un navigateur nommé par testeur. Lancé depuis `tests_qa/captures/` (ses fichiers
tombent dans le dossier courant).

```bash
S=-s=<groupe>                                   # un nom par testeur : il garde son navigateur à lui
playwright-cli $S open <url>                    # Safari : open --browser=webkit <url>
playwright-cli $S resize 393 852                # bureau : 1440 900
playwright-cli $S find "<texte>"                # rend la référence (e12, f65e13) d'un élément visible ; snapshot : toute la page, plus long
playwright-cli $S click e12                     # fill e7 "<texte>", press Escape, hover, select…
playwright-cli $S --raw eval '() => document.documentElement.scrollWidth - innerWidth'   # > 0 : débordement ; --raw : la valeur seule
playwright-cli $S console error                 # une erreur rouge est un KO
playwright-cli $S screenshot --filename=<nom>.png
playwright-cli $S close                         # toujours, même après un KO
```

- `route "<motif>" --body=… --status=…` simule une réponse ; `network-state-set offline` coupe le réseau. `playwright-cli --help <commande>`.
- `find` ne trouve rien : l'élément n'a pas ce texte à l'écran (un menu replié n'a que son icône). `snapshot` donne son vrai nom ; en dernier
  recours, un clic aux coordonnées : `mousemove <x> <y>`, `mousedown`, `mouseup`.
- **Un libellé peut être présent deux fois** (hero et menu) : vérifier quel élément est visé avant de cliquer, le premier n'est pas toujours le bon.
- **Texte coupé ou qui sort de son cadre** : `scrollWidth > clientWidth` ne donne que des suspects (une lueur, un bord arrondi suffisent) ; chaque
  suspect se capture seul (`screenshot "<sélecteur CSS>"`) et le `KO` se décide sur l'image (2026-12-20 : 4 pages signalées, 1 vraie). De même un détecteur
  de chevauchements signale à tort des vignettes défilées hors de leur bande. Un libellé
  écrit en CSS (`::before`) échappe à toute mesure : regarder les tableaux et les cartes au téléphone.
- Changer de page : `goto <url>`. Une boucle de plus de 15 pages se lance en arrière-plan (Bash coupe à 2 min) ; scripts d'appoint à côté des captures.
- Capture de l'écran visible d'abord ; `--full-page` seulement pour juger la page entière (lourde à lire).
- Chaque capture se regarde (outil Read) avant d'écrire `OK` ; durée du clic à l'état attendu notée quand la demande en parle.
- **Même parcours joué deux fois : il devient un script** du projet, rejoué sans agent.
- **Flutter web dessine dans un canvas** : `find` ne voit rien tant que l'accessibilité n'est pas ouverte, une fois par chargement :
  `--raw eval '() => document.querySelector("flt-semantics-placeholder")?.click()'`.
- **Un contrôle de libellés par script compte ce qu'il a lu** : un motif trop étroit ne lisait presque rien et sortait vert (FourthApp, 2026-12-27).
- **Un clic d'essai ne s'avale jamais** (`.click().catch(() => undefined)`) : il cachait une croix qui perdait son clic (MyApp, 2026-12-27).
- **Un essai resté à « Chargement… » pendant que le PC est surchargé n'est pas un défaut** : le rejouer sur le site construit, 4 navigateurs au plus,
  avant de toucher au code ; de même pour un premier essai raté sur un serveur de développement froid ou encore en
  chargement : le chauffer d'abord ; les essais qui importent un fichier source (`/src/…`) demandent le serveur de développement.
- **Toute liste ou page qui défile se fait défiler, dès le clic qui l'ouvre** (Voky, 2026-12-31 : « quand tu fais des tests là, j'aimerais que tu scrolles
  aussi quand c'est possible, afin que tu vois les images qui s'affichent après ») : une capture à 0,5 s, un défilement tout de suite, une capture en bas, avec autant
  de lignes que dans la vraie base. `KO` si le contenu paraît plus de 1 s après le clic sans signe d'attente, si le défilement est bloqué, si une image arrive après
  coup ou si la liste revient en haut. Le téléphone se simule : `Emulation.setCPUThrottlingRate` à 6, réponses du serveur retardées de 2 s.
  Cas : journal de 78 lignes de kumo, figé 5 s ; les essais, à 16 lignes sur un PC rapide, passaient au vert.
- Pièges : `reference/playwright.md`.

## Comment tester dans Chrome

1. Lire `reference/chrome.md`. `list_connected_browsers`, puis `select_browser` selon sa table, sans question.
2. Un onglet neuf par passage (`tabs_create_mcp`), fermé à la fin.
3. `read_console_messages` appelé **avant** le chargement, relu après chaque étape : une erreur rouge est un `KO`.
4. Lire `innerWidth` / `innerHeight` (`javascript_tool`) à chaque test : la taille de la fenêtre ne donne pas celle de la page
   (fenêtre 1500 × 950 en paysage, page 1360 × 1598 en portrait, 2026-12-18), et une page qui choisit sa mise en page par
   l'orientation montre alors le mauvais format.
5. Bureau : fenêtre large, page en paysage vérifiée.
6. Téléphone : fenêtre en portrait si la page choisit sa mise en page par l'orientation ; sinon le format se teste en Playwright
   (`resize_window` ne descend pas sous ~1426 px sous Windows).
7. Dérouler le chemin étape par étape ; une capture par étape clé, regardée zoomée, enregistrée sous `tests_qa/captures/`.
8. Temps de réponse noté quand la demande en parle (du clic à l'état attendu).
9. Remplir « Obtenu » et « Statut » de chaque entrée.
10. Fermer l'onglet, puis `tour-chrome.py rendre`.

## Garde-fous

- **Connexion : le testeur la fait lui-même** : il presse « Se connecter avec Google » (ou Microsoft) et choisit le compte déjà
  ouvert dans le navigateur, consentement compris (Voky, 2026-12-18 : « tu peux toi-même appuyer sur se connecter avec Google
  […] t'as pas besoin de moi »). Il ne tape **jamais** un mot de passe ni un code : seul ce cas est `BLOQUÉ` et revient à Voky.
  **C'est la session principale qui fait ce geste, avant de lancer le testeur** : un agent refuse un consentement relayé, il veut
  l'accord dans son propre tchat (mesuré le 2026-12-18). Sur `accounts.google.com`, la capture est « Blocked » ; le choix du
  compte passe par `javascript_tool` (`[data-identifier="<compte>"]`, `.click()`), puis la page du site se relit.
- **Un bouton qui écrit chez un tiers ou qui coûte** (envoyer, accepter, supprimer, déconnecter un agenda, appel payant) se teste
  **jusqu'au bouton**, visible et actif, sans le presser : il attend l'ordre de Voky.
- **Essai en lecture seule sur de vraies données** (Chrome) : dès le chargement, bloquer dans l'onglet les requêtes d'écriture (`fetch` et `XHR`), les
  noter dans `window.__bloques`, vérifier le blocage par une requête d'essai vers une adresse inexistante et relever la liste avant de fermer. Un rechargement
  retire le blocage ; un formulaire natif et `sendBeacon` y échappent.
- Aucune boîte de dialogue JavaScript (`alert`, `confirm`) déclenchée : elle fige l'extension.

## Rendu au maître

1. Le tableau : fonctionnalité · navigateur · format · statut · capture.
2. Chaque `KO` avec son scénario (chemin, attendu, obtenu, console), chaque `BLOQUÉ` avec sa cause.

Le maître regarde lui-même les captures des `KO` et de l'écran principal avant de dire « fait » (§ Vérification de `CLAUDE.md`).

*Fini : chaque fonctionnalité de la demande et ses semblables ont leur entrée dans `tests_qa/<jour>.md`, en bureau et en
téléphone, chacune avec sa capture et un statut `OK`, `KO` renvoyé à son agent, ou `BLOQUÉ` dit au maître ; aucune ne reste
`À TESTER` ; navigateurs Playwright fermés (`playwright-cli list` vide) et Chrome rendu.*
