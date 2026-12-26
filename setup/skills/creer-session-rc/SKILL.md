---
name: creer-session-rc
description: Use when Voky asks to create, start or add a Remote Control (rc) Claude Code session on this WSL machine (« crée une session rc NOM », « nouvelle session comme NYLIA1 / DANSE », a session reachable from the Claude phone app or claude.ai/code that must come back after a WSL or PC restart).
---

# Créer une session rc durable

Une session rc durable est une session tmux `NOM` où tourne
`claude --dangerously-skip-permissions --model opus --effort medium --remote-control NOM`, dans `~/projects`, avec le projet donné
au lancement (sa sélection d'extensions, en plus de l'union de `projects`, et ses skills locaux). Le hook `SessionStart` de
`~/.claude/settings.json` écrit sa fiche, projet compris ; le service de relance la reprend au démarrage de
WSL (`~/.claude/SPEC.md` § Reprise) ; si elle travaillait, le veilleur lui dit de reprendre (skill `relancer-apres-limite`). Une seule commande la crée, dans la forme de la relance.

## Étapes

1. `NOM` : lettres, chiffres, `_`, `-` (nom tmux = nom sur claude.ai). La session démarre toujours dans
   `~/projects`, pour lire tous les dossiers. « Comme NYLIA1 » = même principe ; la conversation est neuve.
2. Projet : celui que Voky nomme. Sinon QCM (`CLAUDE.md` § Mes questions) des dossiers de `~/projects`
   (`ls -d ~/projects/*/`), plus « aucun » (configuration, `~/.claude`, travail transversal) ;
   avec ou sans projet, la session charge l'union des sélections : le projet ajoute la sienne et s'attribue la session ; recommander le dossier que le nom ou la demande désigne.
3. `python3 ~/.claude/bin/reprise.py rc NOM ~/projects --projet ~/projects/<projet>` (sans
   `--projet` pour « aucun »). Code 1 et raison sur stderr : nom pris, dossier ou projet absent, nom que
   tmux changerait.
4. Après 8 s : `tmux capture-pane -p -t NOM: | tail -20`. Dialogue « Is this a project you created or
   one you trust? » (dossier jamais ouvert) : « No, exit » est présélectionné. Le dossier vient de
   Voky : `tmux send-keys -t NOM: Down`, puis `tmux send-keys -t NOM: Enter`.
   Le volet finit par `[sortie code N]`, ou ni dialogue ni URL après 30 s : échec. Défaire ce que
   l'étape 3 a créé (`tmux kill-session -t =NOM` ; `reprise.py oublier tmux NOM` si `liste` la
   montre), rendre à Voky les lignes du volet ; réessayer = refaire l'étape 3, sur sa demande.
5. Fini quand les deux sont vrais : le volet montre `/remote-control is active` et une URL
   `https://claude.ai/code/session_…` ; `python3 ~/.claude/bin/reprise.py liste` montre
   `tmux NOM … rc=NOM projet=<projet>` (`projet=-` pour « aucun »).
6. Rendre à Voky : le nom, l'URL, le projet, « elle reviendra au redémarrage, avec son projet ». `/exit`
   dans la session la retire pour de bon ; une tmux fermée autrement revient au démarrage
   (`reprise.py oublier tmux NOM`).

## Relancer une session sur une conversation neuve, avec un prompt

`python3 ~/.claude/bin/reprise.py neuve NOM FICHIER`, lancé par la session sur elle-même en dernier geste, sur demande de Voky :
même nom, même dossier, même projet, conversation neuve, prompt envoyé. La marche à suivre : `~/.claude/reference/agents.md`
§ Mise en service. Refusé : SECOURS, session sans fiche ou absente de tmux, prompt vide.

## Déplacer une session rc dans projects

Une session ne change pas de dossier : la déplacer, c'est la relancer (même nom, conversation neuve). L'app range une
session sous le dépôt git de son dossier ; dans `~/projects` (pas un dépôt), elle est sous « Aucun dossier ».

1. `cp ${CLAUDE_SKILL_DIR}/deplacer.sh ~/.local/state/claude-reprise/` (copie hors dépôt : l'attente dure).
2. `tmux new-session -d -s deplace-NOM "bash ~/.local/state/claude-reprise/deplacer.sh NOM ~/projects/<projet>"` ;
   sans projet (« aucun », `projet=-`) : `deplacer.sh NOM ''` (vide : aucun drapeau de projet, BUBU7 le 2026-12-10).
3. Rien n'est coupé : la relance part au `/exit` de Voky dans NOM (fin du `claude` du volet), passe le dialogue de
   confiance ; journal `~/.local/state/claude-reprise/deplacer-NOM.log` (« relancée : <URL> »). Un redémarrage de WSL
   avant le `/exit` tue l'attente : la relancer. Essai sans vraie session : `REPRISE` et `JOURNAL` (en tête du script).

## Renommer une session rc

Renommer dans l'app change le titre, pas le drapeau `--remote-control NOM` : le hook réécrit la fiche sous l'ancien nom,
et la relance au redémarrage le remet. Renommer, c'est relancer sous le nouveau nom, même conversation (mesuré le
2026-12-04, DANSE → CHOUCHOU3) :

1. Session au repos (écran vu : rien en cours).
2. Fiche neuve : `f = registre.lire("tmux", ANCIEN, etat)`, puis
   `registre.ecrire(registre.Fiche("tmux", NEUF, f.session_id, f.dossier, NEUF, registre.maintenant(), f.projet), etat)`.
3. `tmux kill-session -t ANCIEN && reprise.py oublier tmux ANCIEN && reprise.py relance`.
4. Preuve : `~/.claude/sessions/<pid>.json` garde `sessionId` et `bridgeSessionId` (même URL, pas de doublon dans l'app).

## Basculer de compte

Toutes les sessions rc sous l'autre compte Claude : skill `basculer-compte`. `reprise.py rc` crée la session sous le
profil actif (`SECOURS` : sous l'autre).

## Erreurs courantes

| Erreur | Effet | À la place |
|---|---|---|
| `tmux new-session … "claude …"` à la main | `sh -c` sans `~/.bashrc` : le `PATH` minimal du serveur tmux lancé par le service, sans node, npx ni gh ; forme qui diverge de la relance (`bash -lic`) | `reprise.py rc` |
| `reprise.py enregistrer` ensuite | migration d'installation, inutile | rien : le hook écrit la fiche |
| `Enter` seul sur le dialogue de confiance | « No, exit » : Claude quitte | `Down`, puis `Enter` |
| Tuer une session pour tester la relance | coupe le travail de Voky | essai jetable : `TMUX_TMPDIR=/tmp/claude-1000`, `CLAUDE_REPRISE_ETAT` dans le scratchpad, `unset TMUX` |
| `TMUX_TMPDIR=… tmux kill-server` depuis une session rc | dans un volet, `$TMUX` l'emporte sur `TMUX_TMPDIR` : le vrai serveur meurt, TOUTES les sessions avec (BUBU7, 2026-12-08 23:46) | `tmux -S <socket>` à chaque commande d'essai (`-S` l'emporte sur `$TMUX`, mesuré), ou `env -u TMUX` |
| `reprise.py hook` lancé à la main (mesure, essai) | il écrit la fiche de la place de la session qui le lance (`TMUX_PANE`) : la vraie est écrasée et ne revient plus au redémarrage (vu le 2026-11-20 sur BUBU2) | `CLAUDE_REPRISE_ETAT` vers le scratchpad, et `env -u TMUX_PANE -u CLAUDE_ONGLET` |
| `pgrep`/`pkill` sur `claude` | vise une vraie session (l'alias double le drapeau) | pid du volet : `tmux display -p -t NOM: '#{pane_pid}'` |
| Relancer dans `projects` la session où l'on tourne | nom pris ; s'y tuer coupe sa propre réponse | `deplacer.sh` : la relance attend le `/exit` de Voky |
| Lancer un serveur `claude remote-control` (ex-RC-NYLIA, RC-DANSE) | la reprise ne le prend plus en charge depuis le 2026-11-08 : il ne revient pas au redémarrage | une demande à part, si Voky en veut un |

Plusieurs sessions rc cohabitent dans un même dossier (mesuré le 2026-11-07).
