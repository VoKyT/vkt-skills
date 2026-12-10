"""Tests des reflets percés (commun.reflets, decouper.py, verifier.py) : le reflet blanc d'un œil que BiRefNet prend pour du fond
(e04 de Projets, 225 px, 2026-11-27). uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_reflets.py"""
import json, os, subprocess, sys, numpy as np
from PIL import Image
import commun

ICI = os.path.dirname(os.path.abspath(__file__))
CIEL, BRUN, PUPILLE, BLANC, ORANGE, NUAGE = (166, 228, 252), (120, 90, 80), (20, 10, 12), (250, 250, 248), (240, 150, 40), (244, 246, 251)


def _hsv(p):
    return np.asarray(Image.fromarray(p).convert('HSV')).astype(float) / 255


def _disque(H, W, cy, cx, r):
    y, x = np.ogrid[:H, :W]; return (y - cy) ** 2 + (x - cx) ** 2 <= r * r


def _visage(trou=BLANC, rayon=8, autour=PUPILLE):
    """Ciel ; un visage brun (le calque) ; un œil (disque de 18 px de rayon, couleur autour) ; au milieu, un trou du calque de la
    couleur trou (reflet blanc d'environ 200 px pour rayon 8). Rend (L, p, masque du trou)."""
    H = W = 200; p = np.zeros((H, W, 3), np.uint8); p[...] = CIEL
    L = _disque(H, W, 100, 100, 70); p[L] = BRUN
    oeil = _disque(H, W, 100, 100, 18); p[oeil] = autour
    t = _disque(H, W, 100, 100, rayon); p[t] = trou; L = L & ~t
    return L, p, t


def test_reflets_rend_le_reflet_blanc_d_un_oeil():
    L, p, t = _visage()
    assert 150 < t.sum() < 400
    r = commun.reflets(L, p, _hsv(p))
    assert r[t].all() and not r[~t].any()


def test_reflets_laisse_le_ciel_vu_a_travers():
    L, p, t = _visage(trou=CIEL)                     # ciel vu à travers un objet sombre (entre les cordes d'une nacelle)
    assert not commun.reflets(L, p, _hsv(p)).any()


def test_reflets_laisse_le_nuage_vu_sous_une_anse():
    L, p, t = _visage(trou=NUAGE, autour=ORANGE)     # nuage blanc vu sous une anse orange : son pourtour n'est pas sombre
    assert not commun.reflets(L, p, _hsv(p)).any()


def test_reflets_laisse_un_grand_trou_blanc():
    L, p, t = _visage(rayon=14)                      # plus de REFLET_MAX px : une fenêtre sur un nuage, pas un reflet
    assert t.sum() >= commun.REFLET_MAX
    assert not commun.reflets(L, p, _hsv(p)).any()


def test_reflets_laisse_l_interface():
    L, p, t = _visage()
    assert not commun.reflets(L, p, _hsv(p), ui=t).any()   # une boîte d'interface enfermée dans un calque n'est pas un reflet


def test_verifier_signale_un_reflet_perce(tmp_path):
    """L'analyseur compte le reflet percé comme un défaut (il sortait « aucun défaut trouvé » sur e04 de Projets)."""
    L, p, t = _visage(); H, W = L.shape
    Image.fromarray(p).save(tmp_path / 'page.png')
    fond = p.copy(); fond[_disque(H, W, 100, 100, 70)] = CIEL; Image.fromarray(fond).save(tmp_path / 'fond.png')
    ys, xs = np.nonzero(L); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.dstack([p, np.where(L, 255, 0).astype(np.uint8)])[y0:y1, x0:x1]
    Image.fromarray(rgba, 'RGBA').save(tmp_path / 'calque-e01.png')
    json.dump({'e01': dict(x=int(x0), y=int(y0), l=int(x1 - x0), h=int(y1 - y0))}, open(tmp_path / 'calques.json', 'w'))
    r = subprocess.run([sys.executable, os.path.join(ICI, 'verifier.py'), str(tmp_path / 'page.png'), str(tmp_path / 'fond.png'), str(tmp_path)],
                       capture_output=True, text=True, cwd=ICI)
    assert r.returncode == 1 and 'reflet' in r.stdout, r.stdout + r.stderr


JAUNE, BLANC_CHAUD = (247, 196, 32), (254, 253, 247)


def test_reflets_rend_un_reflet_d_oeil_de_487_px():
    """Le reflet de l'œil droit de la page introuvable fait 487 px (2026-11-30) : au-delà de 400, il restait percé."""
    L, p, t = _visage(rayon=12.5)
    assert 450 < t.sum() < commun.REFLET_MAX
    r = commun.reflets(L, p, _hsv(p))
    assert r[t].all() and not r[~t].any()


def _halo(L, p, t, couleur=(255, 246, 205)):
    """Le pourtour d'un px du trou t peint de couleur (un halo pâle), dans l'image p ; le calque L n'y change pas."""
    from scipy import ndimage as nd
    p = p.copy(); p[nd.binary_dilation(t, iterations=1) & ~t] = couleur; return p


def test_reflets_rend_le_reflet_d_un_point_d_interrogation_jaune():
    """Les reflets blancs d'un point d'interrogation jaune (page introuvable, 20 à 205 px ; traits jaunes de Nous contacter, 30 à 77 px,
    2026-11-30) sont bordés de jaune, pas de sombre : ils restaient percés. Un blanc chaud ou neutre (254, 253, 248 mesuré), cerné d'un
    halo pâle puis de l'objet saturé, est un reflet ; un nuage vu à travers est froid (lavande, bleuté : 245, 241, 249 sous le combiné
    du téléphone), ou coupé net (anse d'une tasse : pourtour coloré tout autour)."""
    L, p, t = _visage(trou=BLANC_CHAUD, autour=JAUNE); p = _halo(L, p, t)
    r = commun.reflets(L, p, _hsv(p))
    assert r[t].all() and not r[~t].any()


def test_reflets_laisse_le_nuage_vu_dans_l_anse_d_une_tasse():
    """Le nuage vu dans l'anse d'une tasse rose, teinté de rose (252, 239, 244), coupé net par l'anse (pourtour coloré à 97 %) :
    transparent (calque e01 de Votre logiciel sur mesure, 2026-11-30)."""
    L, p, t = _visage(trou=(252, 239, 244), autour=(236, 120, 160))
    assert not commun.reflets(L, p, _hsv(p)).any()


def test_reflets_laisse_le_nuage_vu_entre_le_combine_et_le_telephone():
    """Le nuage lavande vu entre le combiné rouge et le téléphone (Nous contacter, 1 072 px, 2026-11-30) reste transparent : froid,
    et plus grand qu'un reflet."""
    L, p, t = _visage(trou=(245, 241, 249), autour=(236, 72, 92), rayon=18)
    assert not commun.reflets(L, p, _hsv(p)).any()
