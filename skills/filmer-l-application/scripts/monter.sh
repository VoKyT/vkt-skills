#!/usr/bin/env bash
# monter.sh <dossier d'images 00000.png…> <sortie sans extension> [images par seconde]
# Rend <sortie>.mp4, <sortie>.webp (l'image d'attente) et <sortie>-planche.png (une image par seconde).
set -euo pipefail
images=$1 sortie=$2 ips=${3:-30}
ffmpeg -v error -y -framerate "$ips" -i "$images/%05d.png" -an -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
  -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -movflags +faststart "$sortie.mp4"
ffmpeg -v error -y -i "$images/00000.png" -c:v libwebp -quality 88 "$sortie.webp"
ffmpeg -v error -y -i "$sortie.mp4" -vf "fps=1,scale=240:-1,tile=10x4" -frames:v 1 "$sortie-planche.png"
ls -l "$sortie.mp4" "$sortie.webp" | awk '{print $5, $9}'
ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv=p=0 "$sortie.mp4"
