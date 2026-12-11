"""Tests de decouper-planche.py : uv run -q --with pytest --with numpy --with Pillow python -m pytest -q test_decouper_planche.py"""
import importlib.util, json, pathlib
import numpy as np
from PIL import Image, ImageSequence

spec = importlib.util.spec_from_file_location('dp', pathlib.Path(__file__).with_name('decouper-planche.py'))
dp = importlib.util.module_from_spec(spec); spec.loader.exec_module(dp)


def planche(tmp_path, opaque=False):
    """Planche 2 × 4 de cases 120 × 80 : chaque case d'une couleur, un disque opaque au milieu, le reste transparent sauf `opaque`."""
    a = np.zeros((320, 240, 4), np.uint8)
    yy, xx = np.mgrid[0:80, 0:120]
    for k in range(8):
        r, c = divmod(k, 2); case = a[r * 80:(r + 1) * 80, c * 120:(c + 1) * 120]
        case[..., :3] = (30 * k, 200 - 20 * k, 90); case[..., 3] = 255 if opaque else 0
        case[(yy - 40) ** 2 + (xx - 60) ** 2 < 400, 3] = 255
    p = tmp_path / 'planche.png'; Image.fromarray(a, 'RGBA').save(p)
    (tmp_path / 'planche.png.usage.json').write_text(json.dumps({'total_output_tokens': 1120}))
    return p


def test_huit_images_de_400_ms_transparentes(tmp_path):
    p = planche(tmp_path); out = tmp_path / 'gif'
    assert dp.main([str(p), str(out), '--original', 'o.png']) == 0
    g = Image.open(out / 'brut.gif'); fr = list(ImageSequence.Iterator(g))
    assert len(fr) == 8 and all(f.info['duration'] == 400 for f in fr)
    a = np.asarray(fr[3].convert('RGBA'))
    assert a.shape[:2] == (74, 114) and a[0, 0, 3] == 0 and a[37, 57, 3] == 255     # coin transparent, disque opaque
    job = json.loads((out / 'job.json').read_text())
    assert job['images'] == 8 and job['ms'] == 400 and job['usage']['total_output_tokens'] == 1120
    assert job['aligne_sur_l_original']['original'] == 'o.png' and job['fenetre'] is False


def test_ordre_de_lecture(tmp_path):
    p = planche(tmp_path); out = tmp_path / 'gif'; dp.main([str(p), str(out), '--original', 'o.png'])
    fr = [np.asarray(f.convert('RGBA')) for f in ImageSequence.Iterator(Image.open(out / 'brut.gif'))]
    rouges = [int(f[5, 5, 0]) if f[5, 5, 3] else int(f[37, 57, 0]) for f in fr]
    assert rouges == sorted(rouges)                                                  # 30 × k croît dans l'ordre de lecture


def test_fenetre_opaque(tmp_path):
    p = planche(tmp_path, opaque=True); out = tmp_path / 'gif'
    dp.main([str(p), str(out), '--original', 'o.png', '--fenetre', '--grille', '2x4', '--ms', '400'])
    a = np.asarray(Image.open(out / 'brut.gif').convert('RGBA'))
    assert (a[..., 3] == 255).all() and json.loads((out / 'job.json').read_text())['fenetre'] is True
