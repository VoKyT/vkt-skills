"""Tests de detourer-scene.py et du refus d'une image à part coupée (commun.bords_coupes), avec le faux détoureur de test_decouper.
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_detourer_scene.py"""
import json, os, re, subprocess, sys, numpy as np
from PIL import Image
from test_decouper import FAUX_REMBG, _decouper

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'detourer-scene.py')
H, W = 300, 400


def _page():
    """Un disque orange (un personnage) sur le ciel #a2e0f5, centré en (200, 150), rayon 50 : de y 100 à 200."""
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)
    yy, xx = np.mgrid[:H, :W]; p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = (230, 90, 40)
    return p


def _detourer(tmp_path, page, *args, sortie='scene.png'):
    """detourer-scene.py lancé avec le faux détoureur ; DECOR_CALQUES retiré : le script importe le commun.py de son dossier."""
    faux = tmp_path / 'faux'; (faux / 'rembg').mkdir(parents=True, exist_ok=True); (faux / 'rembg' / '__init__.py').write_text(FAUX_REMBG)
    Image.fromarray(page).save(tmp_path / 'page.png')
    env = {k: v for k, v in os.environ.items() if k != 'DECOR_CALQUES'}
    env['PYTHONPATH'] = str(faux) + os.pathsep + os.environ.get('PYTHONPATH', '')
    return subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / 'sortie' / sortie), '--fond', 'ciel',
                           *args], capture_output=True, text=True, env=env)


def _hors_planches(d):
    """Les fichiers d'un dossier de sortie autres que les planches de coupe (<nom>-coupe-<côté>.png) : une découpe refusée n'écrit que
    ses planches, jamais l'image ni son contrôle (M1 ; planches : décision du maître, 2026-11-29)."""
    return [f.name for f in d.iterdir() if not re.fullmatch(r'.+-coupe-.+\.png', f.name)] if d.exists() else []


def test_une_exclusion_qui_traverse_un_personnage_sort_en_code_1(tmp_path):
    """Le bas d'une exclusion (boîte d'un panneau) traverse le disque : l'image à part sortirait tranchée, comme la mascotte de l'arrivée
    du Product Engineer (--exclure 65,3045,1850,3402, 2026-11-28). Code 1, « exclusion 1, bas » ; l'exclusion qui contourne le disque passe."""
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130')
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'exclusion 1, bas' in r.stdout, r.stdout
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,60')
    assert r.returncode == 0, r.stdout + r.stderr


def test_une_coupe_permise_passe(tmp_path):
    """Une coupe gardée (deux voisins qui se touchent, chacun image à part ; cadre droit par dessin) passe avec sa raison :
    --coupe-permise nom:côté=raison, dans detourer-scene.py comme dans decouper.py --zone. Le nom est celui de l'image ; une permission
    sans raison, ou d'un nom inconnu, est refusée (code 2)."""
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130',
                  '--coupe-permise', 'scene:exclusion 1, bas=voisin qui le touche, image à part lui aussi')
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / 'sortie' / 'scene.png').exists()
    assert 'coupe permise' in r.stderr and 'voisin qui le touche' in r.stderr, r.stderr   # sur stderr : stdout ne porte que la ligne JSON
    assert json.loads(r.stdout.strip().splitlines()[-1]).keys() == {'x', 'y', 'l', 'h'}, r.stdout
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130', '--coupe-permise', 'scene:exclusion 1, bas=')
    assert r.returncode == 2, r.stdout + r.stderr
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130', '--coupe-permise', 'autre:exclusion 1, bas=x')
    assert r.returncode == 2, r.stdout + r.stderr
    r = _decouper(tmp_path, _page(), '--zone', 'perso=100,120,300,260', '--coupe-permise', 'perso:haut=voisin qui le touche')
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / 'sortie' / 'calque-perso.png').exists()


def test_rien_n_est_ecrit_avant_le_code_1(tmp_path):
    """Une découpe refusée n'écrit rien (M1 de la revue du 2026-11-28 : decouper.py écrivait calques, trous et interface avant de sortir en
    code 1, et une sortie d'avant passait pour la nouvelle) : ni l'image de detourer-scene.py, ni son contrôle, ni rien dans le dossier
    de decouper.py."""
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130', '--controle', str(tmp_path / 'sortie' / 'c.png'))
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'exclusion 1, bas' in r.stdout, r.stdout + r.stderr
    assert _hors_planches(tmp_path / 'sortie') == [], _hors_planches(tmp_path / 'sortie')
    r = _decouper(tmp_path, _page(), '--zone', 'perso=100,120,300,260', '--ui', '0,0,40,20')
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'zone perso coupe son élément : haut' in r.stdout, r.stdout
    assert _hors_planches(tmp_path / 'sortie') == [], _hors_planches(tmp_path / 'sortie')   # la planche est celle de detourer-scene.py


def test_un_personnage_blanc_coupe_sort_en_code_1(tmp_path):
    """Un personnage blanc cassé (235) que --birefnet détoure, traversé par le bas d'une exclusion : le blanc est du fond pour la découpe
    (lueur blanche ou crème), pas pour le contrôle, qui le voit continuer comme decouper.py (revue de Task 1.8 : code 0, image tranchée)."""
    p = _page(); yy, xx = np.mgrid[:H, :W]; p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = (235, 235, 235)
    r = _detourer(tmp_path, p, '--boite', '100,40,300,260', '--exclure', '50,0,350,130', '--birefnet')
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'exclusion 1, bas' in r.stdout, r.stdout


def test_verre_un_personnage_qui_sort_du_panneau_sort_en_code_1(tmp_path):
    """Fond verre, boîte posée sur le haut du panneau : le disque passe devant lui et continue sur le ciel au-dessus (point de revue 1).
    Hors du panneau, le contrôle voit ce que voit le détoureur ; dans le panneau, le verre estimé n'est pas l'élément (revue de Task 1.8 :
    code 0, image tranchée). Le même disque dans la boîte passe."""
    p = _page(); p[130:] = (225, 215, 240); yy, xx = np.mgrid[:H, :W]; p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = (230, 90, 40)
    r = _detourer(tmp_path, p, '--fond', 'verre', '--boite', '100,130,300,260', '--verre', '0,130,400,300')
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'haut' in r.stdout, r.stdout
    p = _page(); p[60:] = (225, 215, 240); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = (230, 90, 40)
    r = _detourer(tmp_path, p, '--fond', 'verre', '--boite', '100,90,300,260', '--verre', '0,60,400,300')
    assert r.returncode == 0, r.stdout + r.stderr


def test_verre_sans_panneau_sort_en_code_2(tmp_path):
    """--fond verre estime le verre hors de la boîte, dans le panneau : sans --verre, rien à estimer (ValueError de np.interp, revue de
    Task 1.8). Refus clair, code 2."""
    r = _detourer(tmp_path, _page(), '--fond', 'verre', '--boite', '100,40,300,260')
    assert r.returncode == 2, r.stdout + r.stderr
    assert '--verre' in r.stderr, r.stderr


def _marge(f):
    """Les px transparents (alpha 0) entre le contenu (alpha > 0) et chaque bord du fichier : (haut, bas, gauche, droite)."""
    a = np.asarray(Image.open(f))[..., 3]; ys, xs = np.nonzero(a > 0)
    return ys.min(), a.shape[0] - 1 - ys.max(), xs.min(), a.shape[1] - 1 - xs.max()


def test_l_image_detouree_garde_deux_px_transparents_a_chaque_bord(tmp_path):
    """Rognée au ras du contour (alpha > 0,04), une image au bord net finissait opaque sur la rangée extérieure du fichier : le contrôle 4
    de verifier_montage la disait coupée, entière pourtant (signes-1 de la page Technical Product Owner, 2026-11-29). Le fichier garde
    commun.MARGE_FICHIER px transparents à chaque bord ; la ligne JSON décrit le fichier (le contenu se pose au même pixel de la page).
    Au bord de la page, la marge s'arrête : le bord de la page n'est pas une coupe."""
    import commun
    M = commun.MARGE_FICHIER
    p = _page(); p[:] = (162, 224, 245); p[120:180, 100:200] = (250, 200, 40)     # un rectangle jaune au bord net
    r = _detourer(tmp_path, p, '--boite', '80,100,220,200')
    assert r.returncode == 0, r.stdout + r.stderr
    b = json.loads(r.stdout.strip().splitlines()[-1]); f = tmp_path / 'sortie' / 'scene.png'
    assert _marge(f) == (M, M, M, M), _marge(f)
    a = np.asarray(Image.open(f)); assert (b['l'], b['h']) == (a.shape[1], a.shape[0])
    al = np.zeros((H, W)); al[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['l']] = a[..., 3]
    assert (al[122:178, 102:198] == 255).all() and (al[:, :99] == 0).all() and (al[:, 201:] == 0).all(), 'contenu déplacé'   # 1 px de flou
    p = _page(); p[:] = (162, 224, 245); p[120:180, 0:100] = (250, 200, 40)       # contre le bord gauche de la page
    r = _detourer(tmp_path, p, '--boite', '0,100,140,200')
    assert r.returncode == 0, r.stdout + r.stderr
    b = json.loads(r.stdout.strip().splitlines()[-1]); m = _marge(tmp_path / 'sortie' / 'scene.png')
    assert b['x'] == 0 and m[2] == 0 and (m[0], m[1], m[3]) == (M, M, M), (b, m)


def test_une_boite_qui_tranche_sort_en_code_1_malgre_la_marge(tmp_path):
    """La marge transparente ne cache pas une coupe : une boîte qui tranche le disque (haut à y 120, disque de y 100 à 200) sort
    toujours en code 1, par bords_coupes, sans rien écrire."""
    r = _detourer(tmp_path, _page(), '--boite', '100,120,300,260')
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'coupée : haut' in r.stdout, r.stdout
    assert _hors_planches(tmp_path / 'sortie') == []


def test_un_calque_de_decouper_garde_deux_px_transparents_a_chaque_bord(tmp_path):
    """decouper.py rognait aussi au ras du contour : chaque calque garde commun.MARGE_FICHIER px transparents à chaque bord, et
    calques.json décrit le fichier."""
    import commun
    M = commun.MARGE_FICHIER
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[60:200, 140:260] = (230, 90, 40)
    r = _decouper(tmp_path, p, '--zone', 'perso=100,30,300,260')
    assert r.returncode == 0, r.stdout + r.stderr
    f = tmp_path / 'sortie' / 'calque-perso.png'; b = json.load(open(tmp_path / 'sortie' / 'calques.json'))['perso']
    assert _marge(f) == (M, M, M, M), _marge(f)
    a = np.asarray(Image.open(f)); assert (b['l'], b['h']) == (a.shape[1], a.shape[0])
    al = np.zeros((H, W)); al[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['l']] = a[..., 3]
    assert (al[62:198, 142:258] > 128).all() and (al[:, :136] == 0).all(), 'contenu déplacé'


def test_une_coupe_ecrit_sa_planche_par_cote(tmp_path):
    """Code 1, ou coupe permise : une planche par côté signalé, à côté de la sortie (<nom>-coupe-<côté>.png), chemin sur stderr : la page
    au voisinage du bord, le bord tracé, en rouge ce que l'élément continue au-delà, sur orange ce que l'image garde. L'agent de page y
    juge vite : voisin qui touche (--coupe-permise avec raison) ou vraie coupe (boîte ou exclusion à reprendre)."""
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130')
    assert r.returncode == 1, r.stdout + r.stderr
    f = tmp_path / 'sortie' / 'scene-coupe-exclusion-1-bas.png'
    assert f.exists() and str(f) in r.stderr, (list((tmp_path / 'sortie').iterdir()), r.stderr)
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    assert ((a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] < 60)).sum() > 50, 'pas de rouge : ce qui continue au-delà'
    assert ((a[..., 0] > 230) & (np.abs(a[..., 1] - 140) < 20) & (a[..., 2] < 70)).sum() > 50, 'pas d\'orange : ce que l\'image garde'
    r = _detourer(tmp_path, _page(), '--boite', '100,40,300,260', '--exclure', '50,0,350,130', '--coupe-permise', 'scene:exclusion 1, bas=essai')
    assert r.returncode == 0 and 'scene-coupe-exclusion-1-bas.png' in r.stderr, r.stderr
