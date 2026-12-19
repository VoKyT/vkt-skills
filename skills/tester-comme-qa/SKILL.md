---
name: tester-comme-qa
description: Tester à la place de Voky, comme un QA engineer, chaque fonctionnalité créée ou corrigée, dans son Chrome (claude-in-chrome), par un seul agent testeur, d'après un fichier de tests du projet (chemin, attendu, obtenu, capture, statut). Use when une fonctionnalité est livrée sur l'aperçu ou le serveur de dev, avant de la montrer à Voky, ou quand Voky dit « teste » ou « essaie à ma place ».
---

# Tester comme un QA

Voky (2026-12-18) : « C'est toi qui dois tester à ma place […] tu n'auras droit qu'à un seul navigateur à la fois […] il faudra
un agent qui teste […] tu dois faire vraiment comme un QA engineer ». Voky n'essaie plus : seul un constat de goût lui revient.

## Quand

- Fin de chaque fonctionnalité créée ou corrigée, une fois l'aperçu ou le serveur de dev à jour, avant de la montrer à Voky.
- Voky dit « teste », « essaie à ma place ».

## Qui

- **Un seul agent testeur à la fois pilote le Chrome de Voky** : l'extension sert un navigateur, et les agents d'une session
  partagent ses onglets. Les autres agents restent hors du navigateur ; le maître lance le testeur et lit son rendu.
- Parallèle : la capture d'un onglet resté derrière sort bien (mesuré le 2026-12-18) ; des clics simultanés dans deux onglets,
  non mesurés : un testeur à la fois tant que ce n'est pas mesuré.
- **Avant de lancer le testeur sur une page derrière une connexion**, vérifier dans l'onglet que la session existe (l'API du site
  répond autre chose que 401) ; sinon le testeur se connecte lui-même (garde-fou « Connexion » ci-dessous), sans le demander à
  Voky (2026-12-18 : 16 tests laissés `BLOQUÉ` et Voky prié de se connecter, alors qu'un clic suffisait).
- Effort `medium` (tous les agents, Voky 2026-12-19), brief borné en durée (§ Agents de `CLAUDE.md`).

## Le fichier de tests du projet

`TESTS_QA.md` à la racine (index de liens, créé au premier test et dit), une page par jour `tests_qa/<AAAA-MM-JJ>.md`, comme
`TACHES_IA.md` et `taches_ia/`. Relu juste avant d'être écrit. Les captures (`tests_qa/captures/`) restent hors de git : la ligne
va dans `.gitignore` au premier test (64 Mo au premier passage, acme-site, 2026-12-18). Une entrée par test :

```markdown
### <fonctionnalité> · <bureau | téléphone>
- ID : PROMPT-<AAAAMMJJ>-<NNN>
- Chemin : <URL directe>
  1. <clic, saisie…>
  2. …
- Attendu : <ce qui s'affiche, ce qui répond, en combien de temps>
- Obtenu : <constat> · capture `<chemin>`
- Statut : À TESTER | OK | KO | BLOQUÉ
```

- Le testeur écrit les entrées **avant de tester**, d'après la demande (`PROMPTS_IA.md`) et le plan (`taches_ia/`).
- Format : bureau et téléphone par défaut (mêmes fonctions aux deux) ; un seul format se justifie dans l'entrée.
- Attendu **observable** : un texte, un état, une durée ; « ça marche » n'est pas un attendu.
- Les semblables ont leur entrée : autres états (erreur, vide, chargé), états combinés (carte d'erreur sur le contenu le plus
  chargé), autres pages où l'objet paraît.
- Statuts : `OK` ; `KO` (défaut renvoyé à l'agent qui l'a fait, avec capture et scénario) ; `BLOQUÉ` (connexion demandée,
  « Blocked » après deux tentatives).

## Comment tester

1. Lire `reference/chrome.md`. `list_connected_browsers`, puis `select_browser` selon sa table, sans question.
2. Un onglet neuf par passage (`tabs_create_mcp`), fermé à la fin.
3. `read_console_messages` appelé **avant** le chargement, relu après chaque étape : une erreur rouge est un `KO`.
4. Lire `innerWidth` / `innerHeight` (`javascript_tool`) à chaque test : la taille de la fenêtre ne donne pas celle de la page
   (fenêtre 1500 × 950 en paysage, page 1360 × 1598 en portrait, 2026-12-18), et une page qui choisit sa mise en page par
   l'orientation montre alors le mauvais format.
5. Bureau : fenêtre large, page en paysage vérifiée.
6. Téléphone : fenêtre en portrait si la page choisit sa mise en page par l'orientation ; sinon `emulate` de `chrome-devtools`
   à 393 × 852 (`resize_window` ne descend pas sous ~1426 px sous Windows), en notant dans l'entrée que cette émulation ne porte
   pas la session de Voky.
7. Dérouler le chemin étape par étape ; une capture par étape clé, regardée zoomée, enregistrée sous `tests_qa/captures/`.
8. Temps de réponse noté quand la demande en parle (du clic à l'état attendu).
9. Remplir « Obtenu » et « Statut » de chaque entrée.

## Garde-fous

- **Connexion : le testeur la fait lui-même** : il presse « Se connecter avec Google » (ou Microsoft) et choisit le compte déjà
  ouvert dans le navigateur, consentement compris (Voky, 2026-12-18 : « tu peux toi-même appuyer sur se connecter avec Google
  […] t'as pas besoin de moi »). Il ne tape **jamais** un mot de passe ni un code : seul ce cas est `BLOQUÉ` et revient à Voky.
  **C'est la session principale qui fait ce geste, avant de lancer le testeur** : un agent refuse un consentement relayé, il veut
  l'accord dans son propre tchat (mesuré le 2026-12-18). Sur `accounts.google.com`, la capture est « Blocked » ; le choix du
  compte passe par `javascript_tool` (`[data-identifier="<compte>"]`, `.click()`), puis la page du site se relit.
- **Un bouton qui écrit chez un tiers ou qui coûte** (envoyer, accepter, supprimer, déconnecter un agenda, appel payant) se teste
  **jusqu'au bouton**, visible et actif, sans le presser : il attend l'ordre de Voky.
- Aucune boîte de dialogue JavaScript (`alert`, `confirm`) déclenchée : elle fige l'extension.

## Rendu au maître

1. Le tableau : fonctionnalité · format · statut · capture.
2. Chaque `KO` avec son scénario (chemin, attendu, obtenu, console), chaque `BLOQUÉ` avec sa cause.

Le maître regarde lui-même les captures des `KO` et de l'écran principal avant de dire « fait » (§ Vérification de `CLAUDE.md`).

*Fini : chaque fonctionnalité de la demande et ses semblables ont leur entrée dans `tests_qa/<jour>.md`, en bureau et en
téléphone, chacune avec sa capture et un statut `OK`, `KO` renvoyé à son agent, ou `BLOQUÉ` dit au maître ; aucune ne reste
`À TESTER`.*
