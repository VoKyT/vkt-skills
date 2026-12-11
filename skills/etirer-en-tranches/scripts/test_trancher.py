"""Tests de trancher.py : un kit en trois morceaux coupé en embout gauche, boucle et embout droit, le raccord mesuré et ajusté.
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -q"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
import pytest
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from trancher import ajuster, ecart_couleur, raccord, trancher  # noqa: E402

SCRIPT = ICI / 'trancher.py'
NETTOYER = ICI.parents[1] / 'maquette-par-reference' / 'scripts' / 'nettoyer-alpha.py'
BLANC, NOIR = (250, 250, 252), (10, 10, 10)


def morceau(hauts, bas, h=100, couleur=BLANC, trait=3, frange=False):
    """Un morceau de nuage : plein entre hauts[x] et bas[x] (une valeur par colonne), contour noir de `trait` px en haut et en bas ;
    frange : une rangée grise (bord antialiasé) sous le contour du haut et au-dessus de celui du bas."""
    w = len(hauts); a = np.zeros((h, w, 4), np.uint8)
    for x, (t, b) in enumerate(zip(hauts, bas)):
        a[t:b + 1, x] = (*couleur, 255); a[t:t + trait, x] = (*NOIR, 255); a[b - trait + 1:b + 1, x] = (*NOIR, 255)
        if frange: a[t + trait, x] = a[b - trait, x] = (170, 170, 175, 255)
    return Image.fromarray(a, 'RGBA')


def plat(w, t, b, **k):
    return morceau([t] * w, [b] * w, **k)


def kit(*morceaux, ecart=20, voile=0):
    """Les morceaux côte à côte, séparés par `ecart` colonnes transparentes (alpha `voile` partout ailleurs)."""
    h = max(m.height for m in morceaux); w = sum(m.width for m in morceaux) + ecart * (len(morceaux) + 1)
    toile = np.zeros((h, w, 4), np.uint8); toile[..., 3] = voile; x = ecart
    for m in morceaux:
        p = np.asarray(m); plein = p[..., 3] > 0
        toile[:m.height, x:x + m.width][plein] = p[plein]; x += m.width + ecart
    return Image.fromarray(toile, 'RGBA')


def test_trois_morceaux():
    k = kit(plat(50, 20, 80), plat(100, 25, 75), plat(40, 20, 85))
    g, bo, d = trancher(k)
    assert (g.width, bo.width, d.width) == (50, 100, 40)
    assert g.height == bo.height == d.height == 66          # la même bande : l'union des boîtes, rangées 20 à 85


def test_deux_morceaux_refuse():
    with pytest.raises(ValueError):
        trancher(kit(plat(50, 20, 80), plat(100, 20, 80)))


def test_voile_alpha(tmp_path):
    """Alpha 12 sur toute la toile (entre le seuil 8 et le voile 15 de nettoyer-alpha.py) : un seul morceau avant le nettoyage,
    trois après."""
    k = kit(plat(50, 20, 80), plat(100, 20, 80), plat(40, 20, 80), voile=12)
    with pytest.raises(ValueError):
        trancher(k)
    k.save(tmp_path / 'kit.png')
    r = subprocess.run([sys.executable, str(NETTOYER), str(tmp_path / 'kit.png')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert [m.width for m in trancher(Image.open(tmp_path / 'kit.png'))] == [50, 100, 40]


def test_raccord_juste():
    assert raccord(plat(50, 20, 80), plat(100, 20, 80), plat(40, 20, 80)) == 0


def test_raccord_marche():
    assert raccord(plat(50, 20, 80), plat(100, 20, 80), plat(40, 25, 80)) == 5


def test_ecart_couleur():
    assert ecart_couleur(plat(50, 20, 80), plat(100, 20, 80), plat(40, 20, 80)) == 0
    assert ecart_couleur(plat(50, 20, 80), plat(100, 20, 80, couleur=(200, 200, 250)), plat(40, 20, 80)) > 3


def onde(w, phase=0.0, periode=80, amplitude=6):
    return [round(20 + amplitude * math.sin(2 * math.pi * (x + phase) / periode)) for x in range(w)]


def bout(w, t_bord, b_bord, gauche=True):
    """Un embout arrondi : son bord extérieur bas et étroit, son bord coupé (côté boucle) de t_bord à b_bord."""
    xs = range(w) if gauche else range(w - 1, -1, -1)
    hauts = [round(50 - (50 - t_bord) * math.sqrt(x / (w - 1))) for x in xs]
    bas = [round(55 + (b_bord - 55) * math.sqrt(x / (w - 1))) for x in xs]
    return morceau(hauts, bas)


def test_ajuster_coupe_la_boucle_et_recale_les_embouts():
    h = onde(220); boucle = morceau(h, [100 - t for t in h])                 # le bord droit ne retombe pas sur le gauche
    g, d = bout(60, 30, 70), bout(60, 28, 74, gauche=False)                 # embouts plus bas que la boucle
    assert raccord(*trancher(kit(g, boucle, d))) > 2
    g2, b2, d2 = ajuster(*trancher(kit(g, boucle, d)))
    assert raccord(g2, b2, d2) <= 2 and ecart_couleur(g2, b2, d2) <= 3
    assert b2.width >= 80 and tranche_exacte(b2, np.asarray(boucle))         # coupée dans la boucle, pas fondue
    assert g2.width >= 40 and d2.width >= 40                                 # embouts gardés, rognés côté coupe au plus
    assert tranche_exacte(g2.crop((0, 0, 18, g2.height)), np.asarray(g))     # bout extérieur (30 %) au pixel : ni étiré, ni plié
    assert tranche_exacte(d2.crop((d2.width - 18, 0, d2.width, d2.height)), np.asarray(d))
    for col in [*np.asarray(g2)[:, -12:, 3].T, *np.asarray(d2)[:, :12, 3].T]:   # pliés, pas fondus : contour net près du joint,
        assert ((col > 8) & (col < 247)).sum() <= 4                             # deux pixels de bord par contour au plus


def tranche_exacte(petite, grande):
    """Vrai si petite est, au pixel près, un bloc de colonnes de grande (décalage vertical quelconque)."""
    p = np.asarray(petite); h, w = p.shape[:2]
    return any((grande[y:y + h, x:x + w] == p).all()
               for y in range(grande.shape[0] - h + 1) for x in range(grande.shape[1] - w + 1))


def test_ajuster_rogne_l_embout_plutot_que_le_plier():
    """Un embout dont les dernières colonnes, côté coupe, plongent (un creux du contour) : la coupe recule avant le creux, l'embout
    reste au pixel, sans pli."""
    g = morceau([20] * 52 + [20 + 3 * k for k in range(1, 9)], [80] * 60)
    g2, b2, d2 = ajuster(g, plat(100, 20, 80), plat(40, 20, 80))
    assert raccord(g2, b2, d2) <= 2 and 50 <= g2.width <= 53 and tranche_exacte(g2, np.asarray(g))


def pente(im, xs):
    """Pente moyenne (px par colonne) du contour haut sur les colonnes xs."""
    from trancher import _profil
    hauts = [_profil(im, x)[0] for x in xs]; return (hauts[-1] - hauts[0]) / (len(hauts) - 1)


def test_ajuster_suit_la_pente():
    """Un embout dont la fin descend : la boucle se coupe là où elle descend aussi, sans V au joint (pente gardée à 0,2 px près)."""
    h = onde(240); boucle = morceau(h, [100 - t for t in h])
    g = morceau([20] * 40 + [20 + k // 4 for k in range(1, 25)], [80] * 64)  # fin qui descend d'un px toutes les 4 colonnes
    g2, b2, d2 = ajuster(g, boucle, plat(40, 20, 80))
    avant, apres = pente(g2, range(g2.width - 12, g2.width)), pente(b2, range(0, 12))
    assert abs(avant - apres) <= 0.2, (avant, apres)


def test_plier_suit_la_forme_de_la_boucle():
    """Le pli fait suivre à l'embout, près de sa coupe, le contour même de la boucle (sa pente), pas seulement son niveau : la fin qui
    descend se met à monter comme la boucle, sans V ; le bout extérieur ne bouge pas."""
    from trancher import _plier
    g = morceau([10] * 60 + [10 + k // 5 for k in range(1, 21)], [90] * 80)    # fin qui descend
    cible_haut = 10 + 0.3 * np.arange(80)                                       # distance k à la coupe → haut de la boucle à k colonnes
    g2 = _plier(g, 'droit', cible_haut, np.full(80, 90.0))
    assert abs(pente(g2, range(68, 80)) - (-0.3)) <= 0.15
    assert tranche_exacte(g2.crop((0, 0, 30, g2.height)), np.asarray(g))


def lisse(w, h, haut, bas):
    """Un morceau au contour antialiasé : bord haut et bas au sous-pixel (haut(x), bas(x) en px flottants), alpha en rampe d'un pixel."""
    ys = np.arange(h)[:, None] + 0.5; xs = np.arange(w)
    t, b = np.array([haut(x) for x in xs])[None], np.array([bas(x) for x in xs])[None]
    a = np.clip(np.minimum(ys - t, b - ys) + 0.5, 0, 1) * 255
    rgb = np.where(np.minimum(ys - t, b - ys)[..., None] < 3, NOIR, BLANC)
    return Image.fromarray(np.dstack([rgb, a[..., None]]).astype(np.uint8), 'RGBA')


def test_plier_garde_le_contour_lisse():
    """Un contour antialiasé en pente douce reste lisse une fois plié : pas de dents d'un pixel (contour lu au sous-pixel)."""
    from trancher import _contours, _plier
    g = lisse(80, 100, lambda x: 20 + 0.13 * x, lambda x: 80 - 0.07 * x)
    g2 = _plier(g, 'droit', 15 + 0.2 * np.arange(80), 85 - 0.1 * np.arange(80))
    haut, bas, _ = _contours(g2)
    for v in (haut, bas):
        assert np.abs(np.diff(v[30:], 2)).max() <= 0.35, np.round(np.diff(v[30:], 2), 2)


def degrade(w, violet_des):
    """Un morceau plat (contour 20 à 80) blanc en haut, violet très clair à partir de la rangée violet_des : l'ombre du bas."""
    m = np.asarray(plat(w, 20, 80)).copy(); m[violet_des:78, :, :3] = (215, 200, 245); return Image.fromarray(m, 'RGBA')


def test_ajuster_fond_les_couleurs_interieures():
    """Même contour, mais l'ombre violette commence plus haut dans la boucle : la couture se fond (ΔE aux joints ≤ 2 sur 90 % des
    rangées), le contour noir ne bouge pas."""
    from trancher import _joints, _lab
    g, bo, d = degrade(60, 66), degrade(100, 56), degrade(60, 66)
    g2, b2, d2 = ajuster(g, bo, d)
    for (ia, xa), (ib, xb) in _joints(g2, b2, d2):
        pa, pb = np.asarray(ia)[:, xa, :3], np.asarray(ib)[:, xb, :3]
        assert np.percentile(np.linalg.norm(_lab(pa) - _lab(pb), axis=-1), 90) <= 2
    for im in (g2, b2, d2):
        a = np.asarray(im); assert (a[a[..., :3].max(-1) < 40][:, :3] == NOIR).all()    # contour noir intact


def test_fondu_ne_grise_pas_le_dedans():
    """Le fondu des couleurs prend le dedans de la boucle, jamais la frange grise de son contour, même là où le contour de la boucle
    d'origine passe plus bas que celui de l'embout : sous le contour de l'embout, le dedans reste clair."""
    from trancher import _fondre_couleurs
    boucle = morceau([30] * 40 + [20] * 60, [70] * 40 + [80] * 60, couleur=(215, 200, 245), frange=True)   # avant i = 40 : plus bas
    g = morceau([20] * 64, [80] * 64, frange=True); d = morceau([20] * 40, [80] * 40, frange=True)
    g2, _, _ = _fondre_couleurs(g, boucle.crop((40, 0, 100, 100)), d, boucle, 40)
    a = np.asarray(g2)[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000
    assert a[25:76, -16:].min() >= 190


def test_ajuster_fond_une_couleur_qui_ne_raccorde_pas():
    """Embouts plus étroits que la zone du fondu des couleurs : le dernier recours (colonnes entières) fond encore le joint."""
    g, bo, d = plat(10, 20, 80), plat(100, 20, 80, couleur=(225, 215, 250)), plat(10, 20, 80)
    assert ecart_couleur(g, bo, d) > 3
    assert ecart_couleur(*ajuster(g, bo, d)) <= 3


def test_cli(tmp_path):
    kit(plat(50, 20, 80), plat(100, 20, 80), plat(40, 20, 80)).save(tmp_path / 'bon.png')
    kit(plat(50, 20, 80), plat(100, 20, 80), plat(40, 25, 80)).save(tmp_path / 'marche.png')
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'bon.png'), str(tmp_path / 'sortie')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(r.stdout)['raccord'] == 0
    assert all((tmp_path / 'sortie' / f'{n}.png').exists() for n in ('gauche', 'boucle', 'droite'))
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'marche.png'), str(tmp_path / 's2')], capture_output=True, text=True)
    assert r.returncode == 1 and json.loads(r.stdout)['raccord'] == 5
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'marche.png'), str(tmp_path / 's3'), '--ajuster'],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


# ── Neuf tranches (--grille 3x3) : un kit de neuf morceaux séparés (quatre coins, quatre bords, un centre) en grille 3 × 3 ──

def panneau_synthetique(w, h, rayon=40, trait=4, haut=None, bas=None, marge=0, dedans=None, ombre=0, rebord=None):
    """Un panneau au contour antialiasé (suréchantillonné ×4) : rectangle aux coins arrondis de `rayon` (bord extérieur), trait noir
    de `trait` px vers l'intérieur, dedans blanc ; haut(x) / bas(x) en px : bord du haut / du bas ondulé (le panneau sous haut(x) et
    au-dessus de bas(x)) ; dedans(y) : couleur du dedans à la rangée y (un dégradé) ; ombre : le dedans assombri de `ombre` (RVB)
    près du trait, en fondu sur 30 px (l'ombre douce d'un dessin) ; rebord (largeur, couleur(y)) : un bord coloré sous le trait,
    sa couleur selon la rangée. Posé avec `marge` px transparents autour."""
    from scipy import ndimage
    s = 4; W, H = (w + 2 * marge) * s, (h + 2 * marge) * s
    ys, xs = np.mgrid[0:H, 0:W] / s + 0.5 / s - marge                     # coordonnées du panneau, en px
    r = rayon; cx = np.clip(xs, r, w - r); cy = np.clip(ys, r, h - r)
    m = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h) & ((xs - cx) ** 2 + (ys - cy) ** 2 <= r * r)
    if haut is not None: m &= ys >= np.vectorize(haut)(xs)
    if bas is not None: m &= ys <= np.vectorize(bas)(xs)
    dist = ndimage.distance_transform_edt(np.pad(m, s))[s:-s, s:-s] / s; plein = dist > trait   # le bord de l'image compte comme dehors
    rgb = np.zeros((H, W, 3)); rgb[...] = NOIR
    fond = np.array([dedans(y) for y in ys[:, 0]])[:, None, :] if dedans else np.array(BLANC, float)[None, None]
    fond = np.broadcast_to(fond, rgb.shape) - ombre * np.exp(-np.maximum(dist - trait, 0) / 30)[..., None]
    rgb = np.where(plein[..., None], fond, rgb)
    if rebord:
        largeur, couleur = rebord; bande = plein & (dist <= trait + largeur)
        rgb = np.where(bande[..., None], np.array([couleur(y) for y in ys[:, 0]])[:, None, :], rgb)
    a = m.astype(float)
    rgba = np.dstack([rgb * a[..., None], a]).reshape(H // s, s, W // s, s, 4).mean((1, 3))
    alpha = rgba[..., 3:]; rgb = np.where(alpha > 0, rgba[..., :3] / np.maximum(alpha, 1e-9), 0)
    return Image.fromarray(np.dstack([rgb, alpha * 255]).round().clip(0, 255).astype(np.uint8), 'RGBA')


def kit_3x3(a, b=None, coin=70, ecart=24, retouches=None):
    """Un kit de neuf morceaux en grille 3 × 3 sur fond transparent, `ecart` px entre eux : coins coupés dans le panneau a, bords et
    centre dans b (a par défaut), à `coin` px de chaque côté ; retouches : {nom: (x0, y0, x1, y1)} recoupe un morceau dans a."""
    b = b or a; w, h = a.size; c = coin; xs, ys = [0, c, w - c, w], [0, c, h - c, h]
    noms = [['coin-hg', 'haut', 'coin-hd'], ['gauche', 'centre', 'droite'], ['coin-bg', 'bas', 'coin-bd']]
    m = [[(b if 1 in (r, k) else a).crop((xs[k], ys[r], xs[k + 1], ys[r + 1])) for k in range(3)] for r in range(3)]
    for nom, boite in (retouches or {}).items():
        r, k = next((r, k) for r in range(3) for k in range(3) if noms[r][k] == nom); m[r][k] = a.crop(boite)
    largeurs = [max(m[r][k].width for r in range(3)) for k in range(3)]; hauteurs = [max(p.height for p in m[r]) for r in range(3)]
    toile = Image.new('RGBA', (sum(largeurs) + 4 * ecart, sum(hauteurs) + 4 * ecart), (0, 0, 0, 0)); y = ecart
    for r in range(3):
        x = ecart
        for k in range(3): toile.paste(m[r][k], (x, y)); x += largeurs[k] + ecart
        y += hauteurs[r] + ecart
    return toile


def onde_haut(phase, P=80):
    return lambda x: 6 + 6 * math.sin(2 * math.pi * (x + phase) / P)


def onde_bas(phase, h, P=80):
    return lambda x: h - 7 - 6 * math.sin(2 * math.pi * (x + phase + 23) / P)


def cli_kit(tmp_path, im, *options):
    im.save(tmp_path / 'kit-3x3.png')
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'kit-3x3.png'), str(tmp_path / 'sortie'), '--grille', '3x3', *options],
                       capture_output=True, text=True)
    return r, (json.loads(r.stdout) if r.stdout.strip() else None)


NOMS = ('coin-hg', 'haut', 'coin-hd', 'gauche', 'centre', 'droite', 'coin-bg', 'bas', 'coin-bd')


def test_kit_3x3_neuf_morceaux():
    """Le kit se coupe en neuf morceaux nommés, chacun recadré sur son dessin et bordé de 4 px transparents du côté du dehors, dans
    l'ordre de la grille."""
    from trancher import trancher_kit
    m = trancher_kit(kit_3x3(panneau_synthetique(600, 400)))
    assert tuple(m) == NOMS
    assert m['coin-hg'].size == (74, 74) and m['haut'].size == (460, 74) and m['gauche'].size == (74, 260)
    assert m['centre'].size == (460, 260) and m['coin-bd'].size == (74, 74)
    assert (np.asarray(m['haut'])[:4, :, 3] == 0).all() and (np.asarray(m['coin-hg'])[:, :4, 3] == 0).all()


def test_kit_3x3_code_2(tmp_path):
    """Code 2 sans kit de neuf morceaux : une image vide, un kit de trois morceaux en ligne."""
    r, j = cli_kit(tmp_path, Image.new('RGBA', (300, 200), (0, 0, 0, 0)))
    assert r.returncode == 2 and j and 'erreur' in j, r.stdout + r.stderr
    r, j = cli_kit(tmp_path, kit(plat(50, 20, 80), plat(100, 20, 80), plat(40, 20, 80)))
    assert r.returncode == 2 and j and 'erreur' in j, r.stdout + r.stderr


def test_trois_morceaux_inchange(tmp_path):
    """Sans --grille, le kit en trois morceaux sort comme avant (gauche, boucle, droite)."""
    k = kit(plat(50, 20, 80), plat(100, 20, 80), plat(40, 20, 80)); k.save(tmp_path / 'kit.png')
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / 'kit.png'), str(tmp_path / 's')], capture_output=True, text=True)
    assert r.returncode == 0 and set(json.loads(r.stdout)) == {'raccord', 'ecart_couleur', 'ajuste', 'tranches'}
    assert sorted(f.name for f in (tmp_path / 's').iterdir()) == ['boucle.png', 'droite.png', 'gauche.png']


def test_kit_3x3_raccorde(tmp_path):
    """Coins dessinés à part des bords (bosses du haut et du bas décalées de 37 px sur une période de 80) : brut, les joints coin|bord
    et bord|bord montrent des marches (code 1) ; --ajuster coupe chaque bord sur une période, replie sa fin sur son début, plie les
    coins sur lui, tous leurs traits suivis : tout raccorde (code 0, chaque bord de trait à 0,5 px au plus d'un joint, fin du bord
    à 1 px, ΔE ≤ 3) ; les neuf morceaux sont écrits."""
    a = panneau_synthetique(600, 400, haut=onde_haut(0), bas=onde_bas(0, 400))
    b = panneau_synthetique(600, 400, haut=onde_haut(37), bas=onde_bas(37, 400))
    k = kit_3x3(a, b)
    r, j = cli_kit(tmp_path, k)
    assert r.returncode == 1 and max(j['raccords']['coin|bord'], j['raccords']['bord|bord']) > 2, r.stdout + r.stderr
    r, j = cli_kit(tmp_path, k, '--ajuster')
    assert r.returncode == 0, r.stdout + r.stderr
    from trancher import TRAITS_MAX
    assert j['raccords']['traits'] <= TRAITS_MAX and max(j['raccords']['coin|bord'], j['raccords']['bord|bord']) <= 1, j['raccords']
    assert j['raccords']['ecart'] <= 3, j['raccords']
    for n in ('haut', 'bas'):
        l = j['morceaux'][n][0]; assert min(l % 80, 80 - l % 80) <= 2, (n, l)
    assert all((tmp_path / 'sortie' / f'{n}.png').exists() for n in NOMS)


def test_kit_3x3_coins_egaux(tmp_path):
    """Un coin dessiné plus large que son voisin de colonne : --ajuster égalise les coins par colonne et par rangée (le plus petit
    prolongé de sa colonne ou rangée coupée), pour que les bords répétés s'alignent sur eux."""
    a = panneau_synthetique(600, 400)
    r, j = cli_kit(tmp_path, kit_3x3(a, retouches={'coin-bg': (0, 320, 84, 400)}), '--ajuster')
    assert r.returncode == 0, r.stdout + r.stderr
    m = j['morceaux']
    assert m['coin-hg'][0] == m['coin-bg'][0] and m['coin-hd'][0] == m['coin-bd'][0]
    assert m['coin-hg'][1] == m['coin-hd'][1] and m['coin-bg'][1] == m['coin-bd'][1]
    # chaque bord a l'épaisseur de ses coins : la pose CSS est une grille 3 × 3 franche
    assert m['haut'][1] == m['coin-hg'][1] and m['bas'][1] == m['coin-bg'][1]
    assert m['gauche'][0] == m['coin-hg'][0] and m['droite'][0] == m['coin-hd'][0]


def test_kit_3x3_aplat(tmp_path):
    """Le dedans assombri près du trait (l'ombre douce d'un dessin) : --ajuster le passe à la couleur du centre au-delà de quelques
    pixels du trait, dans chaque morceau ; bord|centre ≤ 1 ; le contour ne bouge pas."""
    a = panneau_synthetique(600, 400, ombre=12)
    k = kit_3x3(a); r, j = cli_kit(tmp_path, k, '--ajuster')
    assert r.returncode == 0 and j['raccords']['bord|centre'] <= 1, r.stdout + r.stderr
    centre = np.asarray(Image.open(tmp_path / 'sortie' / 'centre.png'))[..., :3].reshape(-1, 3)
    assert np.ptp(centre, 0).max() <= 1
    from scipy import ndimage
    for n in ('haut', 'gauche', 'coin-hg'):
        p = np.asarray(Image.open(tmp_path / 'sortie' / f'{n}.png')).astype(int)
        loin = (ndimage.distance_transform_edt(p[..., :3].max(-1) >= 100) > 8) & (p[..., 3] == 255)   # à plus de 8 px du trait
        assert loin.sum() > 1000 and np.abs(p[loin][:, :3] - centre[0]).max() <= 1, n
    # le trait reste : sur le bord du haut, 4 px noirs sous le contour, colonne par colonne
    p = np.asarray(Image.open(tmp_path / 'sortie' / 'haut.png')).astype(int); noir = (p[..., :3].max(-1) < 60) & (p[..., 3] == 255)
    assert np.median(noir.sum(0)) >= 3, np.median(noir.sum(0))


def test_egaliser_coins():
    """Coins de tailles différentes : égalisés par rangée et par colonne, le plus petit prolongé de la ligne de son côté coupé."""
    from trancher import _egaliser_coins
    def coin(w, h): a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; a[:, :, 0] = np.arange(w)[None]; a[:, :, 1] = np.arange(h)[:, None]; return Image.fromarray(a, 'RGBA')
    m = _egaliser_coins({'coin-hg': coin(70, 70), 'coin-hd': coin(70, 80), 'coin-bg': coin(84, 70), 'coin-bd': coin(70, 70)})
    assert m['coin-hg'].size == (84, 80) and m['coin-hd'].size == (70, 80) and m['coin-bg'].size == (84, 70) and m['coin-bd'].size == (70, 70)
    hg = np.asarray(m['coin-hg'])
    assert (hg[70:, :70, 1] == 69).all() and (hg[:, 70:, 0] == 69).all()        # bas et droite : la ligne coupée répétée
    bd = np.asarray(m['coin-bd']); assert bd.shape[:2] == (70, 70)
    m = _egaliser_coins({'coin-hg': coin(70, 70), 'coin-hd': coin(70, 80), 'coin-bg': coin(84, 70), 'coin-bd': coin(70, 70),
                         'haut': coin(300, 60), 'bas': coin(300, 75), 'gauche': coin(90, 200), 'droite': coin(70, 200)})
    assert m['haut'].size == (300, 80) and m['bas'].size == (300, 70) and m['gauche'].size == (84, 200) and m['droite'].size == (70, 200)
    assert (np.asarray(m['haut'])[60:, :, 1] == 59).all()                     # prolongé de sa rangée coupée (le dedans)
    assert (np.asarray(m['bas'])[..., 1] == np.arange(5, 75)[:, None]).all()   # rogné du haut (son côté du dedans)


def test_replier_bande():
    """Un bord dont la fin descend de 2 px (contour et fin du trait) : replié, sa dernière colonne a le profil de sa première (le
    joint répété est exact), en rampe douce ; le début du bord ne bouge pas."""
    from trancher import _profil_kit, _replier_bande
    hauts = [10.0] * 200 + [10 + 2 * k / 40 for k in range(1, 41)]
    b = lisse(240, 80, lambda x: hauts[x], lambda x: 79.5)
    p = np.asarray(b).copy(); p[..., :3] = np.where(p[..., :3] > 128, 250, 10); b = Image.fromarray(p, 'RGBA')   # dedans blanc
    profil = _profil_kit(np.array([250, 250, 250])); t0, f0, _ = profil(b)
    b2 = _replier_bande(b); t2, f2, _ = profil(b2)
    assert abs(t2[-1] - t2[0]) <= 0.25 and abs(f2[-1] - f2[0]) <= 1, (t2[-1], t2[0], f2[-1], f2[0])
    a1, a2 = np.asarray(b)[:, :150], np.asarray(b2)[:, :150]; vu = a1[..., 3] > 0
    assert np.array_equal(a1[..., 3], a2[..., 3]) and np.array_equal(a1[vu], a2[vu])   # le RVB sous l'alpha 0 ne compte pas
    assert np.abs(np.diff(t2[150:])).max() <= 0.2                               # rampe douce, sans marche


KITS_REELS = Path(__file__).parent / 'kits-reels'


@pytest.mark.parametrize('nom', ['mois-openai', 'mois-nb3'])
def test_kit_reel_mois_sans_marche_dents_ni_taches(nom):
    """Les deux kits réels du mois (OpenAI, Nano Banana 3, 2026-12-09) ajustés : aucun trait (contour, trait violet) ne saute à un
    joint, aucun ne dente près d'une coupe, aucune bande claire ne change de clarté par plaque. Le pli dentait les coins de Nano
    Banana 3 et marchait le trait violet d'OpenAI ; le fondu, qui recopiait la boucle rangée par rangée, posait des plaques claires."""
    from trancher import trancher_kit, ajuster_kit, defauts_kit, TRAITS_MAX, DENTS_MAX, TACHES_MAX
    brut = trancher_kit(Image.open(KITS_REELS / f'{nom}.webp'))
    assert defauts_kit(brut)['dents'] <= 0.25                                   # la mesure ne voit pas de dents dans le dessin
    d = defauts_kit(ajuster_kit(brut))
    assert d['traits'] <= TRAITS_MAX and d['dents'] <= DENTS_MAX and d['taches'] <= TACHES_MAX, d


def test_kit_reel_bande_sans_trait_raccorde(tmp_path):
    """Le kit réel du calendrier papier (Codex, kumo, 2026-12-10) : une bande rose en haut, sans trait sombre dessous. La recoupe
    ne lisait que les traits sombres et coupait le coin dans la courbe de la bande : coin|bord 14 px, taches 20,9 (code 1). La fin
    de la bande compte aussi dans la courbe du coin : tout raccorde (code 0)."""
    r, j = cli_kit(tmp_path, Image.open(KITS_REELS / 'calendrier-papier.webp'), '--ajuster')
    assert r.returncode == 0, r.stdout + r.stderr
    assert j['raccords']['coin|bord'] <= 2 and j['raccords']['taches'] <= 1, j['raccords']


def test_kit_reel_contour_ondule_sans_bande():
    """Le kit réel du trieur-feuille (kumo, 2026-12-10) : un contour ondulé, aucune bande sous lui. Sa frange, lue comme une bande
    qui courbait 2 px plus loin que les traits, recoupait le coin 9 px plus loin (112 → 121 px) : aucun coin n'y a de bande."""
    from trancher import trancher_kit, _aplat, _couleur_centre, _courbe_bande, _tourner, COUPES, TRIOS
    m = trancher_kit(Image.open(KITS_REELS / 'trieur-feuille.webp')); couleur = _couleur_centre(m['centre'])
    m = {n: Image.fromarray(_aplat(np.asarray(im).copy(), couleur, COUPES[n]), 'RGBA') for n, im in m.items()}
    for trio, sens in TRIOS:
        assert _courbe_bande(_tourner(m[trio[0]], sens), 'droit', couleur, 3) is None, trio
        assert _courbe_bande(_tourner(m[trio[2]], sens), 'gauche', couleur, 3) is None, trio


def test_kit_3x3_coins_recoupes_a_leur_courbe(tmp_path):
    """Un rectangle arrondi de rayon 40 dessiné en grands carreaux (coins de 200 px, l'arrondi n'en prend que 40) : --ajuster recoupe
    chaque coin à sa courbe plus MARGE_COIN, côté dehors gardé (DEHORS px transparents compris), et chaque bord à la même
    épaisseur ; l'intérieur retiré est de l'aplat. Tout raccorde (code 0). Sans cela, une plaque blanche ne descendait pas sous
    277 px de haut, sa courbe n'en demandant que 120 (2026-12-09)."""
    from trancher import DEHORS, MARGE_COIN
    a = panneau_synthetique(900, 700, rayon=40)
    r, j = cli_kit(tmp_path, kit_3x3(a, coin=200), '--ajuster')
    assert r.returncode == 0, r.stdout + r.stderr
    t = j['morceaux']; plafond = DEHORS + 40 + MARGE_COIN + 2
    for n in ('coin-hg', 'coin-hd', 'coin-bg', 'coin-bd'):
        assert max(t[n]) <= plafond and min(t[n]) >= DEHORS + 40, (n, t[n], plafond)
    assert t['haut'][1] == t['coin-hg'][1] and t['bas'][1] == t['coin-bg'][1]
    assert t['gauche'][0] == t['coin-hg'][0] and t['droite'][0] == t['coin-hd'][0]
    p = np.asarray(Image.open(tmp_path / 'sortie' / 'coin-hg.png')).astype(int)       # l'arrondi entier : contour noir en diagonale
    k = int(DEHORS + 40 * (1 - 1 / math.sqrt(2)))
    assert p[k + 1, k + 1, 3] == 255 and p[k + 1, k + 1, :3].max() < 60, p[k + 1, k + 1]


def test_aplat_garde_le_reflet_du_rebord():
    """Un reflet du rebord de la couleur du centre, enclos par le trait du rebord : l'aplat ne le touche pas (il en faisait un
    rectangle clair dans les coins de Nano Banana 3) ; le dedans, relié au côté intérieur du morceau, passe à la couleur du centre."""
    from trancher import _aplat
    centre = (240, 235, 250); p = np.zeros((40, 120, 4), np.uint8); p[..., 3] = 255
    p[:4, :, :3] = (0, 0, 0); p[4:22, :, :3] = (200, 170, 240); p[6:20, 20:80, :3] = (232, 226, 246)   # reflet à ΔE 4 du centre
    p[22:26, :, :3] = (70, 40, 110); p[26:, :, :3] = (236, 231, 248)
    q = _aplat(p.copy(), np.array(centre, float), 'gdb')
    assert np.array_equal(q[4:22], p[4:22]), 'le rebord et son reflet ne bougent pas'
    assert (q[34:, :, :3] == centre).all(), 'le dedans, loin du trait, est à la couleur du centre'


def assembler_rangee(m, largeur, haut='haut', coins=('coin-hg', 'coin-hd')):
    """La rangée d'un bord posée comme le CSS : ses deux coins fixes, le bord répété en `round` (un nombre entier de tuiles, chacune
    étirée à sa place) entre eux ; RGBA, et la colonne de chaque joint coin|bord (la première du bord, la première du coin droit)."""
    g, b, d = m[coins[0]], m[haut], m[coins[1]]; h = max(g.height, b.height, d.height); libre = largeur - g.width - d.width
    n = max(1, round(libre / b.width)); toile = Image.new('RGBA', (largeur, h))
    for i in range(n):
        a, z = g.width + round(i * libre / n), g.width + round((i + 1) * libre / n)
        toile.alpha_composite(b.resize((z - a, b.height), Image.LANCZOS), (a, 0))
    toile.alpha_composite(g, (0, 0)); toile.alpha_composite(d, (largeur - d.width, 0))
    return np.asarray(toile), (g.width, largeur - d.width)


def rangees_sombres(p, x, sous):
    """Rangées (début, fin) du premier trait sombre (luma < 110, opaque) sous la rangée `sous` dans la colonne x."""
    c = p[:, x].astype(int); s = (c[:, :3] @ np.array([299, 587, 114]) // 1000 < 110) & (c[:, 3] > 200); s[:sous] = False
    y = np.flatnonzero(s); y0 = int(y[0]); y1 = y0
    while y1 + 1 < len(s) and s[y1 + 1]: y1 += 1
    return y0, y1


def premiere_opaque(im, rangees, f=np.median):
    """Première colonne opaque (alpha ≥ 128), médiane (ou `f`) sur les rangées données."""
    a = np.asarray(im)[rangees, :, 3] >= 128; return float(f(a.argmax(1)[a.any(1)]))


def test_kit_reel_bande_debordante(tmp_path):
    """Le kit réel de la face de l'éphéméride (Codex, kumo, 2026-12-11) : une barre rose en haut, plus large que la carte de 33 px
    de chaque côté, et un trait sombre sous elle. La barre (luma 148) ne comptait pas comme une colonne pleine : le bord du haut ne se
    coupait ni ne se pliait, le trait sous la barre descendait d'1 px au joint ; les bords gauche et droit pliaient le coin sur eux et
    le débord se perdait. Ajusté : code 0, le débord gardé (bords et coins du bas décalés d'autant côté dehors), le trait sous la barre
    au même niveau des deux côtés de chaque joint coin|bord de la rangée posée comme le CSS, la barre sans couture de couleur."""
    from trancher import trancher_kit, _traits, TRAITS_MAX
    brut = trancher_kit(Image.open(KITS_REELS / 'ephemeride.webp')); hb = brut['coin-hg'].height
    debord = premiere_opaque(brut['coin-hg'], slice(hb - 16, hb)) - premiere_opaque(brut['coin-hg'], slice(0, hb), np.min)
    assert debord >= 30, debord
    r, j = cli_kit(tmp_path, Image.open(KITS_REELS / 'ephemeride.webp'), '--ajuster')
    assert r.returncode == 0, r.stdout + r.stderr
    from trancher import COUTURE_MAX
    assert j['raccords']['ecart'] <= COUTURE_MAX, j['raccords']           # la barre (luma 148) fondue aussi : ΔE 1,07, une couture au zoom ×3
    m = {n: Image.open(tmp_path / 'sortie' / f'{n}.png').convert('RGBA') for n in NOMS}
    for coin, bord, bas, miroir in (('coin-hg', 'gauche', 'coin-bg', False), ('coin-hd', 'droite', 'coin-bd', True)):
        c, e, k = (m[n].transpose(Image.Transpose.FLIP_LEFT_RIGHT) if miroir else m[n] for n in (coin, bord, bas))
        carte = premiere_opaque(c, slice(c.height - 16, c.height)); barre = premiere_opaque(c, slice(0, c.height), np.min)
        assert abs((carte - barre) - debord) <= 2, (coin, carte - barre, debord)              # le débord gardé
        assert abs(premiere_opaque(e, slice(0, e.height)) - carte) <= 1, (bord, premiere_opaque(e, slice(0, e.height)), carte)
        assert abs(premiere_opaque(k, slice(0, 16)) - carte) <= 1, (bas, premiere_opaque(k, slice(0, 16)), carte)
    for largeur in (900, 1100, 1337):
        p, joints = assembler_rangee(m, largeur); t = _traits(p)
        assert t.shape[0] == 4, t.shape                                          # contour (2 bords), trait sous la barre (2 bords)
        for x in joints:
            assert np.abs(t[2:, x - 1] - t[2:, x]).max() <= TRAITS_MAX, (largeur, x, t[2:, x - 2:x + 2])
            assert rangees_sombres(p, x - 1, int(t[1, x]) + 4) == rangees_sombres(p, x, int(t[1, x]) + 4), (largeur, x)


def test_kit_reel_bande_debordante_nb3_garde_son_trait():
    """Le kit Nano Banana 3 de la même face (débord de 21 px) : ajusté, la rangée du haut se recoupait à 106 px, dans la barre (le
    coin plié de 21 px sur le bord gauche) ; le trait sous la barre et le dedans disparaissaient. Il reste, sous la barre, sur toute
    la rangée du haut."""
    from trancher import trancher_kit, ajuster_kit, _traits, APLAT
    m = ajuster_kit(trancher_kit(Image.open(KITS_REELS / 'ephemeride-nb3.webp')))
    for n in ('coin-hg', 'haut', 'coin-hd'):
        t = _traits(np.asarray(m[n])); x = slice(m[n].width // 2, m[n].width) if n == 'coin-hg' else slice(0, m[n].width // 2) if n == 'coin-hd' else slice(None)
        assert t.shape[0] == 4 and np.isnan(t[:, x]).mean() < 0.05, (n, t.shape)
        assert m[n].height >= np.nanmax(t[3]) + APLAT[1], (n, m[n].height, np.nanmax(t[3]))
