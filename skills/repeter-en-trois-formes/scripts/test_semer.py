"""Tests du semis des objets répétés (`semer.py`) : formes posées dans le ciel libre, sans chevauchement, jusqu'à la cible."""
import json, pathlib, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import semer

SCRIPT = pathlib.Path(__file__).with_name('semer.py')


def forme(l, h, decalage=0):
    """Un nuage : une ellipse opaque sur fond transparent, plus large d'un côté (decalage) pour que son miroir se distingue."""
    im = Image.new('RGBA', (l, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, l - 1 - decalage, h - 1), fill=(255, 255, 255, 255)); return im


FORMES = [forme(60, 30), forme(50, 40, 10), forme(80, 24)]


def libres_page(h=300, l=500):
    m = np.ones((h, l), bool); m[100:200, 150:350] = False   # un bloc HTML au milieu
    return m


def empreinte(f, p):
    """Masque H × W de la pose p de la forme f (même calcul que semer : largeur, miroir)."""
    return semer.empreinte(FORMES[p['forme']], p['largeur'], p['miroir'])


def test_dans_les_libres():
    lib = libres_page(); poses = semer.semer(lib, FORMES, 0.25, 1)
    assert poses
    for p in poses:
        e = empreinte(FORMES, p); h, w = e.shape
        assert lib[p['y']:p['y'] + h, p['x']:p['x'] + w][e].all()


def test_sans_chevauchement():
    lib = libres_page(); poses = semer.semer(lib, FORMES, 0.25, 1, marge=24)
    masques = []
    for p in poses:
        m = np.zeros(lib.shape, bool); e = empreinte(FORMES, p); h, w = e.shape; m[p['y']:p['y'] + h, p['x']:p['x'] + w] = e
        masques.append(m)
    for i, a in enumerate(masques):
        d = nd.distance_transform_edt(~a)
        for b in masques[i + 1:]:
            assert d[b].min() >= 24


def test_meme_graine():
    lib = libres_page()
    assert semer.semer(lib, FORMES, 0.25, 7) == semer.semer(lib, FORMES, 0.25, 7)
    assert semer.semer(lib, FORMES, 0.25, 7) != semer.semer(lib, FORMES, 0.25, 8)


def test_cible_atteinte():
    lib = libres_page(); poses = semer.semer(lib, FORMES, 0.75, 3)   # atteignable : avec 24 px de marge, la place manque vers 66 %
    couvert = np.zeros(lib.shape, bool); parts = []
    for p in poses:
        e = empreinte(FORMES, p); h, w = e.shape; couvert[p['y']:p['y'] + h, p['x']:p['x'] + w] |= e
        parts.append((lib & ~couvert).mean())
    assert parts[-1] <= 0.75 < (parts[-2] if len(parts) > 1 else lib.mean())   # s'arrête dès la cible atteinte, pas avant


def test_tailles_et_formes():
    poses = semer.semer(libres_page(), FORMES, 0.25, 2)
    assert {p['forme'] for p in poses} == {0, 1, 2}                        # les trois formes servent
    for p in poses:
        assert 0.6 * FORMES[p['forme']].width - 1 <= p['largeur'] <= 1.2 * FORMES[p['forme']].width + 1


def test_miroir_present():
    poses = semer.semer(libres_page(), FORMES, 0.25, 2)
    assert {p['miroir'] for p in poses} == {True, False}


def test_sans_place(tmp_path):
    assert semer.semer(np.zeros((300, 500), bool), FORMES, 0.25, 1) == []
    Image.fromarray(np.zeros((300, 500), bool)).save(tmp_path / 'libres.png')
    for i, f in enumerate(FORMES): f.save(tmp_path / f'{i}.png')
    r = subprocess.run([sys.executable, str(SCRIPT), '--libres', str(tmp_path / 'libres.png'), '--formes',
                        *[str(tmp_path / f'{i}.png') for i in range(3)], '--cible', '0.25', '--graine', '1'], capture_output=True, text=True)
    assert r.returncode == 0 and json.loads(r.stdout) == [] and r.stderr


def test_libres_depuis_capture():
    """Le ciel libre d'une capture : le ciel de mesurer-ciel.py, érodé de la marge (ni bloc ni élément à moins de 24 px)."""
    a = np.zeros((200, 300, 3), np.uint8); a[:] = (162, 224, 245); a[80:120, 100:200] = (255, 255, 255)   # un bloc blanc
    m = semer.libres_depuis(Image.fromarray(a), marge=24)
    assert not m[100, 150] and not m[100, 80] and m[100, 70] and m[20, 20]


def test_cible_sur_le_ciel_visible():
    """La cible porte sur le ciel visible (masque non érodé, celui que mesure mesurer-ciel.py), pas sur le ciel libre érodé : une
    page à 28 % de ciel visible n'a que 16 % de ciel libre, et rien ne s'y semait."""
    ciel = np.ones((300, 500), bool); lib = libres_page()          # ciel libre : 87 % ; ciel visible : 100 %
    assert semer.semer(lib, FORMES, 0.9, 1) == []                   # sur le ciel libre seul, déjà sous la cible
    poses = semer.semer(lib, FORMES, 0.9, 1, ciel=ciel)
    couvert = np.zeros(lib.shape, bool); parts = []
    for p in poses:
        e = empreinte(FORMES, p); h, w = e.shape; couvert[p['y']:p['y'] + h, p['x']:p['x'] + w] |= e
        parts.append((ciel & ~couvert).mean())
    assert poses and parts[-1] <= 0.9 < (parts[-2] if len(parts) > 1 else 1)


def _masques(lib, poses):
    out = []
    for p in poses:
        m = np.zeros(lib.shape, bool); e = empreinte(FORMES, p); h, w = e.shape; m[p['y']:p['y'] + h, p['x']:p['x'] + w] = e
        out.append(m)
    return out


def _plus_petit_ecart(masques):
    return min(nd.distance_transform_edt(~a)[b].min() for i, a in enumerate(masques) for b in masques[i + 1:])


def test_ecart_par_defaut_cinq_pour_cent_de_la_largeur():
    """Voky, 2026-12-10 : entre deux objets de décor déposés, au moins 5 % de la largeur de l'écran (ici 1000 px : 50 px)."""
    lib = libres_page(300, 1000); poses = semer.semer(lib, FORMES, 0.25, 1)
    assert len(poses) >= 2
    assert _plus_petit_ecart(_masques(lib, poses)) >= 50


def test_ecart_explicite():
    lib = libres_page(300, 1000); poses = semer.semer(lib, FORMES, 0.25, 1, ecart=120)
    assert len(poses) >= 2
    assert _plus_petit_ecart(_masques(lib, poses)) >= 120


def test_hauteur_visible_tiree_autour_de_la_hauteur_donnee():
    """--hauteur (skill respecter-les-proportions) : chaque forme se pose à une hauteur VISIBLE de 0,85 à 1,15 fois la valeur
    donnée, marges transparentes non comptées, proportions de la forme gardées."""
    a = Image.new('RGBA', (60, 70), (0, 0, 0, 0)); ImageDraw.Draw(a).ellipse((0, 20, 59, 49), fill=(255, 255, 255, 255))  # 30 visibles sur 70
    formes = [a, forme(50, 40, 10), forme(80, 24)]
    lib = libres_page(300, 1000); poses = semer.semer(lib, formes, 0.25, 1, hauteur=40)
    assert len(poses) >= 3
    for p in poses:
        e = semer.empreinte(formes[p['forme']], p['largeur'], p['miroir']); visible = np.nonzero(e.any(axis=1))[0]
        assert 0.85 * 40 - 1 <= visible[-1] - visible[0] + 1 <= 1.15 * 40 + 1


def test_semer_une_fois(tmp_path):
    """--une-fois (skill nouvelle-application : une seule forme par objet de décor) : chaque forme posée une fois, à --ecart px au moins
    des autres poses et des blocs, quelle que soit la cible."""
    cinq = [forme(60, 30), forme(50, 40, 10), forme(80, 24), forme(40, 40), forme(70, 35, 15)]
    lib = libres_page(400, 1000); bloc = ~lib
    poses = semer.semer(lib, cinq, 0.99, 1, ecart=50, une_fois=True)
    assert sorted(p['forme'] for p in poses) == [0, 1, 2, 3, 4]
    masques = []
    for p in poses:
        m = np.zeros(lib.shape, bool); e = semer.empreinte(cinq[p['forme']], p['largeur'], p['miroir']); h, w = e.shape
        m[p['y']:p['y'] + h, p['x']:p['x'] + w] = e; masques.append(m)
        assert nd.distance_transform_edt(~bloc)[m].min() >= 50                                     # loin du bloc
    assert _plus_petit_ecart(masques) >= 50
    Image.fromarray(lib).save(tmp_path / 'libres.png')
    for i, f in enumerate(cinq): f.save(tmp_path / f'{i}.png')
    r = subprocess.run([sys.executable, str(SCRIPT), '--libres', str(tmp_path / 'libres.png'), '--une-fois', '--ecart', '50',
                        '--formes', *[str(tmp_path / f'{i}.png') for i in range(5)]], capture_output=True, text=True)
    assert r.returncode == 0 and sorted(p['forme'] for p in json.loads(r.stdout)) == [0, 1, 2, 3, 4], r.stderr
