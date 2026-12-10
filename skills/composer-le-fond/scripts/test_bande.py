"""Tests de la bande du sol (`bande.py`) : effacer, preparer, extraire, verdict."""
import pathlib, subprocess, sys

import numpy as np
from PIL import Image

import bande

CIEL = (142, 224, 246)    # un ciel turquoise clair de page (masque de mesurer-ciel.py)
VERT = (120, 200, 60)     # la colline
SCRIPT = pathlib.Path(__file__).with_name('bande.py')


def page(l=200, h=100, haut_colline=70):
    """Une page : ciel en haut, colline verte à partir de haut_colline."""
    a = np.zeros((h, l, 3), np.uint8); a[:] = CIEL; a[haut_colline:] = VERT
    return Image.fromarray(a)


def test_effacer_element_elargi():
    carre = Image.new('RGBA', (10, 10), (255, 0, 0, 255))
    m = bande.effacer_depuis((100, 80), elements=[(carre, (40, 30, 10, 10))], elargir=3)
    assert m.shape == (80, 100)
    assert m[35, 45] and m[35, 52] and not m[35, 55]   # dedans, à 3 px du bord droit (x 49), à 6 px


def test_effacer_ferme_les_fentes():
    """Le ciel d'une fente étroite entre deux éléments (deux ours côte à côte) est effacé avec eux ; le ciel loin d'eux, non."""
    carre = Image.new('RGBA', (10, 10), (255, 0, 0, 255))
    m = bande.effacer_depuis((100, 40), elements=[(carre, (10, 10, 10, 10)), (carre, (40, 10, 10, 10))], elargir=4, fermer=16)
    assert m[15, 30] and not m[15, 80]


def test_preparer_taille_et_bas():
    p = page(); efface = np.zeros((100, 200), bool)
    for taille, k in (((200, 80), 1), ((100, 40), 0.5)):
        t = bande.preparer(p, 60, efface, taille)
        assert t.size == taille and t.mode == 'RGB'
        bas = np.asarray(t)[-round(40 * k):]
        assert (bas[-round(30 * k) + 3:] == VERT).all()   # la colline (y 70 à 100) au bas de la toile, à l'échelle de sa largeur
        assert (bas[:round(10 * k) - 3] == CIEL).all()      # (3 rangées de transition du rééchantillonnage hors du compte)


def test_effacer_interpole():
    p = page(); efface = np.zeros((100, 200), bool); efface[80:95, 50:120] = True   # un ours sur la colline
    a = np.asarray(p).copy(); a[efface] = (255, 0, 255); p = Image.fromarray(a)
    t = np.asarray(bande.preparer(p, 60, efface, (200, 80)))
    assert np.abs(t[60:75, 50:120].astype(int) - VERT).max() <= 1   # rempli depuis son entour, opaque, sans trou ni magenta


def test_haut_ciel_plat():
    t = np.asarray(bande.preparer(page(), 60, np.zeros((100, 200), bool), (200, 80)))
    assert (t[:40] == CIEL).all()   # le haut de la toile : le ciel de la page, plat
    t = np.asarray(bande.preparer(page(), 60, np.zeros((100, 200), bool), (200, 80), ciel=(117, 234, 254)))
    assert (t[:40] == (117, 234, 254)).all()


def test_ligne_du_sol():
    p = page(haut_colline=70)
    assert bande.ligne_du_sol(p, 60, np.zeros((100, 200), bool), marge=0) == 10   # la colline commence 10 rangées sous y0


def generee(l=200, h=80, haut=50):
    """Une image de l'API : ciel plat, colline à partir de la rangée haut."""
    a = np.zeros((h, l, 4), np.uint8); a[..., :3] = CIEL; a[..., 3] = 255; a[haut:, :, :3] = VERT
    return Image.fromarray(a, 'RGBA')


def test_extraire_hauteur():
    b = bande.extraire(generee(), 40, largeur=400)
    assert b.size == (400, 80) and b.mode == 'RGBA'   # les 40 rangées du bas, remises à la largeur de la page


def test_extraire_retire_le_ciel():
    a = np.asarray(bande.extraire(generee(haut=50), 40, largeur=200))
    assert (a[:10, :, 3] == 0).all() and (a[10:, :, 3] == 255).all()


def test_colline_coupee():
    b = bande.extraire(generee(haut=30), 40, largeur=200)   # la colline monte au-dessus de la découpe
    assert 'colline coupée' in ' '.join(bande.verdict(b, sol=20))
    assert bande.verdict(bande.extraire(generee(haut=50), 40, largeur=200), sol=20) == []


def test_trou_sous_le_sol(tmp_path):
    g = np.asarray(generee(haut=50)).copy(); g[70:75, 100:110, 3] = 0   # un trou transparent dans la colline
    b = bande.extraire(Image.fromarray(g, 'RGBA'), 40, largeur=200)
    assert 'trou sous le sol' in ' '.join(bande.verdict(b, sol=20))
    Image.fromarray(g, 'RGBA').save(tmp_path / 'g.png')
    r = subprocess.run([sys.executable, str(SCRIPT), 'extraire', str(tmp_path / 'g.png'), '40', str(tmp_path / 'b.png'),
                        '--sol', '20', '--largeur', '200'], capture_output=True, text=True)
    assert r.returncode == 1 and 'trou sous le sol' in r.stdout


SATURE = (98, 236, 254)   # le ciel du calendrier (#62ecfe) : saturation 0,61, hors du masque de mesurer-ciel.py


def test_ciel_sature_de_la_page():
    a = np.asarray(page()).copy(); a[a[..., 1] == CIEL[1]] = SATURE; p = Image.fromarray(a)
    e = np.zeros((100, 200), bool)
    assert bande.couleur_du_ciel(p, 60, e) == SATURE                       # le ciel qui touche la bande, rangée y0
    assert (np.asarray(bande.preparer(p, 60, e, (200, 80)))[:40] == SATURE).all()
    assert bande.ligne_du_sol(p, 60, e, marge=0) == 10


def test_extraire_retire_le_ciel_sature():
    g = np.asarray(generee(haut=50)).copy(); g[:50, :, :3] = SATURE
    a = np.asarray(bande.extraire(Image.fromarray(g, 'RGBA'), 40, ciel=SATURE, largeur=200))
    assert (a[:10, :, 3] == 0).all() and (a[10:, :, 3] == 255).all()


def test_effacer_de_haut_en_bas():
    """Un grand effacement qui touche le haut de la bande se remplit de ciel en haut ; un effacement presque pleine largeur sous du
    ciel, qui touche le bas, se remplit de sol en bas (sans appui, le ciel du dessus y descendait : le milieu des apps)."""
    p = page(); e = np.zeros((100, 200), bool); e[60:, 20:180] = True
    haut = np.asarray(bande.preparer(p, 60, e, (200, 80))).astype(int)[40, 100]
    assert np.abs(haut - CIEL).sum() < np.abs(haut - VERT).sum()
    e = np.zeros((100, 200), bool); e[70:, 2:198] = True
    bas = np.asarray(bande.preparer(p, 60, e, (200, 80))).astype(int)[79, 100]
    assert np.abs(bas - VERT).sum() < np.abs(bas - CIEL).sum()


def test_effacer_sous_le_sol_plein():
    """Sous la ligne du sol, un pixel effacé est du sol : la couleur du sol du bas de la page, pas un mélange avec le ciel."""
    p = page(); e = np.zeros((100, 200), bool); e[60:, 20:180] = True
    sol = bande.ligne_du_sol(p, 60, e, marge=0)   # dès la dernière poche de ciel : le contrôle (marge 8) garde sa tolérance
    t = np.asarray(bande.preparer(p, 60, e, (200, 80)))
    assert (t[40 + sol:, 20:180] == VERT).all()
