"""Tests de raccorder-ecrans.py, lancé comme en vrai (ligne de commande, code de sortie, image et <sortie>.json écrits).
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_raccorder.py"""
import json, os, subprocess, sys, numpy as np
from PIL import Image

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raccorder-ecrans.py')
L_IMG = 480
HAUTEURS = (272, 960, 272)                                   # écran 1, écran 2 long, écran 3, au quart de 1920 × (1088, 3840, 1088)
TONS = ((156, 220, 244), (164, 228, 248), (158, 222, 245))   # trois ciels de tons voisins (7,6 et 5,6 de luminance d'écart)
SIGMA = 3.0                                                  # bruit du ciel, en luminance


def _ciel(h, ton, graine):
    bruit = np.random.default_rng(graine).normal(0, SIGMA, (h, L_IMG, 1))
    return np.clip(np.array(ton, float) + bruit, 0, 255).round().astype(np.uint8)


def _ciels():
    return [_ciel(h, t, k) for k, (h, t) in enumerate(zip(HAUTEURS, TONS))]


def _lum(p):
    return p.astype(float) @ [0.299, 0.587, 0.114]


def _bruit(images):
    """Le bruit du ciel : l'écart type de la luminance d'un pixel, le plus faible des sources."""
    return min(float(_lum(im).std()) for im in images)


def _marche(image, colonnes):
    """Le plus grand écart de luminance moyenne entre deux rangées voisines, sur les colonnes données."""
    return float(np.abs(np.diff(_lum(image[:, colonnes]).mean(1))).max())


def _raccorder(tmp_path, images, *options):
    chemins = []
    for k, im in enumerate(images, 1):
        chemins.append(str(tmp_path / f'ecran{k}.png')); Image.fromarray(im).save(chemins[-1])
    sortie = tmp_path / 'entiere.png'
    r = subprocess.run([sys.executable, SCRIPT, *chemins, str(sortie), *options], capture_output=True, text=True)
    page = np.asarray(Image.open(sortie).convert('RGB')) if sortie.exists() else None
    info = json.load(open(tmp_path / 'entiere.json')) if (tmp_path / 'entiere.json').exists() else None
    return r, page, info


def _fondu_naif(a, b, chev):
    """Témoin : a et b qui se recouvrent de chev rangées, fondues en ligne droite, sans regarder ce qu'il y a dessous."""
    w = np.linspace(0, 1, chev)[:, None, None]
    milieu = a[-chev:] * (1 - w) + b[:chev] * w
    return np.concatenate([a[:-chev], milieu.round().astype(np.uint8), b[chev:]])


def test_trois_ciels_voisins_sans_couture(tmp_path):
    ims = _ciels(); bruit = _bruit(ims); toutes = slice(None)
    assert _marche(np.concatenate(ims), toutes) > 2 * bruit     # témoin : empilées sans fondu, la couture se voit
    r, page, info = _raccorder(tmp_path, ims)
    assert r.returncode == 0, r.stdout + r.stderr
    assert page.shape[1] == L_IMG and sum(HAUTEURS) - 2 * HAUTEURS[0] < page.shape[0] <= sum(HAUTEURS)
    assert _marche(page, toutes) < bruit
    for rac in info['raccords']:                               # un fondu sur une bande, pas une couture dure, sur toute la largeur
        assert rac['demi_bande_min'] >= 16 and rac['a_repeindre'] == []
    y = [e['y'] for e in info['ecrans']]; o1, o2 = (rac['chevauchement'] for rac in info['raccords'])
    assert y == [0, HAUTEURS[0] - o1, HAUTEURS[0] - o1 + HAUTEURS[1] - o2] and page.shape[0] == sum(HAUTEURS) - o1 - o2
    # hors des chevauchements, chaque écran est au pixel : rien n'est redessiné
    assert (page[:y[1]] == ims[0][:y[1]]).all()
    assert (page[y[1] + o1:y[2]] == ims[1][o1:HAUTEURS[1] - o2]).all()
    assert (page[y[2] + o2:] == ims[2][o2:]).all()


def test_le_fondu_evite_un_objet_pres_du_bord(tmp_path):
    ims = _ciels(); bruit = _bruit(ims)
    ims[1][12:52, 100:160] = (220, 40, 60)                      # objet rouge, 12 px sous le haut de l'écran 2
    ims[0][-52:-12, 300:360] = (40, 180, 60)                    # objet vert, 12 px au-dessus du bas de l'écran 1
    zone_rouge, zone_verte = (slice(10, 54), slice(98, 162)), (slice(HAUTEURS[0] - 54, HAUTEURS[0] - 10), slice(298, 362))
    temoin = _fondu_naif(ims[0], ims[1], 64)                    # témoin : un fondu posé sans regarder passe sur les deux objets
    assert not (temoin[HAUTEURS[0] - 64:][zone_rouge] == ims[1][zone_rouge]).all()
    assert not (temoin[zone_verte] == ims[0][zone_verte]).all()
    r, page, info = _raccorder(tmp_path, ims)
    assert r.returncode == 0, r.stdout + r.stderr
    y2 = info['ecrans'][1]['y']
    # chaque objet et 2 px autour, au pixel : ni fondu (aucune double image) ni retiré
    assert (page[y2:][zone_rouge] == ims[1][zone_rouge]).all()
    assert (page[zone_verte] == ims[0][zone_verte]).all()
    assert _marche(page, np.r_[0:90, 170:290, 370:L_IMG]) < bruit


def test_un_objet_coupe_par_le_bord_reste_entier_et_se_signale(tmp_path):
    ims = _ciels()
    ims[0][-120:, 200:260] = (40, 180, 60)                      # touche le bas de l'écran 1 : coupé par le cadre de son image
    r, page, info = _raccorder(tmp_path, ims)
    assert r.returncode == 1, r.stdout + r.stderr               # une couture qu'aucun fondu ne peut joindre : à repeindre
    rac = info['raccords'][0]
    assert any(x0 <= 200 and x1 >= 260 for x0, x1, *_ in rac['a_repeindre'])
    zone = (slice(HAUTEURS[0] - 124, HAUTEURS[0]), slice(196, 264))
    assert (page[zone] == ims[0][zone]).all()                   # rien n'est retiré : l'objet entier reste dans la page
    masque = np.asarray(Image.open(tmp_path / 'entiere_a-repeindre.png'))
    assert masque.shape[:2] == page.shape[:2] and (masque[HAUTEURS[0] - 8:HAUTEURS[0] + 8, 200:260, 3] < 128).all()
    assert (masque[:HAUTEURS[0] - 200, :, 3] == 255).all()      # au format de trous.png : transparent = à repeindre, le reste opaque


def test_sans_argument_dit_l_usage():
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True)
    assert r.returncode == 2 and 'Usage' in r.stderr


def test_un_chevauchement_impose(tmp_path):
    """--chevauchement 8,24 : chaque raccord prend le recouvrement donné, rien d'autre ; l'écran d'après reste à son y imposé (un écran
    1 neuf raccordé aux écrans gardés d'une page, sans les déplacer d'un pixel : agents ecran1-travailler et ecran1-accueil, 2026-12-01)."""
    ims = _ciels()
    r, page, info = _raccorder(tmp_path, ims, '--chevauchement', '8,24')
    assert r.returncode in (0, 1), r.stdout + r.stderr
    assert [rac['chevauchement'] for rac in info['raccords']] == [8, 24]
    assert [e['y'] for e in info['ecrans']] == [0, HAUTEURS[0] - 8, HAUTEURS[0] - 8 + HAUTEURS[1] - 24]
