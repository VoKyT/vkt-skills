"""mouvement.py <gif>… : amplitude du mouvement d'un GIF : part des pixels (dans l'union opaque) qui changent de plus de 40 entre
une image et la précédente, et entre chaque image et l'image 1 ; à 600 px de large pour comparer des GIF de tailles différentes."""
import sys
import numpy as np
from PIL import Image, ImageSequence
for f in sys.argv[1:]:
    g = Image.open(f); fr = [x.convert('RGBA') for x in ImageSequence.Iterator(g)]
    w = 600; h = round(fr[0].size[1] * w / fr[0].size[0])
    a = [np.asarray(x.resize((w, h), Image.LANCZOS)).astype(int) for x in fr]
    def part(p, q):
        u = (p[..., 3] > 128) | (q[..., 3] > 128)
        d = (np.abs(p[..., :3] - q[..., :3]).max(-1) > 40) | ((p[..., 3] > 128) != (q[..., 3] > 128))
        return (d & u).sum() / u.sum() * 100
    suiv = [part(a[i], a[(i + 1) % len(a)]) for i in range(len(a))]; prem = [part(a[0], x) for x in a[1:]]
    print(f"{f.split('/')[-1]:18} {len(a):2} images : d'une image à la suivante {np.mean(suiv):4.1f} % (max {max(suiv):4.1f}) ; image 1 contre les autres : max {max(prem):4.1f} %")
