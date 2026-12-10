"""Tests de nettoyer-alpha.py : le voile d'alpha des images Codex retiré, le bord antialiasé gardé.
uv run -q --with pytest --with Pillow --with numpy python -m pytest -p no:cacheprovider test_nettoyer_alpha.py"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

SCRIPT = Path(__file__).with_name('nettoyer-alpha.py')


def test_le_voile_disparait_le_plein_se_ferme_le_bord_reste(tmp_path):
    """Une image Codex « transparente » : parties opaques à 240-254, voile d'alpha 1 à 15 sur toute la toile (l'atelier de « Votre
    logiciel sur mesure », 2026-11-27). Le voile passe à 0, le plein à 255, le bord antialiasé (16 à 239) ne bouge pas, ni les couleurs."""
    a = np.full((60, 80), 9, np.uint8); a[20:40, 20:60] = 247; a[19, 20:60] = 128; a[40, 20:60] = 30
    rgb = np.zeros((60, 80, 3), np.uint8); rgb[..., 0] = 200; rgb[..., 1] = np.arange(80)[None]; rgb[..., 2] = np.arange(60)[:, None]
    Image.fromarray(np.dstack([rgb, a]), 'RGBA').save(tmp_path / 'g.png')
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'g.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    b = np.asarray(Image.open(tmp_path / 'g.png'))
    assert (b[..., 3][a == 9] == 0).all() and (b[..., 3][a == 247] == 255).all()
    assert (b[19, 20:60, 3] == 128).all() and (b[40, 20:60, 3] == 30).all()
    assert (b[..., :3] == rgb).all()
    assert (np.asarray(Image.open(tmp_path / 'g-brut.png')) == np.dstack([rgb, a])).all()   # l'original gardé à côté
    assert 'voile' in r.stdout


def test_une_image_sans_transparence_ne_change_pas(tmp_path):
    rgb = np.random.default_rng(1).integers(0, 255, (30, 40, 3), dtype=np.uint8); Image.fromarray(rgb).save(tmp_path / 'g.png')
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'g.png')], capture_output=True, text=True)
    assert r.returncode == 0 and (np.asarray(Image.open(tmp_path / 'g.png')) == rgb).all() and not (tmp_path / 'g-brut.png').exists()
