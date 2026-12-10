#!/usr/bin/env bash
# Pose la référence et la capture l'une contre l'autre, à la même taille, pour les comparer à l'œil.
# Usage : comparer.sh <référence> <capture> <sortie.png> [cote|pile] [rognage de la référence l:h:x:y]
#   cote : côte à côte (pages hautes, mobile) ; pile : l'une sur l'autre (pages larges, bureau, tablette).
#   Le rognage retire d'une référence ce qui n'est pas la page (cadre de téléphone, marges).
# La capture est étirée à la taille de la référence : un écart de proportion se lit donc comme un décalage.
set -euo pipefail
[ $# -ge 3 ] || { echo "usage : comparer.sh <référence> <capture> <sortie.png> [cote|pile] [l:h:x:y]" >&2; exit 2; }
# Registre des pics de mémoire : réserve sa mémoire, se mesure (creneau/inscrire.sh du même arbre que ce script).
source "$(dirname "$(realpath "$0")")/../../../creneau/inscrire.sh"
creneau_inscrire maquette-par-reference/comparer 0 "$@"
ref=$1; cap=$2; out=$3; sens=${4:-pile}; rogne=${5:-}
pre="[0]"; [ -n "$rogne" ] && pre="[0]crop=$rogne,"
if [ "$sens" = cote ]; then taille="scale=-2:1300"; pile="hstack"; else taille="scale=1280:-2"; pile="vstack"; fi
ffmpeg -y -loglevel error -i "$ref" -i "$cap" -filter_complex "${pre}${taille}[a];[1][a]scale2ref[b][a2];[a2][b]${pile}" -frames:v 1 "$out"
echo "$out"
