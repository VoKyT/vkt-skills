"""La bande du sol d'une page composée (skill composer-le-fond) : la découpe pleine largeur du bas de la page, objets, personnages
et interface peinte effacés, redessinée entière par l'API, puis rendue à fond transparent au-dessus du sol.

  effacer   masque des pixels à effacer : chaque élément posé (son contour, élargi de 16 px : le redessin décale les contours ;
            les fentes de moins de 32 px entre éléments fermées), plus des masques déjà faits (interface peinte) ; blanc = effacé.
  preparer  la bande de y0 au bas de la page, pixels effacés remplis depuis leur entour (équation de Laplace, `harmonique` de
            repeindre-le-fond : l'image envoyée est opaque, jamais de trou), posée au bas d'une toile au format de l'API, le haut
            de la toile au ciel plat de la page ; imprime et écrit <sortie>.json (hauteur de la bande dans la toile, ligne du sol).
  extraire  les `hauteur` rangées du bas de l'image générée, le ciel retiré à la couleur (relié au haut, ou en poche), remise à la
            largeur de la page ; code 1 si la rangée du haut porte de la colline (coupée) ou s'il reste du transparent sous la
            ligne du sol (trou).

Usage (uv run -q --with Pillow --with numpy --with scipy python bande.py …) :
  bande.py effacer <LxH> <sortie.png> [--element <image> <left,top,width,height>]… [--masque <png>]… [--elargir 16]
  bande.py preparer <page.png> <y0> <effacer.png> <LxH> <sortie.png> [--ciel #hex]
  bande.py extraire <generee.png> <hauteur> <sortie.png|webp> [--sol N] [--ciel #hex] [--largeur 1920]
"""
import importlib.util, json, pathlib, sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

SKILLS = pathlib.Path(__file__).resolve().parents[2]
ELARGIR = 16       # px autour du contour d'un élément effacé : le redessin décale les contours de quelques px (repeindre-le-fond)
FERMER = 16        # px : une fente de ciel plus étroite que 2 × FERMER entre éléments effacés l'est avec eux ; la fente entre les deux
                   # ours (24 et 33 px de large, kumo) fixait la ligne du sol 70 px trop bas, et l'API y creusait une vallée
MARGE_SOL = 16     # px sous la dernière poche de ciel de la page : la ligne du sol. Mesuré (kumo, 2026-12-08, dix bandes) : le
                   # redessin creuse entre deux bosses jusqu'à 15 px sous la poche ; les vrais trous vus en faisaient 30 et 66
POCHE = 64         # px : une plage de ciel plus petite est un reflet bleu d'un objet, pas du ciel (ligne du sol, poches retirées)
TOL_CIEL = 24      # écart (par canal) au ciel plat de la toile en deçà duquel un pixel est ce ciel
OPAQUE = 128       # alpha : en dessous, transparent (trou, ciel retiré)


def _module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def masque_ciel(image):
    """Le ciel turquoise clair d'une image : la définition de mesurer-ciel.py (maquette-par-reference), une seule source."""
    return _module(SKILLS / 'maquette-par-reference' / 'scripts' / 'mesurer-ciel.py', 'mesurer_ciel').masque_ciel(image)


def harmonique(f, s):
    """f dont les pixels s sont remplis par l'équation de Laplace depuis leur entour : `harmonique` de remplir-trous.py
    (repeindre-le-fond), chargée à l'appel seulement, car elle importe commun.py, qui s'inscrit au registre des pics dès l'import."""
    return _module(SKILLS / 'repeindre-le-fond' / 'scripts' / 'remplir-trous.py', 'remplir_trous').harmonique(f, s)


def effacer_depuis(taille, elements=(), masques=(), elargir=ELARGIR, fermer=FERMER):
    """Masque H × W (taille = (L, H)) : le contour (alpha ≥ 8) de chaque élément (image, (left, top, width, height)) posé à sa boîte,
    élargi de `elargir` px, ses fentes de moins de 2 × `fermer` px fermées, et chaque masque booléen de même taille."""
    L, H = taille; m = np.zeros((H, L), bool)
    for image, (l, t, w, h) in elements:
        a = np.asarray(image.convert('RGBA').resize((round(w), round(h)), Image.LANCZOS))[..., 3] >= 8
        y0, x0 = round(t), round(l); y1, x1 = min(H, y0 + a.shape[0]), min(L, x0 + a.shape[1])
        ya, xa = max(0, -y0), max(0, -x0)
        m[max(0, y0):y1, max(0, x0):x1] |= a[ya:ya + y1 - max(0, y0), xa:xa + x1 - max(0, x0)]
    if elargir and m.any(): m = nd.distance_transform_edt(~m) <= elargir
    if fermer and m.any(): m = nd.distance_transform_edt(nd.distance_transform_edt(~m) <= fermer) > fermer   # fermeture : dilater, éroder
    for masque in masques: m |= np.asarray(masque, bool)
    return m


def couleur_du_ciel(page, y0, effacer):
    """Le ciel qui touche la bande : médiane de la rangée y0 hors des pixels effacés (#a2e0f5, la limite, s'il n'en reste pas).
    Pas la médiane du masque de mesurer-ciel.py : le ciel du calendrier de kumo (#60ebfe, saturation 0,62) en sort."""
    a = np.asarray(page.convert('RGB'))[y0]; e = np.asarray(effacer, bool)[y0]
    return tuple(int(v) for v in np.median(a[~e], 0)) if (~e).any() else (162, 224, 245)


def ciel_de(rgb, ciel):
    """Le ciel d'une image RGB (h, w, 3) : masque de mesurer-ciel.py, ou à TOL_CIEL par canal du ciel plat `ciel`."""
    m = masque_ciel(Image.fromarray(np.asarray(rgb, np.uint8)))
    return m | (np.abs(np.asarray(rgb).astype(int) - np.asarray(ciel)).max(-1) <= TOL_CIEL) if ciel is not None else m


def preparer(page, y0, effacer, taille, ciel=None):
    """Toile RGB opaque au format `taille` (L, H) : la bande y0 → bas de la page, pixels `effacer` (masque de la page) remplis
    depuis leur entour, appuyés sur le ciel plat en haut et sur le sol du bas de la page en bas (sans ces appuis, un effacement
    qui touche le haut tirait le vert de la colline jusqu'au ciel, un effacement qui touche le bas y tirait le ciel), mise à la
    largeur L, posée au bas ; au-dessus, le ciel plat de la page (`ciel`, ou celui qui touche la bande, couleur_du_ciel)."""
    a = np.asarray(page.convert('RGB')); H, W = a.shape[:2]; L, Ht = taille
    b = a[y0:].astype(float); e = np.asarray(effacer, bool)[y0:]
    ciel = tuple(ciel) if ciel is not None else couleur_du_ciel(page, y0, effacer)
    if e.any():   # appuis : le ciel plat au-dessus, le sol du bas de la page (médiane de sa dernière rangée hors effacés) dessous
        sol = np.median(b[-1][~e[-1]], 0) if (~e[-1]).any() else np.median(b[~e], 0)
        # sous la dernière poche de ciel, l'effacé est du sol : sans cela, l'API creusait une vallée de ciel sous les ours des apps
        # (66 px sous la ligne, 2026-12-08) ; le contrôle (ligne du sol, MARGE_SOL plus bas) garde sa tolérance
        ligne = ligne_du_sol(page, y0, effacer, ciel, marge=0); b[ligne:][e[ligne:]] = sol; e = e.copy(); e[ligne:] = False
        b = harmonique(np.concatenate([np.broadcast_to(ciel, (1, W, 3)), b, np.broadcast_to(sol, (1, W, 3))]),
                       np.concatenate([np.zeros((1, W), bool), e, np.zeros((1, W), bool)]))[1:-1]
    bande = Image.fromarray(np.clip(np.rint(b), 0, 255).astype(np.uint8))
    hb = round((H - y0) * L / W)
    if hb > Ht: raise ValueError(f'bande de {hb} px plus haute que la toile ({Ht} px)')
    if L != W: bande = bande.resize((L, hb), Image.LANCZOS)
    toile = Image.new('RGB', taille, ciel)
    toile.paste(bande, (0, Ht - hb))
    return toile


def ligne_du_sol(page, y0, effacer, ciel=None, marge=MARGE_SOL):
    """Rangée de la bande (0 = y0) sous laquelle tout est sol : sous la dernière poche de ciel de la page (ciel_de, plages de POCHE
    px au moins, hors des pixels effacés), plus `marge`. `ciel` : le ciel plat (couleur_du_ciel par défaut)."""
    ciel = ciel if ciel is not None else couleur_du_ciel(page, y0, effacer)
    m = ciel_de(np.asarray(page.convert('RGB'))[y0:], ciel) & ~np.asarray(effacer, bool)[y0:]
    lab, n = nd.label(m); grandes = np.flatnonzero(nd.sum(m, lab, range(1, n + 1)) >= POCHE) + 1 if n else []
    rangees = np.flatnonzero(np.isin(lab, grandes).any(1))
    return min(m.shape[0], int(rangees.max()) + 1 + marge) if rangees.size else 0


def extraire(generee, hauteur, ciel=None, largeur=1920):
    """Les `hauteur` rangées du bas de l'image générée, RGBA : le ciel (masque de mesurer-ciel.py, ou à TOL_CIEL du ciel plat)
    relié au haut ou en poche de POCHE px au moins rendu transparent ; remise à `largeur` px, proportions gardées."""
    a = np.asarray(generee.convert('RGBA'))[-hauteur:].copy(); ciel_ = ciel_de(a[..., :3], ciel)
    vide = ciel_ | (a[..., 3] < OPAQUE); lab, n = nd.label(vide)
    if n:
        haut = np.unique(lab[0][lab[0] > 0]); poches = np.flatnonzero(nd.sum(vide, lab, range(1, n + 1)) >= POCHE) + 1
        a[np.isin(lab, np.union1d(haut, poches)) & ciel_, 3] = 0
    b = Image.fromarray(a, 'RGBA'); l = b.width
    return b if l == largeur else b.resize((largeur, round(hauteur * largeur / l)), Image.LANCZOS)


def verdict(bande, sol):
    """Défauts de la bande extraite : colline coupée (rangée du haut opaque), trou sous le sol (transparent sous la rangée sol)."""
    a = np.asarray(bande.convert('RGBA'))[..., 3]; d = []
    if (n := int((a[0] >= OPAQUE).sum())): d.append(f'colline coupée : {n} px opaques sur la rangée du haut')
    if (n := int((a[sol:] < OPAQUE).sum())): d.append(f'trou sous le sol : {n} px transparents sous la rangée {sol}')
    return d


def _taille(s): return tuple(int(v) for v in s.lower().split('x'))
def _hex(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def _option(args, nom, defaut=None, conv=str):
    if nom not in args: return defaut
    k = args.index(nom); v = args[k + 1]; del args[k:k + 2]; return conv(v)


def _enregistrer(image, chemin):
    chemin = pathlib.Path(chemin)
    if chemin.suffix == '.webp': image.save(chemin, lossless=True, quality=100, method=6)
    else: image.save(chemin)


def main(argv):
    # registre des pics de mémoire (creneau/inscrire.py) : réserve sa mémoire, se mesure ; extraire sort en 1 sur défaut trouvé
    sys.path.append(str(pathlib.Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire((0, 1))
    if not argv or argv[0] not in ('effacer', 'preparer', 'extraire'): sys.exit(__doc__)
    geste, args = argv[0], list(argv[1:])
    if geste == 'effacer':
        elargir = _option(args, '--elargir', ELARGIR, int); elements, masques = [], []
        while '--element' in args:
            k = args.index('--element'); elements.append((Image.open(args[k + 1]), [float(v) for v in args[k + 2].split(',')]))
            del args[k:k + 3]
        while '--masque' in args:
            k = args.index('--masque'); masques.append(np.asarray(Image.open(args[k + 1]).convert('L')) > 127); del args[k:k + 2]
        taille, sortie = _taille(args[0]), args[1]
        m = effacer_depuis(taille, elements, masques, elargir); Image.fromarray(m).save(sortie)
        print(f'{sortie} : {m.mean() * 100:.1f} % effacé')
    elif geste == 'preparer':
        ciel = _option(args, '--ciel', None, _hex); chemin, y0, efface, taille, sortie = args[0], int(args[1]), args[2], _taille(args[3]), args[4]
        page = Image.open(chemin); e = np.asarray(Image.open(efface).convert('L')) > 127
        ciel = ciel or couleur_du_ciel(page, y0, e); toile = preparer(page, y0, e, taille, ciel); toile.save(sortie)
        H = page.height; info = dict(y0=y0, hauteur_page=H - y0, hauteur=round((H - y0) * taille[0] / page.width), sol=ligne_du_sol(page, y0, e, ciel),
                                     ciel='#%02x%02x%02x' % ciel, taille=list(taille), effacee=round(float(e[y0:].mean()), 3))
        pathlib.Path(sortie).with_suffix('.json').write_text(json.dumps(info, ensure_ascii=False, indent=1)); print(json.dumps(info))
    else:
        sol = _option(args, '--sol', 0, int); ciel = _option(args, '--ciel', None, _hex); largeur = _option(args, '--largeur', 1920, int)
        b = extraire(Image.open(args[0]), int(args[1]), ciel, largeur); _enregistrer(b, args[2])
        d = verdict(b, sol); print(f'{args[2]} : {b.width} × {b.height}, ligne du sol {sol}')
        for x in d: print(x)
        sys.exit(1 if d else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
