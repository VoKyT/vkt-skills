"""Sème les trois formes d'un objet répété (nuages, étoiles, fleurs) dans le ciel libre d'une page (skill repeter-en-trois-formes) :
chaque pose prend la forme la moins servie, une taille de 0,6 à 1,2 fois la sienne, un miroir une fois sur deux, et la place libre
la plus éloignée des formes déjà posées parmi ESSAIS tirées au sort ; jamais hors du ciel libre ni à moins de `ecart` px d'une
autre forme (par défaut 5 % de la largeur de la page : Voky, 2026-12-10, « que tous les objets aient un petit espace pour être
visibles »). Avec `hauteur`, chaque forme se pose à une hauteur visible de 0,85 à 1,15 fois cette valeur (la hauteur cible de
proportions.py, skill respecter-les-proportions) au lieu de TAILLES. Avec `une_fois` (--une-fois ; skill objets-du-champ-lexical :
une seule forme par objet de décor), chaque forme se pose une seule fois, dans l'ordre, à `ecart` px au moins des autres poses et des
blocs (le hors-libres), sans miroir ni cible ; une forme sans place se dit sur stderr et se saute. Sinon, s'arrête quand la part de la page encore en ciel visible
descend à la cible, ou faute de place (message sur stderr). Même graine, même semis.

  ciel    masque du ciel visible : le ciel de mesurer-ciel.py (maquette-par-reference) sur une capture de l'artboard sans les
          formes ; la cible porte sur lui, comme la mesure finale.
  libres  le ciel érodé de `marge` px : les places permises (ni bloc HTML, ni élément, ni bande du sol à moins de 24 px : un GIF
          qui bouge reste dégagé). Une page à 28 % de ciel visible n'a que 16 % de ciel libre : la cible ne se compare pas à lui.

Usage (uv run -q --with Pillow --with numpy --with scipy python semer.py …) :
  semer.py --capture <capture.png> --formes <a.png> <b.png> <c.png> [--cible 0.25] [--graine 1] [--marge 24] [--ecart <px>] [--hauteur <px>] [--une-fois] > poses.json
  semer.py --libres <libres.png> [--ciel <ciel.png>] --formes …          (masques déjà faits ; ciel = libres par défaut)
Chaque pose : {"forme": i, "x": …, "y": …, "largeur": …, "miroir": …} (px de la page, coin haut gauche ; hauteur à l'échelle).
"""
import importlib.util, json, pathlib, sys

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
from scipy.signal import fftconvolve

SKILLS = pathlib.Path(__file__).resolve().parents[2]


def _module(skill, script):
    chemin = SKILLS / skill / 'scripts' / script
    spec = importlib.util.spec_from_file_location(chemin.stem.replace('-', '_'), chemin); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


PROPORTIONS = _module('respecter-les-proportions', 'proportions.py')   # hauteur visible et seuil d'alpha : une seule source
ALPHA = PROPORTIONS.ALPHA
TAILLES = (0.6, 1.2)   # largeur posée, en fois la largeur de la forme (elle-même à l'échelle de la page)
HAUTEURS = (0.85, 1.15)  # avec --hauteur : hauteur visible posée, en fois la hauteur donnée (Voky, 2026-12-10 : tailles respectées)
ESSAIS = 64            # places libres tirées au sort à chaque pose ; la plus éloignée des formes posées l'emporte
MARGE = 24             # px : autour des blocs et des éléments (érosion de libres)
ECART = 0.05           # entre deux formes, en part de la largeur de la page (Voky, 2026-12-10 : 5 %, 96 px à 1920)
CIBLE = 0.25           # part de la page encore en ciel libre à laquelle le semis s'arrête (docs : 25 % de ciel visible, 20 à 30)


def masque_ciel(image):
    """Le ciel turquoise clair d'une image : la définition de mesurer-ciel.py (maquette-par-reference), une seule source."""
    return _module('maquette-par-reference', 'mesurer-ciel.py').masque_ciel(image)


def libres_depuis(capture, marge=MARGE):
    """Le ciel libre d'une capture de l'artboard sans les formes : son ciel (mesurer-ciel.py), à plus de `marge` px de tout le reste."""
    return nd.distance_transform_edt(masque_ciel(capture)) > marge


def empreinte(forme, largeur, miroir):
    """Masque h × largeur de la forme posée : mise à `largeur` px, proportions gardées, retournée si `miroir`, alpha ≥ ALPHA."""
    im = forme.convert('RGBA'); h = max(1, round(im.height * largeur / im.width))
    im = im.resize((largeur, h), Image.LANCZOS)
    return np.asarray(ImageOps.mirror(im) if miroir else im)[..., 3] >= ALPHA


def _placer(interdit, e, loin, rng):
    """Coin (y, x) d'une place où l'empreinte e ne touche aucun pixel interdit, la plus éloignée des formes posées (`loin` : distance
    aux formes, None s'il n'y en a pas) parmi ESSAIS tirées au sort ; None s'il n'y en a aucune."""
    h, w = e.shape
    if h > interdit.shape[0] or w > interdit.shape[1]: return None
    conflits = fftconvolve(interdit.astype(np.float32), e[::-1, ::-1].astype(np.float32), mode='valid')
    ys, xs = np.nonzero(conflits < 0.5)
    if not ys.size: return None
    k = rng.choice(ys.size, size=min(ESSAIS, ys.size), replace=False)
    if loin is None: j = k[0]
    else: j = k[np.argmax(loin[ys[k] + h // 2, xs[k] + w // 2])]
    return int(ys[j]), int(xs[j])


def semer(libres, formes, cible=CIBLE, graine=1, marge=MARGE, ciel=None, ecart=None, hauteur=None, une_fois=False):
    """Liste des poses (voir le module) ; `hauteur` : hauteur visible visée en px (HAUTEURS autour), sinon TAILLES ; `une_fois` :
    chaque forme une fois (voir le module) ; [] et un message sur stderr si le ciel visible (`ciel`, `libres` par défaut) est déjà
    sous la cible ou s'il n'y a aucune place."""
    libres = np.asarray(libres, bool); ciel = libres if ciel is None else np.asarray(ciel, bool); rng = np.random.default_rng(graine)
    ecart = round(ECART * libres.shape[1]) if ecart is None else ecart
    if hauteur is None: bornes = [TAILLES] * len(formes)                                # en fois la largeur de chaque forme
    else: bornes = [tuple(hauteur * k / PROPORTIONS.hauteur_visible(f, f.width) for k in HAUTEURS) for f in formes]
    occupe = np.zeros_like(libres); interdit = ~libres; usages = [0] * len(formes); poses = []
    if une_fois: return _une_fois(libres, formes, bornes, ecart, rng)
    part = float(ciel.mean())
    if part <= cible:
        print(f'semer : ciel visible {part * 100:.1f} %, déjà sous la cible ({cible * 100:.0f} %) : rien à semer', file=sys.stderr)
        return []
    while part > cible:
        place = None; loin = nd.distance_transform_edt(~occupe) if occupe.any() else None
        for i in sorted(range(len(formes)), key=lambda i: (usages[i], rng.random())):   # la forme la moins servie d'abord
            miroir = usages[i] % 2 == 1
            for f in (rng.uniform(*bornes[i]), bornes[i][0]):                              # sa taille tirée, puis la plus petite
                e = empreinte(formes[i], max(1, round(formes[i].width * f)), miroir)
                yx = _placer(interdit, e, loin, rng)
                if yx: place = (i, e, yx, miroir); break
            if place: break
        if not place:
            print(f'semer : faute de place après {len(poses)} formes, ciel visible {part * 100:.1f} % (cible {cible * 100:.0f} %)',
                  file=sys.stderr)
            break
        i, e, (y, x), miroir = place; h, w = e.shape
        occupe[y:y + h, x:x + w] |= e; usages[i] += 1
        interdit = ~libres | (nd.distance_transform_edt(~occupe) < ecart)
        part = float((ciel & ~occupe).mean())
        poses.append({'forme': i, 'x': x, 'y': y, 'largeur': w, 'miroir': miroir})
    else:
        print(f'semer : {len(poses)} formes, ciel visible {part * 100:.1f} % (cible {cible * 100:.0f} %)', file=sys.stderr)
    return poses


def _une_fois(libres, formes, bornes, ecart, rng):
    """Chaque forme posée une fois, dans l'ordre, à `ecart` px au moins des blocs (hors-libres) et des poses précédentes."""
    occupe = np.zeros_like(libres); interdit = nd.distance_transform_edt(libres) < ecart; poses = []
    for i, f in enumerate(formes):
        loin = nd.distance_transform_edt(~occupe) if occupe.any() else None; yx = None
        for k in (rng.uniform(*bornes[i]), bornes[i][0]):                                     # sa taille tirée, puis la plus petite
            e = empreinte(f, max(1, round(f.width * k)), False); yx = _placer(interdit, e, loin, rng)
            if yx: break
        if not yx:
            print(f'semer : forme {i} sans place à {ecart} px des blocs et des autres, sautée', file=sys.stderr); continue
        (y, x), (h, w) = yx, e.shape
        occupe[y:y + h, x:x + w] |= e; interdit |= nd.distance_transform_edt(~occupe) < ecart
        poses.append({'forme': i, 'x': x, 'y': y, 'largeur': w, 'miroir': False})
    print(f'semer : {len(poses)} formes sur {len(formes)}, une fois chacune', file=sys.stderr)
    return poses


def _option(args, nom, defaut, conv):
    if nom not in args: return defaut
    k = args.index(nom); v = args[k + 1]; del args[k:k + 2]; return conv(v)


def main(argv):
    # registre des pics de mémoire (creneau/inscrire.py) : réserve sa mémoire, se mesure
    sys.path.append(str(pathlib.Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire((0,))
    args = list(argv); une_fois = '--une-fois' in args; args = [a for a in args if a != '--une-fois']; marge = _option(args, '--marge', MARGE, int); ecart = _option(args, '--ecart', None, int)
    if '--formes' not in args or not ({'--capture', '--libres'} & set(args)): sys.exit(__doc__)
    cible = _option(args, '--cible', CIBLE, float); graine = _option(args, '--graine', 1, int); hauteur = _option(args, '--hauteur', None, float)
    masque = lambda p: np.asarray(Image.open(p).convert('L')) > 127
    capture = _option(args, '--capture', None, str)
    if capture: ciel = masque_ciel(Image.open(capture)); libres = libres_depuis(Image.open(capture), marge)
    else: libres = masque(_option(args, '--libres', None, str)); ciel = _option(args, '--ciel', None, masque)
    k = args.index('--formes'); formes = [Image.open(p) for p in args[k + 1:]]
    print(json.dumps(semer(libres, formes, cible, graine, marge, ciel, ecart, hauteur, une_fois), indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
