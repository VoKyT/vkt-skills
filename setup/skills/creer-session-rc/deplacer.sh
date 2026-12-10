#!/usr/bin/env bash
# Déplace une session rc durable dans ~/projects : attend la fin de son claude (/exit de Voky), ferme sa
# tmux, la relance par `reprise.py rc NOM ~/projects --projet P` (conversation neuve, même nom).
# Usage, dans une tmux d'attente qui survit à la session (copie du script hors dépôt, voir SKILL.md § Déplacer) :
#   deplacer.sh NOM ~/projects/<projet>
# Journal : <dossier d'état de la reprise>/deplacer-NOM.log. Essai à blanc : REPRISE remplace la commande reprise.py.
set -u
nom=$1
projet=$2
reprise=${REPRISE:-"python3 $HOME/.claude/bin/reprise.py"}
journal=${JOURNAL:-"${CLAUDE_REPRISE_ETAT:-$HOME/.local/state/claude-reprise}/deplacer-$nom.log"}
dire() { echo "$(date '+%F %T') $nom : $*" >> "$journal"; }

volet=$(tmux display -p -t "=$nom:" '#{pane_pid}' 2>/dev/null) || { dire "pas de session tmux $nom"; exit 1; }
dire "attente de la fin de claude (volet $volet)"
# claude est l'enfant du bash -lic du volet ; après /exit, le volet garde un bash (« [sortie code N] »).
while pgrep -P "$volet" -f -- "--remote-control $nom( |$)" >/dev/null; do sleep 5; done

dire "claude fini ; tmux fermée, relance dans $HOME/projects avec le projet $projet"
tmux kill-session -t "=$nom" 2>/dev/null
sleep 2
$reprise rc "$nom" "$HOME/projects" --projet "$projet" >> "$journal" 2>&1 || { dire "reprise.py rc a échoué"; exit 1; }

for _ in $(seq 1 12); do
  sleep 5
  ecran=$(tmux capture-pane -p -t "=$nom:" 2>/dev/null)
  if grep -q "one you trust" <<<"$ecran"; then   # dialogue de confiance : « No, exit » est présélectionné
    tmux send-keys -t "=$nom:" Down; sleep 1; tmux send-keys -t "=$nom:" Enter
  fi
  if grep -q "remote-control is active" <<<"$ecran"; then
    dire "relancée : $(grep -o 'https://claude.ai/code/session_[A-Za-z0-9]*' <<<"$ecran" | head -1)"
    exit 0
  fi
done
dire "ni « remote-control is active » ni URL après 60 s : à vérifier (tmux capture-pane -p -t $nom:)"
exit 1
