#!/usr/bin/env bash
# Une image par Codex (CLI local, outil image_gen), par le skill generate2dmedia.
# Usage : generer-image.sh <prompt.txt> <dossier de sortie neuf> [image de référence…]
# Sortie : <dossier>/generated.png (voile d'alpha retiré : nettoyer-alpha.py ; l'original en generated-brut.png), et une ligne JSON
# d'état sur la sortie standard.
# Le registre des appels vit hors du dépôt, un par projet (voir plus bas). Pillow est fourni par uv, sans rien installer.
# Plafond : les réglages de Voky bloquent la génération (FORGE_SESSION_IMAGES=0). Il l'a levé pour
# cette méthode le 2026-11-18 ; ce script s'en tient à MAQUETTE_IMAGES_MAX par fenêtre de 12 h (16).
set -uo pipefail
[ $# -ge 2 ] || { echo "usage : generer-image.sh <prompt.txt> <dossier de sortie neuf> [référence…]" >&2; exit 2; }
prompt=$(realpath "$1"); sortie=$(realpath -m "$2"); shift 2
refs=(); for r in "$@"; do refs+=(--reference "$(realpath "$r")"); done
mkdir -p "$(dirname "$sortie")"
# Un registre par projet, hors du dépôt et commun à ses worktrees : c'est lui qui tient le plafond.
commun=$(git -C "$(dirname "$sortie")" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) \
  && projet=$(basename "$(dirname "$commun")") || projet=$(basename "$PWD")
forge="${MAQUETTE_REGISTRE:-${XDG_STATE_HOME:-$HOME/.local/state}/maquette-par-reference/$projet}"; mkdir -p "$forge"
echo "registre du plafond : $forge" >&2
uv run -q --with "Pillow>=10.1" python "$HOME/.claude/plugins/marketplaces/agent-sprite-forge/skills/generate2dmedia/scripts/cli_media.py" \
  image --route codex-cli --prompt-file "$prompt" "${refs[@]}" --output-dir "$sortie" --project-dir "$forge" \
  --execute --timeout 900 --session-images "${MAQUETTE_IMAGES_MAX:-16}" --purpose "maquette par référence"
code=$?
# Le voile d'alpha de Codex (1 à 15 sur toute la toile, plein à 240-254) retiré à l'entrée de la chaîne ; l'original : generated-brut.png
[ -f "$sortie/generated.png" ] && uv run -q --with Pillow --with numpy python "$(dirname "$(realpath "$0")")/nettoyer-alpha.py" "$sortie/generated.png" >&2
exit $code
