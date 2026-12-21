"""Retire le voile d'alpha d'une image Codex détourée : Codex rend ses parties opaques à 240-254 et pose un voile d'alpha de 1 à 15 sur
toute la toile (l'atelier de « Votre logiciel sur mesure », 2026-11-27) ; posé sur la page, le voile grise le ciel et le plein laisse
voir le fond à travers l'objet. Alpha jusqu'à VOILE → 0, dès PLEIN → 255 ; le bord antialiasé entre les deux et les couleurs ne
bougent pas. L'original reste à côté (<nom>-brut.png). Une image sans canal alpha ne change pas.
Usage : nettoyer-alpha.py <image.png> [sortie.png]   (appelé par generer-image-api.sh sur generated.png)
Lancer : uv run -q --with Pillow --with numpy python nettoyer-alpha.py …"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

VOILE, PLEIN = 15, 240


def main(argv):
    # registre des pics de mémoire (creneau/inscrire.py) : réserve sa mémoire, se mesure
    sys.path.append(str(Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire()
    src = Path(argv[0]); dst = Path(argv[1]) if len(argv) > 1 else src
    im = Image.open(src)
    if 'A' not in im.getbands(): print(f'{src} : sans canal alpha, inchangée'); return
    a = np.asarray(im.convert('RGBA')).copy(); al = a[..., 3]
    voile, plein = (al > 0) & (al <= VOILE), (al >= PLEIN) & (al < 255)
    print(f'{src} : voile (alpha 1 à {VOILE}) {int(voile.sum())} px, plein inachevé (alpha {PLEIN} à 254) {int(plein.sum())} px, '
          f'bord gardé (alpha {VOILE + 1} à {PLEIN - 1}) {int(((al > VOILE) & (al < PLEIN)).sum())} px')
    if dst == src: im.save(src.with_name(src.stem + '-brut.png'))
    al[voile] = 0; al[plein] = 255; Image.fromarray(a, 'RGBA').save(dst)
    print(f'{dst} : après, voile 0 px, plein inachevé 0 px')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit('usage : nettoyer-alpha.py <image.png> [sortie.png]')
    main(sys.argv[1:])
