"""Tests de `proportions.py` : hauteur visible d'un objet posé, hauteur cible d'après l'étalon, vérification d'une page."""
import json, pathlib, subprocess, sys

import pytest
from PIL import Image, ImageDraw

import proportions

SCRIPT = pathlib.Path(__file__).with_name('proportions.py')
TABLE = {'_': 'test', 'sortes': {'ours': {'metres': 1, 'etalon': True}, 'buisson': {'metres': 1},
                                 'fleur': {'metres': 0.5}, 'nuage': {'metres': 1}}}


def objet(l, h, haut=0, bas=0, alpha=255):
    """Image l × (haut + h + bas) : un rectangle opaque de h px, des marges transparentes au-dessus et au-dessous."""
    im = Image.new('RGBA', (l, haut + h + bas), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle((0, haut, l - 1, haut + h - 1), fill=(90, 160, 60, alpha)); return im


def test_hauteur_visible_ignore_les_marges_transparentes():
    assert proportions.hauteur_visible(objet(100, 50, haut=30, bas=20), 100) == pytest.approx(50)


def test_hauteur_visible_a_l_echelle_de_la_largeur_posee():
    assert proportions.hauteur_visible(objet(100, 50, haut=30), 200) == pytest.approx(100)


def test_hauteur_visible_seuil_alpha():
    im = objet(100, 50, haut=10); ImageDraw.Draw(im).rectangle((0, 0, 99, 9), fill=(0, 0, 0, 7))   # voile sous le seuil
    assert proportions.hauteur_visible(im, 100) == pytest.approx(50)


def test_hauteur_visible_accepte_un_chemin(tmp_path):
    objet(40, 20, haut=5).save(tmp_path / 'a.png')
    assert proportions.hauteur_visible(tmp_path / 'a.png', 80) == pytest.approx(40)


def test_hauteur_cible():
    assert proportions.hauteur_cible('fleur', TABLE, 300) == pytest.approx(150)
    assert proportions.hauteur_cible('buisson', TABLE, 300) == pytest.approx(300)


def test_hauteur_cible_etalon_en_metres_quelconques():
    t = {'sortes': {'ours': {'metres': 2, 'etalon': True}, 'fleur': {'metres': 0.5}}}
    assert proportions.hauteur_cible('fleur', t, 400) == pytest.approx(100)


def test_sorte_absente_est_une_erreur_nommee():
    with pytest.raises(proportions.SorteInconnue, match='arbre'):
        proportions.hauteur_cible('arbre', TABLE, 300)


def test_table_sans_etalon_ou_a_deux_etalons():
    with pytest.raises(ValueError, match='étalon'):
        proportions.hauteur_cible('fleur', {'sortes': {'fleur': {'metres': 0.5}}}, 300)
    deux = {'sortes': {'ours': {'metres': 1, 'etalon': True}, 'chat': {'metres': 0.3, 'etalon': True}}}
    with pytest.raises(ValueError, match='étalon'):
        proportions.hauteur_cible('ours', deux, 300)


def page():
    """Deux ours (300 et 320 px visibles : étalon 310), un buisson juste, une fleur trop petite, un nuage dans la tolérance."""
    return [
        {'nom': 'ours gauche', 'sorte': 'ours', 'image': objet(200, 300, haut=40), 'largeur': 200},
        {'nom': 'ours droit', 'sorte': 'ours', 'image': objet(100, 160), 'largeur': 200},
        {'nom': 'buisson 1', 'sorte': 'buisson', 'image': objet(150, 155, bas=10), 'largeur': 300},
        {'nom': 'fleur 1', 'sorte': 'fleur', 'image': objet(50, 50), 'largeur': 50},
        {'nom': 'nuage 1', 'sorte': 'nuage', 'image': objet(300, 280), 'largeur': 300},
    ]


def test_verifier_mesure_les_objets_de_decor_seulement():
    r = proportions.verifier(page(), TABLE)
    assert [o['nom'] for o in r] == ['buisson 1', 'fleur 1', 'nuage 1']          # les ours sont l'étalon, pas mesurés
    b, f, n = r
    assert b['hauteur'] == pytest.approx(310) and b['cible'] == pytest.approx(310) and b['ok']
    assert f['cible'] == pytest.approx(155) and f['ecart'] == pytest.approx(50 / 155 - 1) and not f['ok']
    assert n['ecart'] == pytest.approx(280 / 310 - 1) and n['ok']                  # -9,7 % : dans 15 %


def test_verifier_tolerance():
    assert not proportions.verifier(page(), TABLE, tolerance=0.05)[2]['ok']


def test_verifier_sorte_absente_de_la_table():
    objets = page() + [{'nom': 'arbre 1', 'sorte': 'arbre', 'image': objet(10, 10), 'largeur': 10}]
    with pytest.raises(proportions.SorteInconnue, match='arbre'):
        proportions.verifier(objets, TABLE)


def test_verifier_sans_objet_etalon():
    with pytest.raises(ValueError, match='étalon'):
        proportions.verifier(page()[2:], TABLE)


def ecrire(tmp_path, objets):
    for i, o in enumerate(objets):
        o['image'].save(tmp_path / f'{i}.png'); o['image'] = f'{i}.png'           # chemin relatif au fichier des objets
    (tmp_path / 'objets.json').write_text(json.dumps(objets)); (tmp_path / 'table.json').write_text(json.dumps(TABLE))


def lancer(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def test_cli_code_1_hors_tolerance(tmp_path):
    ecrire(tmp_path, page())
    r = lancer('--table', tmp_path / 'table.json', '--objets', tmp_path / 'objets.json')
    assert r.returncode == 1 and 'fleur 1' in r.stdout and 'buisson 1' in r.stdout and 'ours gauche' not in r.stdout


def test_cli_code_0_dans_la_tolerance(tmp_path):
    objets = page(); objets[3]['largeur'] = 155                                        # la fleur posée à sa cible
    ecrire(tmp_path, objets)
    r = lancer('--table', tmp_path / 'table.json', '--objets', tmp_path / 'objets.json', '--tolerance', '0.15')
    assert r.returncode == 0, r.stdout + r.stderr


def test_cli_cible(tmp_path):
    (tmp_path / 'table.json').write_text(json.dumps(TABLE))
    r = lancer('--cible', 'fleur', '--table', tmp_path / 'table.json', '--etalon-px', 300)
    assert r.returncode == 0 and float(r.stdout) == pytest.approx(150)
