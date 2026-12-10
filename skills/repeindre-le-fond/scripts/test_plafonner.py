"""Tests de plafonner-ciel.py --mesurer, lancé comme en vrai (ligne de commande, code de sortie, carte écrite).
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_plafonner.py"""
import os, subprocess, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plafonner-ciel.py')
LIMITE = '#a2e0f5'


def _lineaire(c):
    c = np.asarray(c, float) / 255; return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def _L(rgb):
    """L* CIE (blanc D65) d'une couleur sRGB 8 bits, calculé à part pour juger le script."""
    y = float(_lineaire(rgb) @ [0.2126, 0.7152, 0.0722]); return 116 * np.cbrt(y) - 16 if y > 0.008856 else 903.3 * y


def _Lim(im):
    """L* de chaque pixel d'une image sRGB 8 bits."""
    y = _lineaire(im) @ [0.2126, 0.7152, 0.0722]; return np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y)


def _sous(hexa, dL):
    """La couleur 8 bits de la teinte de hexa (lumière linéaire réduite) dont le L* est à dL sous le sien, à 0,25 près."""
    base = np.array([int(hexa[i:i + 2], 16) for i in (1, 3, 5)], float); lin = _lineaire(base); cible = _L(base) - dL
    bas, haut = 0.0, 1.0
    for _ in range(50):
        k = (bas + haut) / 2; s = np.where(lin * k > 0.0031308, 1.055 * (lin * k) ** (1 / 2.4) - 0.055, 12.92 * lin * k) * 255
        bas, haut = (k, haut) if _L(s) < cible else (bas, k)
    v = np.round(s); assert abs(_L(v) - cible) < 0.25; return tuple(int(x) for x in v)


def _mesurer(image, *options):
    return subprocess.run([sys.executable, SCRIPT, str(image), '--mesurer', *options], capture_output=True, text=True)


def test_ecart_2_passe_1_5_et_refait_2_5(tmp_path):
    """Un ciel uni à 1,5 L* sous la limite passe à --ecart 2 (code 0), à 2,5 il refait (code 1) ; sans --ecart (0,5 L*), 1,5 refait."""
    codes = {}
    for dL in (1.5, 2.5):
        Image.new('RGB', (400, 300), _sous(LIMITE, dL)).save(tmp_path / f'{dL}.png')
        codes[dL] = _mesurer(tmp_path / f'{dL}.png', '--ecart', '2').returncode
    assert codes == {1.5: 0, 2.5: 1}
    assert _mesurer(tmp_path / '1.5.png').returncode == 1


def test_carte_marque_les_plages_en_rouge(tmp_path):
    """La carte : le ciel compté en vert, ses plages à plus de --ecart L* sous la limite en rouge, sous une clé qui montre les deux."""
    p = np.zeros((600, 400, 3), np.uint8); p[:300] = _sous(LIMITE, 0); p[300:] = _sous(LIMITE, 3)   # haut à la limite, bas trop foncé
    Image.fromarray(p).save(tmp_path / 'ciel.png')
    r = _mesurer(tmp_path / 'ciel.png', '--ecart', '2', '--carte', str(tmp_path / 'carte.png'))
    assert r.returncode == 1, r.stderr
    c = np.asarray(Image.open(tmp_path / 'carte.png').convert('RGB')).astype(int); cle = c.shape[0] - 600   # la clé, au-dessus
    assert c.shape[1] == 400 and cle > 0
    vert, rouge = c[cle + 150, 200], c[cle + 450, 200]
    assert vert[1] > vert[0] + 40 and vert[1] > vert[2] + 40, vert
    assert rouge[0] > rouge[1] + 80 and rouge[0] > rouge[2] + 80, rouge


def test_ouvert_ignore_l_ombre_d_un_panneau_et_garde_le_ciel_loin(tmp_path):
    """--ouvert 40 : l'ombre peinte sous un panneau (20 px, 3 L* sous la limite) n'est pas du ciel ouvert (code 0) ; sans l'option,
    elle compte (code 1) ; une plage trop foncée loin de tout élément compte toujours (code 1)."""
    p = np.zeros((600, 400, 3), np.uint8); p[:] = _sous(LIMITE, 0)
    p[100:200, 100:300] = 255                                   # le panneau (blanc : pas du ciel)
    p[200:220, 100:300] = _sous(LIMITE, 3)                      # son ombre peinte
    Image.fromarray(p).save(tmp_path / 'ombre.png')
    assert _mesurer(tmp_path / 'ombre.png', '--ecart', '2', '--ouvert', '40').returncode == 0
    assert _mesurer(tmp_path / 'ombre.png', '--ecart', '2').returncode == 1
    p[450:560, 50:350] = _sous(LIMITE, 3)                       # une bande foncée en plein ciel
    Image.fromarray(p).save(tmp_path / 'bande.png')
    assert _mesurer(tmp_path / 'bande.png', '--ecart', '2', '--ouvert', '40').returncode == 1


def test_mesurer_ignore_un_grain_et_garde_une_plage(tmp_path):
    """--mesurer : une tache de 20 × 20 px trop foncée en plein ciel (un bout de décor bleuté pris pour du ciel : 16 × 23 px dans un
    écran holographique, 14 × 8 px d'ombre de nuage, 2026-11-20) ne refait pas la page (code 0) ; une plage de 40 × 40 px, si (code 1)."""
    p = np.zeros((600, 400, 3), np.uint8); p[:] = _sous(LIMITE, 0); p[200:220, 200:220] = _sous(LIMITE, 3)
    Image.fromarray(p).save(tmp_path / 'grain.png')
    assert _mesurer(tmp_path / 'grain.png', '--ecart', '2').returncode == 0
    p[400:440, 100:140] = _sous(LIMITE, 3)
    Image.fromarray(p).save(tmp_path / 'plage.png')
    assert _mesurer(tmp_path / 'plage.png', '--ecart', '2').returncode == 1


def test_plafonne_le_ciel_sans_toucher_un_grand_decor_bleu(tmp_path):
    """Un grand décor lisse bleu n'est pas le ciel de la page : la pièce bleue du puzzle de Projets (H 215°, S 0,8) passait de
    (37, 115, 248) à (169, 225, 255) et l'intérieur d'une carte bleu moyen (H 205°, S 0,6) pâlissait (2026-11-21). Ici, un ciel bruité
    de la teinte de celui des pages, trop foncé, se plafonne (mesure à code 0 après, 1 avant) ; les deux régions bleues restent au pixel."""
    rng = np.random.default_rng(0)
    p = np.clip(np.array([126, 207, 230.]) + rng.normal(0, 1.2, (600, 800, 1)), 0, 255)   # ciel H 193°, S 0,45, V 0,9 : 5 L* sous la limite
    p[100:300, 100:350] = (49, 132, 247)                                                   # pièce bleu saturé, H 215°, S 0,8
    p[320:520, 420:720] = (92, 172, 230)                                                   # carte bleu moyen, H 205°, S 0,6
    p[330:336, 450:690] = (126, 207, 230)   # son reflet clair, de la couleur du ciel : petite région de la carte, pas du ciel (Projets)
    p = p.round().astype(np.uint8); Image.fromarray(p).save(tmp_path / 'page.png')
    assert _mesurer(tmp_path / 'page.png').returncode == 1
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    q = np.asarray(Image.open(tmp_path / 'sortie.png').convert('RGB'))
    assert (q[100:300, 100:350] == p[100:300, 100:350]).all(), q[200, 225]
    assert (q[320:520, 420:720] == p[320:520, 420:720]).all(), q[420, 570]
    assert (q[20:80, 20:780] != p[20:80, 20:780]).any(-1).mean() > 0.9   # le ciel, lui, s'est éclairci
    assert _mesurer(tmp_path / 'sortie.png').returncode == 0


def _marche(p, q):
    """La plus grande marche de l'éclaircissement entre deux rangées voisines (luma, moyenne de la rangée), en niveaux sur 255."""
    d = (q.astype(float) - p.astype(float)) @ [0.299, 0.587, 0.114]; return np.abs(np.diff(d.mean(1))).max()


def test_l_eclaircissement_s_eteint_en_douceur_dans_l_ombre_d_un_nuage(tmp_path):
    """Le ciel qui se fond dans l'ombre lavande d'un nuage : l'éclaircissement s'arrêtait net là où le ciel cessait d'être reconnu,
    marche de 16 à 22 niveaux en bas de l'écran 1 de Recrutez (2026-11-27). Ici, d'une rangée à la suivante, l'éclaircissement ne saute
    pas de plus d'un niveau ; le corps du nuage reste au pixel et le ciel se plafonne."""
    rng = np.random.default_rng(1); H = 600
    ciel, ombre, corps = np.array([126, 207, 230.]), np.array([196, 190, 240.]), np.array([238, 232, 252.])
    t = np.clip((np.arange(H) - 250) / 150, 0, 1)[:, None]; t2 = np.clip((np.arange(H) - 400) / 60, 0, 1)[:, None]
    rangs = ciel * (1 - t) + ombre * t; rangs = rangs * (1 - t2) + corps * t2              # ciel → ombre lavande → corps du nuage
    p = np.clip(rangs[:, None, :] + rng.normal(0, 1.2, (H, 400, 1)), 0, 255).round().astype(np.uint8)
    Image.fromarray(p).save(tmp_path / 'nuage.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'nuage.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    q = np.asarray(Image.open(tmp_path / 'sortie.png').convert('RGB'))
    assert _marche(p, q) < 1, _marche(p, q)
    assert (q[480:] == p[480:]).all()                                                     # le corps du nuage, intact
    assert _mesurer(tmp_path / 'sortie.png', '--ecart', '2', '--ouvert', '40').returncode == 0


def test_mesurer_brute_compte_une_marche_et_pas_un_fondu(tmp_path):
    """--mesurer --brute : un éclaircissement qui s'arrête net dans un dégradé lisse (marche de 20 niveaux, comme en bas de l'écran 1 de
    Recrutez) sort en code 1 ; le même qui s'éteint sur 60 rangées, en code 0. Sans --brute, la mesure du ciel ne la voit pas."""
    rangs = np.linspace([200, 235, 250.], [205, 200, 245.], 400)                     # ciel déjà clair vers ombre lavande, lisse
    p = np.repeat(rangs[:, None], 300, 1)
    net = p.copy(); net[:200] += 20                                                     # éclairci jusqu'à la rangée 200, puis rien
    rampe = p + 20 * np.clip((260 - np.arange(400)) / 60, 0, 1)[:, None, None]          # le même, éteint de 200 à 260
    for nom, im in (('brute', p), ('net', net), ('rampe', rampe)):
        Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8)).save(tmp_path / f'{nom}.png')
    assert _mesurer(tmp_path / 'net.png', '--brute', str(tmp_path / 'brute.png')).returncode == 1
    assert _mesurer(tmp_path / 'rampe.png', '--brute', str(tmp_path / 'brute.png')).returncode == 0
    assert _mesurer(tmp_path / 'net.png').returncode == 0


def test_mesurer_brute_ne_compte_pas_un_assombrissement(tmp_path):
    """--mesurer --brute ne compte que l'éclaircissement : le fonçage des fantômes (fantomes.py --foncer, avant la découpe) assombrit
    leur corps lisse, et Projets sortait deux « marches » de 70 et 57 px, toutes au bord du fonçage (2026-11-27). Ici, un carré lisse
    foncé de 20 niveaux sort en code 0 ; le même éclairci de 20 niveaux, en code 1."""
    rangs = np.linspace([200, 235, 250.], [205, 200, 245.], 400); p = np.repeat(rangs[:, None], 300, 1)
    fonce, clair = p.copy(), p.copy(); fonce[150:250, 100:200] -= 20; clair[150:250, 100:200] += 20
    for nom, im in (('brute', p), ('fonce', fonce), ('clair', clair)):
        Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8)).save(tmp_path / f'{nom}.png')
    r = _mesurer(tmp_path / 'fonce.png', '--brute', str(tmp_path / 'brute.png'))
    assert r.returncode == 0, r.stdout
    assert _mesurer(tmp_path / 'clair.png', '--brute', str(tmp_path / 'brute.png')).returncode == 1


def test_mesurer_brute_juge_le_ciel_que_le_plafonnement_a_plafonne(tmp_path):
    """--mesurer --brute : le ciel se cherche sur la brute, comme le plafonnement le cherche. Le plafonnement tire la teinte du ciel
    vers celle de la limite ; une cascade bleue qu'il a épargnée (Technical Product Owner, 2026-11-27), loin de la teinte du ciel brut
    mais proche de celle de la limite, devenait « de la couleur du ciel » sur l'image plafonnée et comptait comme ciel trop foncé.
    Ici : ciel brut turquoise vert, cascade bleue bordée d'un trait foncé ; plafonnée, puis mesurée : code 0 avec --brute, 1 sans."""
    rng = np.random.default_rng(2)
    p = np.clip(np.array([95, 200, 205.]) + rng.normal(0, 1.2, (600, 800, 1)), 0, 255)   # ciel brut, 11 L* sous la limite
    p[96:504, 376:424] = (30, 90, 140); p[100:500, 380:420] = (120, 178, 205)               # la cascade et son trait
    p = p.round().astype(np.uint8); Image.fromarray(p).save(tmp_path / 'brute.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'brute.png'), str(tmp_path / 'plafonnee.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    q = np.asarray(Image.open(tmp_path / 'plafonnee.png').convert('RGB'))
    assert (q[100:500, 383:417] == p[100:500, 383:417]).all()                               # épargnée par le plafonnement (bord : 3 px)
    r = _mesurer(tmp_path / 'plafonnee.png', '--brute', str(tmp_path / 'brute.png'))
    assert r.returncode == 0, r.stdout
    assert _mesurer(tmp_path / 'plafonnee.png').returncode == 1


def test_le_fondu_ne_touche_pas_le_dessous_d_un_ilot(tmp_path):
    """Le fondu s'éteint dans l'ombre d'un nuage, jamais dans le dessous d'un objet : le dessous lavande-rose et lisse d'un îlot
    (L* 65 à 70, 12 à 19 L* sous le ton du ciel voisin) recevait l'éclaircissement du ciel et le rappel vers la limite, en taches
    blanches nettes (îlots du drapeau et du petit monstre vert, QA Engineer, 2026-11-27). Ici, un ciel trop foncé, un îlot (terre
    orange, dessous lavande puis rose en dégradé lisse jusqu'au ciel) : le dessous reste au pixel à plus de 6 px du ciel, et nulle
    part il ne s'éclaircit de plus de 4 L*."""
    rng = np.random.default_rng(3); H, W = 500, 600
    p = np.clip(np.array([126, 207, 230.]) + rng.normal(0, 1.2, (H, W, 1)), 0, 255)       # ciel 5 L* sous la limite
    terre = np.zeros((H, W), bool); terre[150:230, 150:450] = True
    y, x = np.mgrid[0:H, 0:W]; dessous = ((x - 300) / 150) ** 2 + ((y - 230) / 70) ** 2 <= 1; dessous &= y >= 230
    p[terre] = (225, 140, 80)
    t = np.clip((y - 230) / 70, 0, 1)[..., None]                                          # lavande (L* ~66) vers rose en descendant
    teinte = np.array([170, 160, 200.]) * (1 - t) + np.array([200, 150, 190.]) * t
    p[dessous] = teinte[dessous]
    d = nd.distance_transform_edt(~dessous); bord = (d > 0) & (d <= 16) & (y >= 230)   # dégradé lisse (1 L* par px) du dessous vers le ciel
    k = (d / 16)[..., None]; iy, ix = nd.distance_transform_edt(~dessous, return_distances=False, return_indices=True)
    p = np.where(bord[..., None], p[iy, ix] * (1 - k) + p * k, p)
    p = p.round().astype(np.uint8); Image.fromarray(p).save(tmp_path / 'ilot.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'ilot.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    q = np.asarray(Image.open(tmp_path / 'sortie.png').convert('RGB'))
    assert (q[20:120, 20:580] != p[20:120, 20:580]).any(-1).mean() > 0.9                 # le ciel, lui, s'est éclairci
    loin = dessous & ~nd.binary_dilation(~dessous, iterations=6)
    assert (q[loin] == p[loin]).all(), (np.abs(q.astype(int) - p)[loin].max(-1) > 0).sum()
    dL = _Lim(q) - _Lim(p)
    assert dL[dessous].max() < 4, dL[dessous].max()
    assert r.returncode == 0, r.stdout + r.stderr


def test_le_fondu_s_eteint_dans_le_halo_d_une_feuille(tmp_path):
    """Le halo vert pâle et lisse que le repeint met autour d'une feuille, hors des teintes du « clair » (bleuté à lavande), restait
    foncé contre le ciel éclairci : marche à son bord, 18 marches sur le fond de l'accueil, la plus longue de 800 px (2026-11-27). Il
    continue le ciel en rampe de teinte : l'éclaircissement s'y éteint en douceur (code 0) et la feuille ne bouge pas."""
    rng = np.random.default_rng(4); H, W = 500, 600
    p = np.clip(np.array([126, 207, 230.]) + rng.normal(0, 1.2, (H, W, 1)), 0, 255)       # ciel 5 L* sous la limite
    y, x = np.mgrid[0:H, 0:W]; r = np.hypot(x - 300, y - 250); feuille = r <= 60
    t = np.clip((r - 60) / 50, 0, 1)[..., None]                                               # halo vert pâle, lisse, sur 50 px
    p = np.where((r > 60)[..., None], np.array([175, 220, 150.]) * (1 - t) + p * t, p); p[feuille] = (90, 170, 30)
    p = p.round().astype(np.uint8); Image.fromarray(p).save(tmp_path / 'halo.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'halo.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    q = np.asarray(Image.open(tmp_path / 'sortie.png').convert('RGB'))
    assert (q[feuille] == p[feuille]).all()


def test_le_fondu_part_du_poids_du_ciel_dans_le_bas_bleute_d_un_nuage(tmp_path):
    """Le bas bleuté d'un nuage, 5 à 6 L* sous le ciel, garde sa clarté pendant que sa teinte passe 225° : la moitié côté ciel est du
    ciel (poids 1), l'autre un clair de part 0,5. Le fondu y tombait de moitié d'un pixel au suivant : marche de 72 px au Product
    Engineer (x 1763-1824, y 1468-1477, 2026-11-27). Ici, une bande bleutée sur toute la largeur : code 0."""
    rng = np.random.default_rng(5); H, W = 400, 600
    ciel, bleu_ciel, bleu_nuage, corps = (np.array(c, float) for c in ((130, 222, 252), (150, 186, 254), (166, 179, 253), (238, 232, 252)))
    m = lambda a, b, t: a * (1 - t) + b * t; p = np.empty((H, W, 3))
    for y in range(H):
        p[y] = (ciel if y >= 206 else m(bleu_ciel, ciel, (y - 200) / 6) if y >= 200 else m(bleu_nuage, bleu_ciel, (y - 186) / 14) if y >= 186
                else m(corps, bleu_nuage, (y - 170) / 16) if y >= 170 else corps)
    p = np.clip(p + rng.normal(0, 0.8, (H, W, 1)), 0, 255).round().astype(np.uint8); Image.fromarray(p).save(tmp_path / 'nuage.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'nuage.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_l_eclaircissement_ne_s_arrete_pas_net_sur_un_bord_de_teinte_seul(tmp_path):
    """Le bas lavande d'un nuage, aussi clair que le ciel voisin mais d'une autre teinte (part 0 : ni ciel ni fondu), arrêtait net
    l'éclaircissement du ciel : marche de 56 px sur le fond repeint du Product Engineer (x 61-106, y 2560-2571, sous un nuage à gauche
    de l'arbre, 2026-11-27). Là où la brute est lisse en clarté, l'éclaircissement s'éteint de PENTE L* par pixel au plus (code 0 avec
    --brute) ; le corps du nuage, plus loin, reste au pixel."""
    rng = np.random.default_rng(6); H, W = 400, 600
    nuage, ciel = np.array([204, 188, 254.]), np.array([96, 212, 230.])                   # bas du nuage du Product Engineer, ciel cyan :
    # même L* (79,6 et 79,2), teintes à 48 l'une de l'autre
    t = np.clip((np.arange(H) - 200) / 3, 0, 1)[:, None, None]
    p = np.clip(nuage * (1 - t) + ciel * t + rng.normal(0, 0.8, (H, W, 1)), 0, 255).round().astype(np.uint8)
    Image.fromarray(p).save(tmp_path / 'brute.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'brute.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    q = np.asarray(Image.open(tmp_path / 'sortie.png').convert('RGB'))
    assert (q[300:] != p[300:]).any(-1).mean() > 0.9                                      # le ciel s'est éclairci
    assert (q[:180] == p[:180]).all()                                                     # le corps du nuage, intact
    r = _mesurer(tmp_path / 'sortie.png', '--brute', str(tmp_path / 'brute.png'))
    assert 'marches de l\'éclaircissement : 0' in r.stdout, r.stdout


def _eau_a_reflets(H=1088, W=1920):
    """Un ciel en dégradé (bleu soutenu en haut, turquoise clair en bas), un banc de nuages, puis un grand décor bleu de la teinte du bas
    du ciel parsemé de reflets blancs (l'eau du labyrinthe de la page introuvable, 2026-11-30). Rend (page, eau sans ses reflets)."""
    y = np.arange(H)[:, None, None] / 600.
    p = np.broadcast_to(np.array([58, 185, 240.]) * (1 - y) + np.array([150, 222, 246.]) * y, (H, W, 3)).copy()
    p[600:700] = (245, 245, 252)                                                                   # le banc de nuages
    rng = np.random.default_rng(1); vague = nd.gaussian_filter(rng.normal(0, 1, (H - 700, W)), 1.5)
    p[700:] = np.array([66, 198, 238.]) + 28 * vague[..., None] * [1, 0.45, 0.2]                  # l'eau, H 194°, S 0,72, ridée
    reflets = np.zeros((H, W), bool)                                                                   # (gradient de L* au 90e centile :
    # 0,6, comme l'eau du labyrinthe, 0,62 à 0,75 ; le ciel des douze fonds du 2026-11-30 : 0,13 à 0,23)
    for yy in range(712, H - 8, 28):
        for xx in range(10, W - 8, 28):
            dy, dx = rng.integers(0, 10, 2); reflets[yy + dy:yy + dy + 3, xx + dx:xx + dx + 3] = True
    p[reflets] = (250, 252, 255)
    eau = np.zeros((H, W), bool); eau[700:] = True
    return p.round().astype(np.uint8), eau & ~nd.binary_dilation(reflets, iterations=2)


def test_un_grand_decor_bleu_a_reflets_n_est_pas_du_ciel(tmp_path):
    """L'eau turquoise du labyrinthe de la page introuvable, de la teinte du bas du ciel, était prise pour du ciel par plaques et
    éclaircie : 3 marches (la plus longue de 122 px), 4,55 % de l'image changés hors du ciel (2026-11-30). Ridée et parsemée de
    reflets, elle n'est pas lisse comme le ciel : elle reste au pixel, le ciel se plafonne."""
    p, eau = _eau_a_reflets(); Image.fromarray(p).save(tmp_path / 'page.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / 'sortie.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    q = np.asarray(Image.open(tmp_path / 'sortie.png').convert('RGB'))
    assert (q[eau] == p[eau]).all(), int((q[eau] != p[eau]).any(-1).sum())
    assert (q[20:200] != p[20:200]).any(-1).mean() > 0.9                                            # le ciel s'est éclairci


def test_ciel_de_page_laisse_un_decor_bleu_ride():
    """commun.ciel_de_page (plafonner-ciel.py, etendre) : une grande région de la teinte du bas du ciel, ridée et parsemée de reflets
    (l'eau du labyrinthe de la page introuvable, 2026-11-30), n'est pas le ciel ; le ciel en dégradé, lui, en est."""
    import commun                                                                                  # par chemin : conftest.py
    p, eau = _eau_a_reflets()
    c = commun.ciel_de_page(p.astype(float))[0]
    assert not c[eau].any(), int(c[eau].sum())
    assert c[20:580].mean() > 0.95
