#!/usr/bin/env python3
"""Un écran est-il vif ? Part de l'image couverte par des couleurs claires et vives, et nombre de teintes.

usage : couleurs-ecran.py [--seuil 12] [--teintes 2] <image>…   (une image par hauteur de téléphone)
Une teinte compte si elle couvre 2 % de l'image. Sortie 1 si un écran est trop uni.
Le fond très pâle de la page (écart entre canaux sous 22) ne compte pas : c'est lui qui rend un écran uni.
"""
import argparse, colorsys, sys
from PIL import Image

def mesure(chemin):
    im = Image.open(chemin).convert('RGB')
    im = im.resize((120, max(1, 120 * im.height // im.width)), Image.NEAREST)
    pixels = list(getattr(im, 'get_flattened_data', im.getdata)()); teintes = {}
    for r, g, b in pixels:
        if min(r, g, b) > 140 and max(r, g, b) - min(r, g, b) > 22:
            t = int(((colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[0] * 360 + 15) % 360) // 30)
            teintes[t] = teintes.get(t, 0) + 1
    n = len(pixels)
    return 100 * sum(teintes.values()) / n, sum(v / n >= .02 for v in teintes.values())

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('images', nargs='+')
    p.add_argument('--seuil', type=float, default=12); p.add_argument('--teintes', type=int, default=2)
    a = p.parse_args(); unis = 0
    for c in a.images:
        part, nb = mesure(c); uni = part < a.seuil or nb < a.teintes; unis += uni
        print(f"{'UNI ' if uni else 'vif '} {part:5.1f} % {nb} teinte(s)  {c}")
    sys.exit(bool(unis))
