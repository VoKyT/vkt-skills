#!/usr/bin/env bash
# Le contour utile d'une image détourée, en fractions de sa taille : « x 0.078-0.845 y 0.069-0.888 ».
# Sert à poser une image par ce qu'elle montre, et non par ses marges transparentes.
# Usage : contour-alpha.sh <image avec canal alpha>…
set -euo pipefail
# Registre des pics de mémoire : réserve sa mémoire, se mesure (creneau/inscrire.sh du même arbre que ce script).
source "$(dirname "$(realpath "$0")")/../../../creneau/inscrire.sh"
creneau_inscrire maquette-par-reference/contour-alpha 0 "$@"
for f in "$@"; do
  n=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 -- "$f")
  # Le nom du fichier et la largeur passent en arguments : rien n'est collé dans le code Python.
  ffmpeg -loglevel error -i "$f" -vf alphaextract -f rawvideo -pix_fmt gray - | python3 -c '
import sys
nom, n = sys.argv[1], int(sys.argv[2])
d = sys.stdin.buffer.read(); h = len(d) // n
rows = [y for y in range(h) if max(d[y*n:(y+1)*n]) > 40]
cols = [x for x in range(n) if max(d[x::n]) > 40]
print(nom, "%dx%d" % (n, h), "x %.3f-%.3f y %.3f-%.3f" % (cols[0]/n, (cols[-1]+1)/n, rows[0]/h, (rows[-1]+1)/h))
' "$f" "$n"
done
