---
name: caler-fenetres
description: Use when Voky asks about the 5-hour window alignment (« calage », « pourquoi le reset tombe à 13h10 et pas à 12h ? », « cale les fenêtres maintenant », « le calage a-t-il marché ce matin ? »), or wants the resets of his Claude accounts at fixed hours.
---

# Caler les fenêtres de 5 h

La fenêtre de 5 h d'un compte s'ouvre à son premier message et se réinitialise 5 h plus tard. Le **calage** envoie un
message d'un mot (`claude -p ok --model haiku`, sans outils, dossier de travail à part, sans fiche au registre) à
chaque profil connecté, à **7h, 12h, 17h et 22h** (`claude-calage.timer`, `reprise.py calage`). Sur un compte au repos,
il ouvre la fenêtre ; les resets tombent alors à 12h, 17h, 22h et 03h. Le quoi : `~/.claude/SPEC.md` § Calage.

## Pourquoi ces heures

- Heures fixes choisies par Voky (2026-12-08) : sans calage, le premier message venu décide de l'heure du reset.
- 7h ouvre la fenêtre du matin, donc le premier reset de la journée tombe à 12h.
- Pourquoi 12h (Voky) : il use la fenêtre de 7h en deux heures, puis en a une neuve à midi ;
  quatre fenêtres par jour. 10h écarté : trop tôt pour la remplir.
- Chaque heure suivante (12h, 17h, 22h) rouvre la fenêtre à l'instant où la précédente se ferme : la chaîne reste
  calée. 22h donne un reset à 03h, que le veilleur (skill `relancer-apres-limite`) attend la nuit.
- Quatre messages par compte et par jour, pas plus (non-objectif de la spec).

## Glissement accepté

Un message tombé dans une fenêtre déjà ouverte ne change rien (décision de Voky, `3a`). Après une grosse nuit, la
fenêtre ouverte par le travail (ex. reprise à 03h10 → reset à 08h10) recouvre 7h : le reset reste à 08h10, puis la
chaîne glisse pour la journée (13h10…) jusqu'à un calage qui tombe sur un compte au repos. C'est voulu : il n'y a
rien à corriger.

## Étapes

1. « Le calage a-t-il marché ? » : `grep 'calage :' ~/.local/state/claude-reprise/journal.log | tail -20`. Par
   profil : compteur avant et après, et le verdict : `ouverte` (le reset est passé à ≈ heure + 5 h), `deja ouverte`
   (glissement ci-dessus), `echec: …` (lis la raison). Dis-le à Voky avec l'heure de reset de chaque compte.
2. Caler maintenant, sur ordre de Voky : `/usr/bin/python3 ~/.claude/bin/reprise.py calage` (tous les profils connectés) ou
   `reprise.py calage --profil N` (un seul). Chaque appel consomme un message du compte : ne vise pas un compte
   protégé proche de ses plafonds (account-b à 80 % de sa fenêtre de 5 h ou de sa semaine, de 9 h à 17 h en semaine, ADR 0016)
   sans que Voky l'ait dit.
3. Le minuteur tourne-t-il ? `systemctl --user list-timers claude-calage.timer`. Une heure manquée (WSL éteint)
   n'est pas rattrapée (`Persistent=false`) : le calage suivant reprend la chaîne.

Fini quand Voky a, par profil, le verdict lu au journal et l'heure de reset qui en découle.

## Effet mesuré

Sur un compte au repos, le message ouvre la fenêtre (2026-12-08 : 07h account-b → reset 11h59 ; 12h les deux → 16h59 et
17h00). Le compteur ne la montre qu'après ~30 s : le calage relit à 30 s puis 60 s avant de noter un échec. Un
`echec: fenêtre non ouverte` noté après ces relectures est un vrai écart : dis-le à Voky, ne relance pas le calage.
