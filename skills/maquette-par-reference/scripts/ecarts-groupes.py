"""Écarts entre les groupes du décor d'une image (le décor tiré, sans interface), contre la règle des 20 % de Voky (2026-11-19).
Un groupe = une tache d'éléments (pixels saturés ou sombres) après fermeture ; étincelles et petites taches ignorées.
Usage : ecarts-groupes.py <décor.png> [y0] [seuil_px] [aire_min]  → chaque groupe (boîte) et chaque paire plus proche que le seuil.
y0 : haut de l'écran 2 (1080 au bureau) ; seuil : 20 % de la largeur de l'image par défaut. Code 1 si une paire est trop proche.
Lancer : uv run -q --with Pillow --with numpy --with scipy python ecarts-groupes.py <décor.png>"""
import sys, pathlib
if __name__ == '__main__':   # s'inscrit au registre des pics de mémoire avant de lire l'image (creneau/inscrire.py)
    sys.path.append(str(pathlib.Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire((0, 1))   # 1 : une paire trop proche
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = sys.argv[1]; y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
seuil = int(sys.argv[3]) if len(sys.argv) > 3 else None; aire_min = int(sys.argv[4]) if len(sys.argv) > 4 else 12000
img = Image.open(src); seuil = seuil or round(0.2 * img.width)
im = np.asarray(img.convert('HSV')).astype(float) / 255
s, v = im[..., 1], im[..., 2]
rgb = np.asarray(img.convert('RGB')).astype(float)
# le ciel : sa teinte dominante parmi les pixels clairs et bleutés (un ciel turquoise est assez saturé pour passer pour un élément)
clairs = rgb[(rgb.mean(-1) > 170) & (rgb[..., 2] > rgb[..., 0] + 20)]
q = (clairs // 4) * 4; cles, nb = np.unique(q, axis=0, return_counts=True); ciel = cles[nb.argmax()] + 2
pres_du_ciel = np.sqrt(((rgb - ciel) ** 2).sum(-1)) < 45
nuage = (v > 0.85) & (s < 0.22)
elem = ((s > 0.30) | (v < 0.55)) & ~pres_du_ciel & ~nuage
elem[:y0] = False
elem = nd.binary_opening(elem, iterations=2)
ferme = nd.binary_closing(nd.binary_dilation(elem, iterations=18), iterations=6)
lab, n = nd.label(ferme)
boites, masques = [], []
for i, sl in enumerate(nd.find_objects(lab), 1):
    if sl is None: continue
    zone = (lab[sl] == i) & elem[sl]
    if zone.sum() < aire_min: continue
    boites.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, int(zone.sum()))); masques.append((lab == i) & elem)
ordre = sorted(range(len(boites)), key=lambda k: (boites[k][1], boites[k][0]))
boites = [boites[k] for k in ordre]; masques = [masques[k] for k in ordre]
for k, (x0, y_0, x1, y1, a) in enumerate(boites):
    print(f'G{k}: x {x0}-{x1} y {y_0}-{y1} (aire {a})')
# distance vraie entre deux groupes : la plus courte entre leurs pixels (une boîte englobante se trompe sur un paysage en L)
distances = [nd.distance_transform_edt(~m) for m in masques]
ecart = lambda i, j: float(distances[i][masques[j]].min())
proches = [(round(e), i, j) for i in range(len(boites)) for j in range(i + 1, len(boites)) if (e := ecart(i, j)) < seuil]
for e, i, j in sorted(proches):
    print(f'trop proches : G{i} et G{j}, {e} px (seuil {seuil})')
print(f'ciel #%02x%02x%02x ; {len(boites)} groupes, {len(proches)} paire(s) sous {seuil} px' % tuple(int(c) for c in ciel))
sys.exit(1 if proches else 0)
