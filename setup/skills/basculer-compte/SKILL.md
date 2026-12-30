---
name: basculer-compte
description: Use when Voky asks to switch the rc sessions to another Claude account (« bascule », « passe sur l'autre compte », « repasse sur account-b / account-a / account-c »), usually because a plan limit is reached, or to move only some sessions to one account (« mets les CHOUCHOU sur account-b, laisse les BUBU »), or asks which account is active.
---

# Basculer de compte

Trois profils de configuration, trois comptes connectés en même temps : profil 1 `~/.claude` (account-b), profil 2
`~/.claude-bascule` (account-a), profil 3 `~/.claude-bascule-3` (account-c) ; 2 et 3 sont des liens vers le profil 1, sauf la
connexion. La bascule relance toutes les sessions tmux du registre sous le profil choisi, mêmes noms, mêmes conversations ; la session `SECOURS` tourne toujours sous un
profil inactif (le 1, ou le 2 quand le 1 est actif), pour que Voky puisse demander la bascule quand le compte actif est à sa limite
(`~/.claude/SPEC.md` § Bascule de compte, ADR 0013).

## Étapes

1. `/usr/bin/python3 ~/.claude/bin/reprise.py compte` ; dis à Voky le profil actif et l'adresse de chaque profil.
   Une demande « quel compte ? » s'arrête là.
2. **Compte d'arrivée non nommé dans la demande (« bascule » tout court) : demande « Basculer dans quel compte ? »** (Voky, 2026-12-30),
   en QCM : une option par profil autre que l'actif, son adresse et son quota (`reprise.py veille --etat`), « NON connecté » dit.
   Nommé : ne demande rien. C'est un choix de compte, jamais pris d'office au bout de 15 min.
3. Profil cible « NON connecté » : donne à Voky la commande à taper dans un terminal du PC (l'app refuse les
   commandes shell), puis arrête-toi. Profil 2 : `CLAUDE_CONFIG_DIR=~/.claude-bascule claude auth login --claudeai` ;
   profil 3 : `CLAUDE_CONFIG_DIR=~/.claude-bascule-3 claude auth login --claudeai` ; profil 1 : `claude auth login --claudeai`.
   La page de connexion de claude.ai est « Blocked » pour l'extension du navigateur (2026-12-30) : ce clic revient à Voky.
   Voky peut préférer ne rien coller : lance la commande dans tmux avec `BROWSER` = un script qui écrit l'adresse reçue, ouvre-la dans son Edge ;
   il clique, le retour se fait seul, sans code (2026-12-30).
4. `tmux display -p '#S'` : hors de `SECOURS` et de `SECOURS2` (attachée au profil 2, jamais fermée par une bascule ; 2026-12-30), cette session-ci sera fermée puis relancée sous le profil choisi
   pendant la bascule ; dis-le à Voky avant, il retrouvera le bilan avec `reprise.py bascule --resultat`.
   Puis `/usr/bin/python3 ~/.claude/bin/reprise.py bascule N` (N : 1, 2 ou 3), puis
   `/usr/bin/python3 ~/.claude/bin/reprise.py bascule --resultat` (appel Bash avec `timeout: 600000` : il attend
   jusqu'à 480 s). La commande ferme les sessions sans demander : l'ordre de Voky en tient lieu.
5. Rends le bilan, en mots : profil et adresse devenus actifs, sessions revenues, échecs. Pour chaque échec,
   `tmux capture-pane -p -t NOM:` et dis ce que l'écran montre.
   Contrôle aussi modèle et effort (barre d'état : « Opus 5.6 · medium ») et le lien : « /remote-control is active » à l'écran ; absent, tape
   `/remote-control` puis `/rename NOM` dans la session (BUBU2, 2026-12-30).
6. Dis à Voky, en dernier : les sessions sont dans l'app de `<adresse devenue active>` ; leurs anciennes lignes restent dans la liste
   de l'ancien compte, à archiver par Voky. SECOURS ne change de profil (une minute après ta réponse) que si l'arrivée ou le départ est le profil 1.

Le détail de chaque étape est au journal de la reprise (`~/.local/state/claude-reprise/journal.log`, lignes
`bascule :`).

## Quelques sessions seulement

- « Mets CHOUCHOU1 sur account-b, laisse les BUBU » : `/usr/bin/python3 ~/.claude/bin/reprise.py deplacer 1 CHOUCHOU1` (1 account-b, 2 account-a, 3 account-c ;
  plusieurs noms possibles ; appel Bash `timeout: 300000`). Elles y restent : « bascule » ne les emporte plus. Retour : `deplacer 2 …`.
- Une session au travail ou avec des agents de fond est refusée, car la fermer tue ses agents : demande à Voky ; sur son ordre seulement, `--couper`.
- Dis le quota du compte d'arrivée : le compte d'account-b se partage avec son travail.

## Le veilleur bascule aussi

- Le veilleur (skill `relancer-apres-limite`, ADR 0016) peut basculer seul ; **en pause depuis le 2026-12-16** (décision de Voky),
  l'état se lit par `reprise.py veille --etat`. Hors pause, il bascule quand : sessions coupées et autre compte utilisable,
  account-b à 80 % de sa fenêtre de 5 h ou de sa semaine (de 9 h à 17 h en semaine seulement) ; sous 80 %, il laisse les sessions sur account-b. Ses lignes sont `veille :` au même journal.
- Les sessions qui travaillaient ou étaient coupées au moment de la bascule sont notées à reprendre : le veilleur leur
  dit de reprendre dès qu'elles sont au repos sur le nouveau compte (PROMPT-20261209-001).
- Une bascule que tu lances ici, sur ordre de Voky, **suspend** ses bascules autonomes jusqu'au prochain reset de 5 h
  du compte devenu actif : il ne la défait pas. La reprise des sessions coupées au reset continue. Dis-le à Voky à
  l'étape 6 ; l'état se lit par `reprise.py veille --etat`.
- Une bascule autonome en cours tient `bascule.lock` : `reprise.py bascule` est alors refusée ; lis
  `veille --etat`, puis redemande après la fin.

## Ce qui se passe, mesuré le 2026-12-04

- Vers un compte qui n'a jamais eu une conversation : Claude la copie sous un identifiant neuf (l'original reste
  à l'autre compte), la bascule passe les deux écrans de copie et réactive le remote control. Une fois copiée, la
  conversation passe d'un compte à l'autre sans copie.
- Dans l'app de l'ancien compte, les sessions apparaissent « déconnectées » : Voky les archive.
- Depuis la CLI 2.1.347, `/remote-control NOM` envoie NOM à Claude comme un message, et l'app montre « Chat on my-org » :
  la bascule tape `/remote-control` seul, puis `/rename NOM` (2026-12-16 : 11 sessions revenues sans leur nom).
- Dans la page web du nouveau compte, une session ne montre que les messages d'après la bascule : son contexte
  local est entier (« de quoi on parlait ? » le prouve). Dis-le à Voky s'il croit l'historique perdu.
- Un projet passé en `--add-dir` est marqué de confiance dans le profil avant la relance ; sans cela, l'écran
  « Adding a new directory » bloquait la session (CHOUCHOU1 et 2, 2026-12-07).
- La bascule prend environ 30 s pour les sessions, puis SECOURS une minute après que tu as lu le résultat.

## Erreurs courantes

| Erreur | Effet | À la place |
|---|---|---|
| `reprise.py bascule --ici` depuis une session du registre | la bascule tue la session qui l'attend, avant la fin | `reprise.py bascule N` (détachée) |
| Taper soi-même `/remote-control` ou les touches des dialogues | double réponse, mauvais choix | la bascule les passe ; lire le résultat |
| Relancer une session à la main sous l'autre compte | `CLAUDE_CONFIG_DIR` oublié, elle reste sous l'ancien | `reprise.py bascule N` |
