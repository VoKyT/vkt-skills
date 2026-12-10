"""Pose une teinte exacte sur le ciel seul d'une page (pixels proches de la teinte du ciel d'origine, en Lab),
nuages, décor et interface gardés. Pour proposer des teintes à Voky sans appel à l'API ; la page finale se refait à l'API.
Usage : teinter-ciel.py <page.png> <ciel_d_origine #hex> <sortie.png> <teinte #hex>
Lancer : uv run -q --with Pillow --with numpy python teinter-ciel.py …  Pixels à moins de 13 en Lab du ciel d'origine : teinte pleine ; fondu jusqu'à 25."""
import sys, pathlib
if __name__ == '__main__':   # s'inscrit au registre des pics de mémoire avant de lire l'image (creneau/inscrire.py)
    sys.path.append(str(pathlib.Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire()
import numpy as np
from PIL import Image
src, orig, out, cible = sys.argv[1:5]
def s2l(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def l2s(c): return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32); W = np.array([0.95047, 1.0, 1.08883], np.float32)
def vers_lab(rgb):
    xyz = s2l(rgb) @ M.T / W
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def vers_rgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1); xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * W
    return np.clip(l2s(xyz @ np.linalg.inv(M).T), 0, 1)
hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
im = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255
lab = vers_lab(im); o = vers_lab(hexa(orig)[None, None])[0, 0]; c = vers_lab(hexa(cible)[None, None])[0, 0]
d = np.sqrt(((lab - o) ** 2).sum(-1))
poids = np.clip((25 - d) / 12, 0, 1)[..., None]
res = vers_rgb(lab + poids * (c - o))
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(out)
print(out, 'pixels du ciel touchés en plein : %.0f %%' % (100 * (poids[..., 0] >= 1).mean()))
