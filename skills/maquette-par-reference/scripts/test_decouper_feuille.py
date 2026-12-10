"""Tests de decouper-feuille.py : une feuille de neuf miniatures en grille 3 × 3, coupée à ses gouttières."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCRIPT = Path(__file__).with_name("decouper-feuille.py")
_spec = importlib.util.spec_from_file_location("decouper_feuille", SCRIPT)
df = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(df)

L, H = 1920, 3840
MARGE, GOUTTIERE = 8, 16
CL, CH = 624, 1264  # 8 + 3 × 624 + 2 × 16 + 8 = 1920 ; 8 + 3 × 1264 + 2 × 16 + 8 = 3840
CIEL = (162, 224, 245)  # #a2e0f5 : aucun canal à 235 ou plus sur le rouge


def x0(c):
    return MARGE + c * (CL + GOUTTIERE)


def y0(r):
    return MARGE + r * (CH + GOUTTIERE)


def feuille():
    rgb = np.full((H, L, 3), 255, np.uint8)
    for r in range(3):
        for c in range(3):
            rgb[y0(r):y0(r) + CH, x0(c):x0(c) + CL] = CIEL
            k = 3 * r + c  # une marque propre à chaque case, pour lire l'ordre
            rgb[y0(r) + 100:y0(r) + 140, x0(c) + 40:x0(c) + 400] = (20 * k, 75, 68)
    return rgb


def lancer(rgb, dossier, *options):
    entree = dossier / "feuille.png"
    Image.fromarray(rgb).save(entree)
    sortie = dossier / "sortie"
    r = subprocess.run([sys.executable, str(SCRIPT), str(entree), str(sortie), *options],
                       capture_output=True, text=True)
    fichiers = sorted(sortie.glob("miniature-*.png"), key=lambda f: int(f.stem.split("-")[1])) if sortie.exists() else []
    return r, fichiers, sortie


def test_neuf_pages_grille(tmp_path):
    rgb = feuille()
    assert len(df.gouttieres(rgb, "x")) == 2 and len(df.gouttieres(rgb, "y")) == 2
    r, fichiers, sortie = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert [f.name for f in fichiers] == [f"miniature-{k}.png" for k in range(1, 10)]
    for f in fichiers:
        assert Image.open(f).size == (CL, CH)
    # le numéro s'écrit dans une bande blanche au-dessus de chaque rangée : posé sur la miniature, il cachait le titre (2026-11-23)
    numerotee = Image.open(sortie / "feuille-numerotee.png").convert("RGB")
    assert numerotee.size == (L, 3 * (CH + df.BANDE))
    # la feuille se regarde rangée par rangée : une moitié tranchait la rangée du milieu (2026-11-21)
    assert [Image.open(sortie / f"rangee-{r}.png").size for r in (1, 2, 3)] == [(L, CH + df.BANDE)] * 3
    for k, f in enumerate(fichiers):  # aucune miniature n'est touchée par son numéro
        r, c = divmod(k, 3)
        y = r * (CH + df.BANDE) + df.BANDE
        assert numerotee.crop((x0(c), y, x0(c) + CL, y + CH)).tobytes() == Image.open(f).convert("RGB").tobytes()


def test_ordre_de_lecture(tmp_path):
    """miniature-k est la k-ième case de gauche à droite, puis de haut en bas."""
    r, fichiers, _ = lancer(feuille(), tmp_path)
    assert r.returncode == 0, r.stderr
    for k, f in enumerate(fichiers):
        assert np.asarray(Image.open(f).convert("RGB"))[110, 50, 0] == 20 * k


def test_boites_en_grille():
    gx = [(632, 648), (1272, 1288)]
    gy = [(1272, 1288), (2552, 2568)]
    b = df.boites(L, H, gx, gy)
    assert len(b) == 9
    assert b[0] == (0, 0, 632, 1272) and b[1] == (648, 0, 1272, 1272) and b[3] == (0, 1288, 632, 2552)
    assert b[8] == (1288, 2568, L, H)


def test_gouttiere_fine_de_trois_pixels(tmp_path):
    """L'outil peint parfois une gouttière de 3 px (feuille de l'accueil, 2026-11-21) : elle compte."""
    rgb = feuille()
    a, b = x0(0) + CL, x0(1)  # gouttière [632, 648)
    rgb[:, a:a + 6] = CIEL
    rgb[:, a + 9:b] = CIEL  # il reste [638, 641), blanche sur toute la hauteur
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9


def test_un_nuage_n_est_pas_une_gouttiere(tmp_path):
    rgb = feuille()
    rgb[y0(1) + 300:y0(1) + 900, x0(1) + 100:x0(1) + 400] = 255
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9


def test_gouttiere_en_trop_code_1(tmp_path):
    rgb = feuille()
    rgb[:, x0(1) + 300:x0(1) + 312] = 255  # une colonne de nuage blanche sur toute la hauteur
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 1
    assert fichiers == []


def test_sans_gouttiere_code_1(tmp_path):
    rgb = np.full((H, L, 3), CIEL, np.uint8)
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 1
    assert fichiers == []


def test_cases_egales(tmp_path):
    rgb = np.full((H, L, 3), CIEL, np.uint8)
    r, fichiers, _ = lancer(rgb, tmp_path, "--egales")
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9
    for f in fichiers:
        assert Image.open(f).size == (640, 1280)


def test_rangees_inegales_signalees():
    """Des rangées de hauteurs inégales se signalent (feuille de l'accueil, 2026-11-21 : 1 474, 1 218 et 1 137 px) ; égales, rien."""
    assert df.inegales(H, [(1272, 1288), (2552, 2568)]) is None
    assert df.inegales(H, [(1474, 1480), (2698, 2703)]) == [1474, 1218, 1137]


def test_filet_blanc_pres_du_bord_ignore(tmp_path):
    """Un filet blanc qui traverse les trois barres de navigation du haut (y 45, feuille de Recrutez, 2026-11-22) n'est pas une gouttière."""
    rgb = feuille()
    rgb[45:47, :] = 255
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9


def test_gouttiere_coupee_par_un_liseré(tmp_path):
    """Une gouttière coupée par un liseré (deux bandes blanches à 25 px l'une de l'autre) reste une seule gouttière."""
    rgb = feuille()
    bas = y0(0) + CH  # la gouttière [bas, bas + 16)
    rgb[bas - 40:bas, :] = 255        # la gouttière s'élargit vers le haut
    rgb[bas - 25:bas - 15, :] = (200, 200, 210)  # un liseré gris en travers
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9



def test_gouttiere_traversee_par_une_lueur(tmp_path):
    """La lueur d'un élément traverse la gouttière horizontale sur 5 % de la largeur (feuille de Recrutez, 2026-11-25 : l'arche
    de la miniature 1, 95 % de blanc) : la gouttière se trouve au second essai, à 90 %, et les cases gardent leur taille."""
    rgb = feuille()
    bas = y0(0) + CH  # la gouttière [bas, bas + 16)
    rgb[bas - 30:bas + GOUTTIERE + 30, x0(0) + 200:x0(0) + 300] = (255, 220, 80)
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9 and Image.open(fichiers[0]).size == (CL, CH)
    assert "traversée" in r.stdout

def test_colonnes_decalees_dans_une_rangee(tmp_path):
    """La grille peinte n'est pas toujours alignée : la seconde gouttière de la rangée 1 à x 1 186, celle des rangées 2 et 3 à
    x 1 225 (feuille de Recrutez, 2026-11-23). Les gouttières verticales se cherchent rangée par rangée."""
    rgb = feuille()
    r1 = slice(y0(0), y0(0) + CH)
    a = x0(2) - GOUTTIERE  # la seconde gouttière de la rangée 1, [a, a + 16)
    rgb[r1, a:a + GOUTTIERE] = CIEL        # comblée…
    rgb[r1, a - 40:a - 40 + GOUTTIERE] = 255  # …et repeinte 40 px plus à gauche
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9
    assert Image.open(fichiers[1]).size[0] < CL and Image.open(fichiers[2]).size[0] > CL


def test_gouttiere_d_un_pixel(tmp_path):
    """La seconde gouttière de la rangée 2 ne faisait qu'un pixel (x 1 279, feuille de Recrutez à idées, 2026-11-23) : elle compte."""
    rgb = feuille()
    r2 = slice(y0(1), y0(1) + CH)
    a = x0(2) - GOUTTIERE
    rgb[r2, a:a + GOUTTIERE] = CIEL
    rgb[r2, a + 7] = 255  # une gouttière d'un pixel
    r, fichiers, _ = lancer(rgb, tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(fichiers) == 9


def feuille_2x2():
    """Une feuille de quatre cases (deux rangées de deux), pour l'écran 2 : cases de 944 × 944, gouttière de 16, marges de 8."""
    cote = 944
    rgb = np.full((2 * cote + 32, 2 * cote + 32, 3), 255, np.uint8)
    for r in range(2):
        for c in range(2):
            y, x = 8 + r * (cote + 16), 8 + c * (cote + 16)
            rgb[y:y + cote, x:x + cote] = CIEL
            rgb[y + 100:y + 140, x + 40:x + 400] = (20 * (2 * r + c), 75, 68)
    return rgb, cote


def test_grille_de_quatre(tmp_path):
    """L'écran 2 se propose en deux feuilles de quatre (Voky, 2026-11-25 : « deux grilles de 2 × 2 ») : --grille 2x2."""
    rgb, cote = feuille_2x2()
    r, fichiers, sortie = lancer(rgb, tmp_path, "--grille", "2x2")
    assert r.returncode == 0, r.stderr
    assert [f.name for f in fichiers] == [f"miniature-{k}.png" for k in range(1, 5)]
    assert all(Image.open(f).size == (cote, cote) for f in fichiers)
    assert Image.open(sortie / "feuille-numerotee.png").size == (rgb.shape[1], 2 * (cote + df.BANDE))
    assert not (sortie / "rangee-3.png").exists()


def test_premier_numero(tmp_path):
    """La seconde feuille de quatre continue la numérotation : --premier 5 écrit miniature-5.png à miniature-8.png."""
    rgb, _ = feuille_2x2()
    r, fichiers, _ = lancer(rgb, tmp_path, "--grille", "2x2", "--premier", "5")
    assert r.returncode == 0, r.stderr
    assert [f.name for f in fichiers] == [f"miniature-{k}.png" for k in range(5, 9)]
