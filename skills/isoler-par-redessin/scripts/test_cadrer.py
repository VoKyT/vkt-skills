"""Tests du carré et de la pose (skill isoler-par-redessin)."""
import importlib.util, json, os, subprocess, sys
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))


def _module(nom):
    spec = importlib.util.spec_from_file_location(nom, os.path.join(ICI, f'{nom}.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


C, P = _module('cadrer'), _module('poser')


def test_carre_centre_sur_l_element():
    x0, y0, x1, y1 = C.carre((2000, 2000), (900, 900, 1100, 1060))
    assert x1 - x0 == y1 - y0 == 250 and (x0 + x1) / 2 == 1000 and (y0 + y1) / 2 == 980


def test_carre_reste_dans_la_page():
    """Yier au bas du calendrier (kumo) : le carré remonte au lieu de sortir de la page."""
    x0, y0, x1, y1 = C.carre((1088, 1920), (641, 817, 974, 1074))
    assert y1 == 1088 and x1 - x0 == y1 - y0 == 417 and x0 <= 641 and x1 >= 974


def test_element_large_en_3_2():
    """Le mot « kumo » (1140 × 250) : un carré prendrait toute la scène ; un 3:2 garde le mot au centre."""
    x0, y0, x1, y1 = C.carre((2160, 3840), (1330, 530, 2470, 780))
    assert abs((x1 - x0) / (y1 - y0) - 1.5) < 0.01 and x0 <= 1330 and x1 >= 2470


def test_poser_sur_la_hauteur_de_la_boite():
    """Le contour de l'image refaite prend la hauteur de la boîte, centré : Codex écarte un peu les signes (Yier : 1,42 contre 1,30)."""
    pose = P.poser((142, 100), (100, 200, 230, 300))
    assert pose == {'left': 94, 'top': 200, 'width': 142, 'height': 100}


def test_poser_avec_marge():
    """La marge transparente se pose autour de la boîte : le contour garde la hauteur de la boîte."""
    assert P.poser((142, 100), (100, 200, 230, 300), marge=2) == {'left': 92, 'top': 198, 'width': 146, 'height': 104}


def test_cli_carre_agrandit_et_ecrit(tmp_path):
    page = tmp_path / 'page.png'; Image.new('RGB', (1920, 1088), (160, 220, 250)).save(page)
    r = subprocess.run([sys.executable, os.path.join(ICI, 'cadrer.py'), str(page), '641,817,974,1074', str(tmp_path / 'c.png')],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); im = Image.open(tmp_path / 'c.png')
    assert j['carre'] == [599, 671, 1016, 1088] and im.size == (1024, 1024)


def test_cli_poser_rogne_et_mesure(tmp_path):
    a = np.zeros((300, 300, 4), np.uint8); a[100:200, 50:250] = (250, 250, 250, 255); Image.fromarray(a, 'RGBA').save(tmp_path / 'e.png')
    page = np.full((400, 400, 3), 30, np.uint8); page[100:150, 100:200] = 250; Image.fromarray(page).save(tmp_path / 'p.png')
    r = subprocess.run([sys.executable, os.path.join(ICI, 'poser.py'), str(tmp_path / 'e.png'), '100,100,200,150', str(tmp_path / 'sortie.png'),
                        '--page', str(tmp_path / 'p.png')], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    assert j['pose'] == {'left': 99, 'top': 99, 'width': 102, 'height': 52} and j['ecart_median'] == 0
    s = Image.open(tmp_path / 'sortie.png'); assert s.size == (204, 104)
    assert s.getchannel('A').getbbox() == (2, 2, 202, 102)  # 2 px de marge transparente : retournée, la forme n'est pas « coupée »
