"""Coupe la planche d'un GIF rendue par Nano Banana 3 (generer-nb3.py) en images, et écrit brut.gif et job.json pour
`animer-gif.py <original> <dossier> --reposer [--fenetre]`, qui le pose sur l'original sans appel payant.

Usage : decouper-planche.py <planche.png> <dossier/> --original <original.png> [--grille 2x4] [--ms 400] [--fenetre] [--sans-fantome] [--prompt <prompt.txt>]
  --grille : colonnes × rangées de la planche (2x4 par défaut : 8 images, Voky, 2026-12-11) ; --ms : durée d'une image (400 par défaut) ;
  --fenetre : planche opaque (illustration entière d'une case) ; sinon l'alpha de la planche est gardé, binaire au seuil 128.
La planche est coupée en cases égales (les grilles régulières le sont ; une planche à rangées inégales se refait, prompt « count them »).
Lit à côté de la planche son <planche>.usage.json (jetons) ; --prompt : le prompt envoyé, gardé dans job.json.
Écrit aussi cases/01.png … : les cases en couleurs pleines (RGBA), d'où --reposer tire element.webp (Voky, 2026-12-12)."""
import argparse, json, pathlib, sys
import numpy as np
from PIL import Image

TRANSPARENT = 255


def couper(a, colonnes, rangees, bord=3):
    """Les cases d'une planche (H, W, 4) en ordre de lecture, `bord` px ôtés de chaque côté (joint entre deux cases)."""
    H, W = a.shape[:2]
    xs = [round(c * W / colonnes) for c in range(colonnes + 1)]; ys = [round(r * H / rangees) for r in range(rangees + 1)]
    return [np.ascontiguousarray(a[ys[r] + bord:ys[r + 1] - bord, xs[c] + bord:xs[c + 1] - bord])
            for r in range(rangees) for c in range(colonnes)]


def en_indices(case, opaque):
    """Une case RGBA en image P : 255 couleurs sans tramage, indice 255 transparent (sauf planche opaque)."""
    q = Image.fromarray(np.ascontiguousarray(case[..., :3])).quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    i = np.asarray(q).copy()
    if not opaque: i[case[..., 3] < 128] = TRANSPARENT
    p = Image.fromarray(i.astype(np.uint8), 'P'); p.putpalette(q.getpalette()[:765] + [0, 0, 0])
    return p


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('planche'); ap.add_argument('dossier'); ap.add_argument('--original', required=True)
    ap.add_argument('--grille', default='2x4'); ap.add_argument('--ms', type=int, default=400)
    ap.add_argument('--fenetre', action='store_true'); ap.add_argument('--sans-fantome', action='store_true')
    ap.add_argument('--prompt')
    a = ap.parse_args(argv)
    colonnes, rangees = (int(v) for v in a.grille.lower().split('x'))
    pl = pathlib.Path(a.planche); out = pathlib.Path(a.dossier); out.mkdir(parents=True, exist_ok=True)
    arr = np.asarray(Image.open(pl).convert('RGBA'))
    if a.fenetre: arr = arr.copy(); arr[..., 3] = 255
    cases = couper(arr, colonnes, rangees)
    l, h = cases[0].shape[1], cases[0].shape[0]
    ims = [en_indices(c[:h, :l], a.fenetre) for c in cases]
    (out / 'cases').mkdir(exist_ok=True)              # les cases en couleurs pleines : le WebP d'animer-gif.py --reposer part d'elles
    for k, c in enumerate(cases, 1): Image.fromarray(c[:h, :l], 'RGBA').save(out / 'cases' / f'{k:02d}.png')
    ims[0].save(out / 'brut.gif', save_all=True, append_images=ims[1:], duration=a.ms, loop=0, disposal=2,
                **({} if a.fenetre else {'transparency': TRANSPARENT}), optimize=False)
    usage_f = pl.with_name(pl.name + '.usage.json')
    usage = json.loads(usage_f.read_text()) if usage_f.exists() else None
    prompt = pathlib.Path(a.prompt).read_text().rstrip('\n') if a.prompt else ''
    job = dict(images=len(ims), ms=a.ms, usage=usage, prompt=prompt, sans_fantome=a.sans_fantome, fenetre=a.fenetre,
               aligne_sur_l_original=dict(original=pathlib.Path(a.original).name, pose='aucune : brut.gif seul, --reposer le pose'))
    (out / 'job.json').write_text(json.dumps(job, indent=1, ensure_ascii=False) + '\n')
    print(f'brut.gif : {len(ims)} images de {l} × {h}, {a.ms} ms ; puis animer-gif.py {a.original} {out} --reposer'
          + (' --fenetre' if a.fenetre else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
