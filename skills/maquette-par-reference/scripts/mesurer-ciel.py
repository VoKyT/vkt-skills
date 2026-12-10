"""Part du ciel turquoise visible dans une page ou une miniature, et son verdict : 25 % à 5 points près, 20 à 30 % (Voky,
2026-12-07, sur kumo : « cette règle des 25 % de background, c'est vraiment excellent », à noter aussi pour ACME). Moins :
la page est trop pleine (une page agrandie de kumo à 12 %) ; plus : trop vide (des cartes dans le ciel ouvert, 32 à 45 %). Un pixel
est du ciel s'il a la teinte turquoise claire du fond (#a2e0f5 au plus foncé, plus pâle près des nuages) ; les bleus vifs de
l'interface (#0058e0) n'en sont pas. Code 1 si une image sort de la norme.

Usage : uv run --with Pillow --with numpy python mesurer-ciel.py <image>... [--masque <dossier>]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

TEINTE = (180, 212)      # degrés : turquoise clair du ciel
SATURATION = (0.12, 0.6)  # sous 0.12, blanc ou nuage ; au-dessus de 0.6, bleu vif de l'interface
CLARTE = 0.82
CIBLE = 0.25
ECART = 0.05  # 20 à 30 % (Voky, 2026-12-07 : « j'autorise entre 20 et 30 »)


def masque_ciel(image: Image.Image) -> np.ndarray:
    hsv = np.asarray(image.convert("RGB").convert("HSV")).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    return (h >= TEINTE[0]) & (h <= TEINTE[1]) & (s >= SATURATION[0]) & (s <= SATURATION[1]) & (v >= CLARTE)


def part_ciel(image: Image.Image) -> float:
    return float(masque_ciel(image).mean())


def superposer(image: Image.Image) -> Image.Image:
    """L'image, le ciel compté peint en magenta : la preuve de ce que la mesure compte."""
    rgb = np.asarray(image.convert("RGB")).copy()
    rgb[masque_ciel(image)] = (255, 0, 200)
    return Image.fromarray(rgb)


if __name__ == "__main__":
    args = sys.argv[1:]
    dossier = None
    if "--masque" in args:
        k = args.index("--masque"); dossier = Path(args[k + 1]); del args[k:k + 2]; dossier.mkdir(parents=True, exist_ok=True)
    hors = 0
    for chemin in args:
        im = Image.open(chemin)
        part = part_ciel(im)
        dans = abs(part - CIBLE) <= ECART + 1e-9
        hors += not dans
        print(f"{part * 100:5.1f} %  {'dans la norme' if dans else 'hors norme'}  {chemin}")
        if dossier:
            superposer(im).save(dossier / (Path(chemin).parent.parent.name + "-" + Path(chemin).name))
    sys.exit(1 if hors else 0)
