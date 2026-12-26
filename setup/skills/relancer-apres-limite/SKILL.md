---
name: relancer-apres-limite
description: Use when Voky asks about the limits watcher (« veilleur », « est-ce que mes sessions vont repartir ? », « pourquoi BUBU3 n'a pas été relancée », « mets la bascule auto en pause / reprends-la »), about rc sessions stopped by a 5-hour or weekly limit or by a network outage, or about an account switch nobody asked for.
---

# Relancer après une limite : le veilleur

Le **veilleur** est un script sans IA (0 token) que `claude-veille.timer` lance chaque minute :
`reprise.py veille` fait un tour, puis s'arrête. Il relance les sessions tmux du registre coupées par une limite ou par le réseau,
change de compte seul quand c'est permis, et protège le compte **account-b**.
Le quoi exact : `~/.claude/SPEC.md` § Veilleur ; le pourquoi : ADR 0016.

## Ses règles, en mots simples

- **Bascules autonomes en pause par décision de Voky (2026-12-16)** : Claude Code reprend seul après le reset de 5 h, donc
  plus de bascule sur coupure ; `veille --pause` posé, ne pas le lever sans son ordre. Les règles de bascule ci-dessous dorment.
- Un compte est **utilisable** s'il a moins de 90 % de sa fenêtre de 5 h et reste sous ses plafonds : account-b 80 % de sa
  fenêtre de 5 h et 80 % de sa semaine (20 % lui restent pour travailler), account-a 100 %.
- **Heures protégées** : les plafonds de 80 % d'account-b ne valent que de **9 h à 17 h** (ses heures de travail,
  du lundi au vendredi) ; hors d'elles, account-b se consomme jusqu'à 100 % comme account-a, et seule une coupure fait basculer.
- **Protection d'account-b** (9 h-17 h) : sur account-b à 80 % de sa fenêtre de 5 h ou de sa semaine, avec des sessions au travail (ou dont des agents
  ou shells de fond tournent : « ↓ to manage » dans la ligne de mode), il bascule directement sur account-a s'il est
  utilisable ; sinon il ferme puis relance chacune sur le même compte, une fois (`Escape` n'arrête pas les agents de
  fond). Elle reçoit plus tard le message « arret ». Adresse
  d'account-b illisible : il garde le dernier profil reconnu comme account-b ; jamais reconnu, aucune bascule autonome.
- **Pas de retour** : sous ses 80 %, account-b garde les sessions, même si account-a a du quota (Voky, 2026-12-11).
- **Coupure** (message « You've hit your 5-hour limit » ou « weekly limit » de moins de 6 h) : l'autre compte
  utilisable → bascule ; sinon il attend le reset de 5 h du compte actif + 1 min, puis tape le message de reprise.
  Coupure de la semaine : bascule seulement ; sans autre compte, rien (jamais reprise sur le même compte), noté.
  Bascules en pause : à la recharge de la semaine, personne ne relance ces sessions. Voky veut qu'elles repartent : une autre session leur
  écrit (`SendMessage`) deux minutes après l'heure de `veille --etat` (2026-12-26, huit sessions BUBU).
  Un agent qui finit juste après la coupure ne la cache plus.
- **Panne de réseau** (« Can't reach the API server », de moins de 6 h, état `coupée-réseau`) : dès que l'API répond et que le compte actif a
  du quota, il tape « Le réseau a coupé ; il est revenu. » et la suite. Un message par erreur, 5 min au moins entre deux ; après trois sans
  réponse de Claude, un par heure. Un agent de fond encore là : il attend. Jamais de changement de compte pour ça.
- **Après une relance ou une bascule** : la relance (démarrage de WSL, `reprise.py relance`) et la bascule notent les
  sessions qui travaillaient (`a-reprendre.json`) ; il leur tape « tu as été coupé, reprends » (motif `relance` ou
  `bascule`) dès qu'elles sont au repos et que le compte actif a du quota (sinon il bascule si l'autre compte en a).
  Reprise par Voky (un message de lui depuis), arrêtée ou SECOURS : retirée sans message.
- Il ne tape jamais dans une saisie qui contient déjà du texte (brouillon de Voky) : il le note une fois et réessaie
  chaque minute.
- Il tape seulement dans une session **au repos** (invite libre, ni menu ni travail en cours) ; une session qui a fini
  normalement ou attend une réponse de Voky n'est jamais relancée. Une coupure est reprise une seule fois ; sur account-b,
  coupée ou arrêtée, elle attend qu'account-b repasse sous ses 80 % (son reset) ou 17 h ; une arrêtée se reprend sur le compte
  actif s'il a du quota, sans bascule.
- **Session qui porte une tournée** (skill `tournee`) : à la place du message habituel, il tape « Reprends la tournée : lance
  `tournee.py suivantes <dépôt>` et continue sans attendre Voky ».
- **Boucle sans fin** : jamais sur account-b, à toute heure, même la nuit et le week-end. En pause, elle repart seule quand le compte actif
  redevient permis, avec du quota et la session au repos : un message par pause. Coupée puis passée sur account-b, elle attend le retour sur
  account-a. Si la bascule autonome n'est plus en pause, la boucle s'arrête à 97 % d'account-a (5 h ou semaine).
- Garde-fous : au plus une bascule autonome par 15 min ; rien pendant une bascule en cours (`bascule.lock`) ni pendant un
  autre tour ou la relance d'une session sur elle-même (`veille.lock`) ; jamais
  SECOURS ; compteur illisible → il ne fait rien et le note.
- Une bascule demandée par Voky (skill `basculer-compte`) **suspend** les bascules autonomes jusqu'au prochain reset
  de 5 h du compte devenu actif ; la reprise au reset continue.

## Étapes

1. Réponds d'après l'état, jamais de mémoire :
   `/usr/bin/python3 ~/.claude/bin/reprise.py veille --etat` (lecture seule : compteurs des deux profils, état de
   chaque session, sessions à reprendre, pause ou suspension, décision qu'il prendrait). Dis-le à Voky en mots, adresse de chaque compte
   comprise.
2. « Pourquoi ? » ou « qu'a-t-il fait ? » : lis le journal,
   `grep 'veille :' ~/.local/state/claude-reprise/journal.log | tail -40`. Chaque acte y est, avec l'écran relu
   après l'envoi ; une bascule autonome a aussi ses lignes `bascule :`.
   Boucle sans fin qui ne repart pas : `veille --etat` ne montre pas les tournées ; lis `pause_depuis` dans
   `~/.local/state/tournees/<dépôt>/tournee.json` et compare au compte actif.
3. Mettre en pause sur ordre de Voky : `/usr/bin/python3 ~/.claude/bin/reprise.py veille --pause` ; reprendre :
   `veille --reprendre`. La pause coupe les bascules autonomes **seulement** : la reprise au reset et la protection
   par relance continuent. Relis `veille --etat` et dis l'état obtenu.
4. Le veilleur tourne-t-il ? `systemctl --user list-timers claude-veille.timer` (prochain et dernier passage). Absent :
   les unités ne sont pas installées, dis-le à Voky ; l'installation est dans `SPEC.md` § Veilleur.

Fini quand Voky a l'état lu à l'étape 1 et, pour un « pourquoi », la ligne du journal qui l'explique.

## Limites connues

- Le compteur d'un compte est relu au plus toutes les 5 min (cache partagé avec la barre d'état ; 15 min après un
  refus 429) : une reprise au reset peut venir jusqu'à 5 min après l'heure annoncée.
- La connexion d'un compte au repos expire en ~8 h (seul un `claude` actif la rafraîchit) : la nuit, l'autre compte
  peut devenir illisible, donc non utilisable ; le veilleur attend alors le reset du compte actif.
- Les limites de la semaine par modèle (Fable) sont ignorées : les sessions tournent sur Opus.
- Sessions hors tmux (onglets VS Code) : jamais relancées.
- SECOURS suit la bascule autonome, même vers account-b au-dessus de 80 % : au repos, il ne consomme rien.
