#!/usr/bin/env python3
"""Poser un élément redessiné par Codex sur la boîte de l'élément de la page (skill isoler-par-redessin).

Usage : poser.py <element.png> <x0,y0,x1,y1> <sortie.png> [--page page.png]
L'élément est rogné à son contour (alpha) puis bordé de MARGE px transparents (rogné au ras, une forme retournée en miroir se lit
« coupée » au contrôle 4 de verifier-montage, kumo 2026-12-09), écrit dans la sortie, et sa pose se calcule sur la hauteur de la boîte, centrée : Codex
écarte un peu les signes (Yier de kumo : 1,42 de large pour 1 de haut contre 1,30), la hauteur du corps reste juste.
Avec --page : écart à la page sous l'élément posé, médiane et part des pixels à plus de 60 (0 à 255, plus grand canal).
Imprime en JSON la pose (left, top, width, height, pour le montage) et les écarts.
"""
import argparse, json


MARGE = 2


def poser(taille, boite, marge=0):
    """La pose d'une image rognée de taille (largeur, hauteur), bordée de marge px, sur boite : le contour prend la hauteur, centré."""
    w, h = taille; x0, y0, x1, y1 = boite; s = (y1 - y0) / h
    largeur, hauteur = round((w + 2 * marge) * s), round((h + 2 * marge) * s)
    return {'left': round((x0 + x1) / 2 - largeur / 2), 'top': round(y0 - marge * s), 'width': largeur, 'height': hauteur}


if __name__ == '__main__':
    import numpy as np
    from PIL import Image
    ap = argparse.ArgumentParser(); ap.add_argument('element'); ap.add_argument('boite'); ap.add_argument('sortie')
    ap.add_argument('--page'); a = ap.parse_args()
    e = Image.open(a.element).convert('RGBA'); e = e.crop(e.getchannel('A').getbbox()); contour = e.size
    b = Image.new('RGBA', (contour[0] + 2 * MARGE, contour[1] + 2 * MARGE), (0, 0, 0, 0)); b.paste(e, (MARGE, MARGE)); e = b; e.save(a.sortie)
    boite = tuple(int(v) for v in a.boite.split(',')); pose = poser(contour, boite, MARGE); sortie = {'pose': pose}
    if a.page:
        page = np.asarray(Image.open(a.page).convert('RGB')).astype(int); H, W = page.shape[:2]
        p = np.asarray(e.resize((pose['width'], pose['height']), Image.LANCZOS)).astype(int)
        x, y = pose['left'], pose['top']; xa, ya = max(x, 0), max(y, 0); xb, yb = min(x + pose['width'], W), min(y + pose['height'], H)
        p = p[ya - y:yb - y, xa - x:xb - x]; m = p[..., 3] > 200; d = np.abs(p[..., :3] - page[ya:yb, xa:xb]).max(-1)[m]
        sortie.update(ecart_median=int(np.median(d)) if d.size else None, part_60=round(float((d > 60).mean()), 3) if d.size else None)
    print(json.dumps(sortie))
