#!/usr/bin/env python3
"""Le carré d'un élément de la page, l'élément au centre, à faire redessiner seul par Codex (skill isoler-par-redessin).

Usage : cadrer.py <page.png> <x0,y0,x1,y1> <sortie.png> [--marge 1.25]
Le côté vaut 1,25 fois le plus grand côté de l'élément ; un élément plus de 1,6 fois plus large que haut (un mot dessiné) prend un
cadre 3:2, sinon le carré emporte toute la scène autour. Le cadre glisse pour rester dans la page. Un cadre de moins de 1 024 px
est agrandi à 1 024 : Codex lit mieux un grand dessin. Écrit la sortie, imprime en JSON la boîte, le cadre et l'agrandissement.
"""
import argparse, json, math


def carre(taille, boite, marge=1.25, large=1.6):
    """Le cadre (x0, y0, x1, y1) autour de boite dans une page de taille (H, W)."""
    H, W = taille; x0, y0, x1, y1 = boite; l, h = x1 - x0, y1 - y0
    if l > large * h:
        lc = math.ceil(l * marge); hc = round(lc / 1.5)
        if hc < h * marge: hc = math.ceil(h * marge); lc = round(hc * 1.5)
    else: lc = hc = math.ceil(max(l, h) * marge)
    lc, hc = min(lc, W), min(hc, H)
    cx0 = min(max(round((x0 + x1) / 2 - lc / 2), 0), W - lc); cy0 = min(max(round((y0 + y1) / 2 - hc / 2), 0), H - hc)
    return cx0, cy0, cx0 + lc, cy0 + hc


if __name__ == '__main__':
    from PIL import Image
    ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('boite'); ap.add_argument('sortie')
    ap.add_argument('--marge', type=float, default=1.25); a = ap.parse_args()
    page = Image.open(a.page).convert('RGB'); boite = tuple(int(v) for v in a.boite.split(','))
    cadre = carre((page.height, page.width), boite, a.marge); c = page.crop(cadre); k = max(1.0, 1024 / max(c.size))
    if k > 1: c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    c.save(a.sortie); print(json.dumps({'boite': list(boite), 'carre': list(cadre), 'echelle': round(k, 3)}))
