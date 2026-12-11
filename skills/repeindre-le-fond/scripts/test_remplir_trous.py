"""Tests de remplir-trous.py, l'appel à l'API remplacé par un double : aucun appel réel.
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_remplir_trous.py"""
import base64, importlib.util, io, json, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
import commun

ICI = os.path.dirname(os.path.abspath(__file__))
LIMITES = dict(bord=3840, forme=3, pixels=(655_360, 8_294_400))   # gpt-image-2.6-sunburst, skill maquette-par-reference


def _module():
    spec = importlib.util.spec_from_file_location('remplir_trous', os.path.join(ICI, 'remplir-trous.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def _couleur(k):
    return (37 * k % 256, 255 - 41 * k % 256, 90 + 13 * k % 100)


class Double:
    """À la place de commun.appel_images : note chaque appel (champs, fichiers, image et masque envoyés, lus pendant l'appel) et rend
    une retouche unie, d'une couleur par appel, à la taille demandée ; ou, avec rendu, l'image que rendu(l, h) donne."""
    def __init__(self, rendu=None): self.appels, self.rendu = [], rendu

    def __call__(self, point, champs, fichiers, verification=None):
        assert verification and verification['genre'] == 'trous', verification   # le vérificateur reçoit chaque appel
        envoi = {nom: np.asarray(Image.open(f)) for nom, f in fichiers}
        self.appels.append(dict(point=point, champs=dict(champs), fichiers=list(fichiers), envoi=envoi))
        l, h = map(int, champs['size'].split('x')); b = io.BytesIO()
        (self.rendu(l, h) if self.rendu else Image.new('RGB', (l, h), _couleur(len(self.appels)))).save(b, 'PNG')
        return {'data': [{'b64_json': base64.b64encode(b.getvalue()).decode()}], 'usage': {'output_tokens': 1000 + len(self.appels)}}


def _page(h, l):
    y, x = np.mgrid[0:h, 0:l]
    return np.stack([y % 251, x % 241, (x + 2 * y) % 239], -1).astype(np.uint8)


def _trous(h, l, boites):
    t = np.full((h, l, 4), 255, np.uint8)
    for x0, y0, x1, y1 in boites: t[y0:y1, x0:x1, 3] = 0
    return t


def _ecrire(tmp_path, page, trous):
    Image.fromarray(page).save(tmp_path / 'page.png'); Image.fromarray(trous).save(tmp_path / 'trous.png')
    return str(tmp_path / 'page.png'), str(tmp_path / 'trous.png'), str(tmp_path / 'sortie')


def _prerempli(page, trous, rt):
    """L'image que l'API doit recevoir : la page, ses trous remplis de la couleur limite du ciel."""
    e = page.copy(); e[trous[..., 3] < 128] = rt.PREREMPLI; return e


def test_une_page_qui_tient_en_un_appel_part_preremplie(tmp_path, monkeypatch):
    """Un appel, la page envoyée trous remplis de #a2e0f5 (laissés tels quels, une page à grands trous revenait en noir), le prompt sans
    couleur écrite ; la page reste au pixel hors des trous et de leur fondu."""
    rt = _module(); double = Double(); monkeypatch.setattr(rt.commun, 'appel_images', double)
    page, trous = _page(1088, 1920), _trous(1088, 1920, [(100, 200, 400, 600), (1500, 900, 1800, 1088)])
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s])
    assert len(double.appels) == 1
    a = double.appels[0]
    assert a['point'] == 'edits' and [n for n, _ in a['fichiers']] == ['image[]', 'mask'] and a['fichiers'][1][1] == t
    assert (a['envoi']['image[]'][..., :3] == _prerempli(page, trous, rt)).all() and (a['envoi']['mask'] == trous).all()
    assert a['champs'] == dict(model='gpt-image-2.6-sunburst', prompt=rt.PROMPT, size='1920x1088', quality=commun.EFFORT,
                               complexity=commun.COMPLEXITE, n='1')
    assert '#' not in rt.PROMPT and 'only sky and clouds' in rt.PROMPT   # l'API suit l'hexadécimal plus que l'image : ciel pâli
    retouche = np.asarray(Image.new('RGB', (1920, 1088), _couleur(1)))
    assert (np.asarray(Image.open(os.path.join(s, 'retouche.png'))) == retouche).all()
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))); loin = nd.distance_transform_edt(trous[..., 3] >= 128) > 12 + rt.ETENDRE
    assert (fond[loin] == page[loin]).all()
    job = json.load(open(os.path.join(s, 'job.json')))
    assert job == dict(usage={'output_tokens': 1001}, taille='1920x1088', prompt=rt.PROMPT)


def test_une_page_haute_se_repeint_par_tranches(tmp_path, monkeypatch):
    rt = _module(); double = Double(); monkeypatch.setattr(rt.commun, 'appel_images', double)
    H, L = 6000, 1920
    boites = [(100, 300, 500, 700), (1600, 2000, 1900, 2100),
              (600, 3700, 1000, 3980),                         # à cheval sur 3 840 : une coupe à la limite d'une première tranche le trancherait
              (1300, 3790, 1500, 3835), (1300, 3860, 1500, 3900),   # de part et d'autre de cette coupe possible
              (1100, 2300, 1500, 3650),                        # haut, au milieu : ni [0, 3840) ni [2160, 6000) ne lui laissent son contexte
              (200, 5500, 900, 5990)]
    page, trous = _page(H, L), _trous(H, L, boites)
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s])
    assert rt.CONTEXTE >= 128
    job = json.load(open(os.path.join(s, 'job.json'))); tr = job['tranches']
    assert len(double.appels) == len(tr) >= 2
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))); mosaique = np.asarray(Image.open(os.path.join(s, 'retouche.png')))
    m = trous[..., 3] < 128; par = np.zeros((H, L), int)       # la tranche qui repeint chaque trou (sa couleur dans la mosaïque)
    for x0, y0, x1, y1 in boites: par[y0:y1, x0:x1] = [j for j, a in enumerate(double.appels, 1) if (mosaique[y0, x0] == _couleur(j)).all()][0]
    prerempli = _prerempli(page, trous, rt); vus = 0
    for j, (a, x) in enumerate(zip(double.appels, tr), 1):     # chaque tranche dans les limites de l'API, faite de la page et du masque
        l, h = map(int, a['champs']['size'].split('x'))
        assert (l, h) == (L, x['hauteur']) and l % 16 == 0 and h % 16 == 0 and max(l, h) <= LIMITES['bord']
        assert max(l, h) <= LIMITES['forme'] * min(l, h) and LIMITES['pixels'][0] <= l * h <= LIMITES['pixels'][1]
        assert a['champs']['prompt'] == rt.PROMPT and a['point'] == 'edits'
        b = slice(x['y0'], x['y0'] + h); vu, masque = a['envoi']['image[]'][..., :3], a['envoi']['mask'][..., 3] < 128
        assert (vu[~m[b]] == page[b][~m[b]]).all() and not masque[~m[b]].any()     # hors des trous : la page, gardée
        a_faire = m[b] & (par[b] >= j); fait = m[b] & (par[b] < j)                # trous de cette tranche ou des suivantes :
        assert (vu[a_faire] == prerempli[b][a_faire]).all() and masque[a_faire].all()   # préremplis et masqués ; trous déjà repeints
        assert not masque[fait].any() and not (vu[fait] == rt.PREREMPLI).all(-1).any()  # par une tranche d'avant : sa retouche, gardée
        vus += int(fait.sum())
    assert vus > 0                                             # des tranches se recouvrent : une au moins voit une retouche d'avant
    loin = nd.distance_transform_edt(~m) > 12 + rt.ETENDRE
    assert (fond[loin] == page[loin]).all()                    # hors des trous, de leur fondu et de la portée où la retouche déborde
    # sur le fond (etendre ; un élément gardé reste au pixel : test du nuage à cheval) : la page au pixel
    retouche = page.copy()
    for x0, y0, x1, y1 in boites:                              # chaque trou repeint en entier par une seule tranche, qui le contient avec du contexte
        k = [j for j, a in enumerate(double.appels, 1) if (mosaique[y0:y1, x0:x1] == _couleur(j)).all()]
        assert len(k) == 1, f'trou {(x0, y0, x1, y1)} : repeint par {len(k)} tranches'
        x = tr[k[0] - 1]
        assert x['y0'] <= max(0, y0 - rt.CONTEXTE) and min(H, y1 + rt.CONTEXTE) <= x['y0'] + x['hauteur']
        b = np.zeros((H, L), bool); b[y0:y1, x0:x1] = True
        retouche[nd.distance_transform_edt(~b) <= rt.FONDU] = _couleur(k[0])
    assert (mosaique == retouche).all()                        # chaque tranche ne pose que ses groupes, avec leur fondu


def test_un_trou_plus_haut_qu_une_tranche_se_repeint_en_morceaux_raccordes(tmp_path, monkeypatch):
    """Un trou plus haut qu'une tranche (4 825 px au Product Engineer : refusé, repeint en 6 appels sur des masques taillés à la main,
    2026-11-27) se coupe en morceaux, un par tranche, de haut en bas. Chaque tranche voit ce que les précédentes ont repeint (image) et
    ne repeint que le reste (masque) ; chaque morceau se raccorde en ton à la page et au morceau d'au-dessus : l'API dérive de +12 au
    premier appel et de −12 au second, le fond n'a pas de couture."""
    H, L = 6000, 1920; rt = _module()
    ligne = np.stack([np.full(L, 150), 210 + 30 * np.arange(L) / L, np.full(L, 245)], -1)   # un ciel en dégradé de gauche à droite
    page = np.repeat(ligne[None], H, 0).round().astype(np.uint8)
    trous = _trous(H, L, [(600, 1000, 1000, 4900)]); m = trous[..., 3] < 128
    appels = []
    def double(point, champs, fichiers, verification=None):                                             # l'API continue le ciel, avec une dérive de ton
        envoi = {nom: np.asarray(Image.open(f)) for nom, f in fichiers}; appels.append(envoi)
        img = envoi['image[]'][..., :3].astype(int); trou = envoi['mask'][..., 3] < 128
        img[trou] = np.broadcast_to(ligne[None].round(), img.shape)[trou]
        img = np.clip(img + (12 if len(appels) == 1 else -12), 0, 255).astype(np.uint8)
        b = io.BytesIO(); Image.fromarray(img).save(b, 'PNG')
        return {'data': [{'b64_json': base64.b64encode(b.getvalue()).decode()}], 'usage': {'output_tokens': 1000}}
    monkeypatch.setattr(rt.commun, 'appel_images', double)
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s])
    tr = json.load(open(os.path.join(s, 'job.json')))['tranches']
    assert len(appels) == len(tr) == 2
    y0 = tr[1]['y0']; masque2 = appels[1]['mask'][..., 3] < 128; vu2 = appels[1]['image[]'][..., :3]
    haut = ~masque2 & m[y0:y0 + masque2.shape[0]]                                    # le morceau du haut, déjà repeint
    assert haut.any() and masque2.any()                                               # vu par la seconde tranche, qui ne repeint que le bas
    assert not (vu2[haut] == rt.PREREMPLI).all(-1).all()                             # et voit sa retouche, pas le préremplissage
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))).astype(int)
    assert np.abs(fond - page)[m].max() <= 3, np.abs(fond - page)[m].max()          # raccordé à la page partout dans le trou
    assert np.abs(np.diff(fond[1000:4900, 600:1000], axis=0)).max() <= 3              # sans couture entre les morceaux
    loin = nd.distance_transform_edt(~m) > 12 + rt.ETENDRE
    assert (fond[loin] == page[loin]).all()


def _ciel(h, l, decale=0):
    """Un ciel lisse en dégradé (turquoise vers bleu clair), décalé de « decale » niveaux : la dérive de ton d'un appel."""
    y, x = np.mgrid[0:h, 0:l]
    c = np.stack([120 + 30 * y / h, 205 + 15 * x / l, 230 + 10 * y / h], -1) + decale
    return np.clip(c, 0, 255).round().astype(np.uint8)


def test_la_retouche_se_raccorde_en_ton_a_la_page(tmp_path, monkeypatch):
    """L'API rend le ciel 9 niveaux plus clair que la page (dérive de ton, variable d'un appel à l'autre) : le fondu de 3 px la laissait
    en couture au bord des trous (Projets, ΔE 3,8 à 5,0, 2026-11-27). Raccordée, la retouche reprend le ton de la page dans les trous."""
    rt = _module(); double = Double(lambda l, h: Image.fromarray(_ciel(h, l, 9))); monkeypatch.setattr(rt.commun, 'appel_images', double)
    page, trous = _ciel(1088, 1920), _trous(1088, 1920, [(300, 200, 900, 700), (1200, 500, 1700, 1000)])
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s])
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))).astype(int); m = trous[..., 3] < 128
    assert np.abs(fond - page)[m].max() <= 2, np.abs(fond - page)[m].max()
    assert (fond[~nd.binary_dilation(m, iterations=12)] == page[~nd.binary_dilation(m, iterations=12)]).all()


def test_une_retouche_noire_s_arrete_sans_fond(tmp_path, monkeypatch):
    """Une retouche transparente (donc noire) dans les trous ne compose pas de fond : code 1, job.json garde les jetons (« Votre
    logiciel sur mesure », premier appel : 96 % des trous transparents ; Recrutez, du noir, 2026-11-27)."""
    rt = _module(); monkeypatch.setattr(rt.commun, 'appel_images', Double(lambda l, h: Image.new('RGBA', (l, h), (0, 0, 0, 0))))
    page, trous = _ciel(1088, 1920), _trous(1088, 1920, [(300, 200, 900, 700)])
    p, t, s = _ecrire(tmp_path, page, trous)
    try:
        rt.main([p, t, s]); raise AssertionError("aurait dû s'arrêter")
    except SystemExit as e:
        assert 'noirs ou transparents' in str(e)
    assert not os.path.exists(os.path.join(s, 'fond.png')) and os.path.exists(os.path.join(s, 'job.json'))


def test_entiere_garde_l_image_de_l_api(tmp_path, monkeypatch):
    """--entiere : le fond est l'image entière de l'API (page à très grands trous où un bout de nuage resté entre deux trous se voit)."""
    rt = _module(); monkeypatch.setattr(rt.commun, 'appel_images', Double(lambda l, h: Image.fromarray(_ciel(h, l, 9))))
    page, trous = _ciel(1088, 1920), _trous(1088, 1920, [(300, 200, 900, 700)])
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s, '--entiere'])
    assert (np.asarray(Image.open(os.path.join(s, 'fond.png'))) == _ciel(1088, 1920, 9)).all()


def test_un_nuage_peint_a_cheval_sur_le_bord_d_un_trou_n_est_pas_coupe(tmp_path, monkeypatch):
    """L'API peint un nuage à cheval sur le bord gauche d'un trou : collé dans le trou seul, il s'arrêtait droit contre le ciel de la
    page (Recrutez, gauche de la carte Product Engineer, 2026-11-27). La forme vient de la retouche jusqu'à ce qu'elle rejoigne la page :
    le nuage continue hors du trou, sur le ciel de la page ; un élément gardé à côté reste au pixel, et le ciel loin du nuage aussi."""
    H, L = 1088, 1920
    y, x = np.mgrid[0:H, 0:L]; nuage = ((x - 600) / 160.) ** 2 + ((y - 500) / 70.) ** 2 <= 1           # à cheval sur x = 600
    def rendu(l, h):
        c = _ciel(h, l).copy(); c[nuage[:h, :l]] = (240, 236, 252); return Image.fromarray(c)
    rt = _module(); monkeypatch.setattr(rt.commun, 'appel_images', Double(rendu))
    page = _ciel(H, L); page[300:360, 300:360] = (230, 90, 40)                                           # un élément gardé
    trous = _trous(H, L, [(600, 350, 1100, 700)])
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s])
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))).astype(int)
    assert (fond[480:520, 470:560] >= 225).all(-1).mean() > 0.95                 # le nuage hors du trou, d'un tenant avec lui
    assert (fond[300:360, 300:360] == page[300:360, 300:360]).all()             # l'élément gardé au pixel
    assert (fond[900:1000, 100:300] == page[900:1000, 100:300]).all()           # le ciel loin du nuage au pixel


def _carte(h, l, decale=0):
    """Un ciel (_ciel) et une carte claire lisse posée dessus (x 400 à 1500, y 400 à 700, coins de 60 px), en dégradé lavande, bordée d'un
    liseré blanc de 6 px puis d'une ombre lavande de 4 px ; decale descend la carte de « decale » px (l'API redessine son bord). Rend
    (image, intérieur de la carte)."""
    c = _ciel(h, l).astype(float); y, x = np.mgrid[0:h, 0:l]
    def rond(x0, y0, x1, y1, r):
        cx, cy = np.clip(x, x0 + r, x1 - r), np.clip(y, y0 + r, y1 - r); return np.hypot(x - cx, y - cy) <= r
    y0, y1 = 400 + decale, 700 + decale
    c[rond(386, y0 - 14, 1514, y1 + 14, 74)] = (205, 196, 236)                                                   # ombre
    c[rond(390, y0 - 10, 1510, y1 + 10, 70)] = (252, 252, 255)                                                    # liseré
    dedans = rond(400, y0, 1500, y1, 60)
    c[dedans] = np.stack([236 - 8 * (y - y0) / 300, 232 - 6 * (y - y0) / 300, 252 - 0 * y], -1)[dedans]          # dégradé lisse
    return c.round().astype(np.uint8), dedans


def _harmonique_exacte(img, x0, y0, x1, y1):
    """La solution exacte de Laplace dans la boîte, égale à img sur son pourtour (transformée en sinus)."""
    from scipy.fft import dstn, idstn
    f = img.astype(float); h, w = y1 - y0, x1 - x0; b = np.zeros((h, w, 3))
    b[0] += f[y0 - 1, x0:x1]; b[-1] += f[y1, x0:x1]; b[:, 0] += f[y0:y1, x0 - 1]; b[:, -1] += f[y0:y1, x1]
    j, k = np.arange(1, h + 1)[:, None], np.arange(1, w + 1)[None, :]; lam = 4 - 2 * np.cos(np.pi * j / (h + 1)) - 2 * np.cos(np.pi * k / (w + 1))
    return np.stack([idstn(dstn(b[..., c], type=1) / lam, type=1) for c in range(3)], -1)


def test_harmonique_vaut_le_laplace_exact():
    """Le remplissage par calcul d'une surface : la solution de Laplace, égale à l'image autour (à moins d'un niveau, l'arrondi 8 bits),
    sur un pourtour bruité, dans une boîte longue (rangée d'une carte) et dans une grande (formulaire)."""
    rt = _module(); rng = np.random.default_rng(0)
    for (y0, y1, x0, x1) in ((40, 340, 60, 1700), (30, 1230, 40, 1040)):
        img = nd.gaussian_filter(rng.random((y1 + 40, x1 + 50, 3)) * 255, (8, 8, 0)) * 3
        s = np.zeros(img.shape[:2], bool); s[y0:y1, x0:x1] = True
        out = rt.harmonique(img, s)
        assert np.abs(out[y0:y1, x0:x1] - _harmonique_exacte(img, x0, y0, x1, y1)).max() < 1
        assert (out[~s] == img[~s]).all()


def _surfaces(h, l, boites):
    return _trous(h, l, boites)


def test_une_surface_se_repeint_par_calcul_sans_l_api(tmp_path, monkeypatch):
    """Une boîte posée sur une carte claire (titre et lignes grises peints) se repeint par calcul, depuis la carte qui l'entoure, sans
    appel : l'API y peignait du ciel, des plaques roses ou des marches (Confidentialité, Nous contacter, FAQ, 2026-11-30). La carte
    revient lisse et vide, le reste de la page au pixel."""
    rt = _module(); double = Double(); monkeypatch.setattr(rt.commun, 'appel_images', double)
    H, L = 1088, 1920; page, dedans = _carte(H, L); vide = page.copy()
    page[480:620, 480:1400] = (60, 70, 120)                                   # le texte peint de la carte
    boite = (470, 470, 1410, 630); trous = _trous(H, L, [boite])
    p, t, s = _ecrire(tmp_path, page, trous); Image.fromarray(_surfaces(H, L, [boite])).save(tmp_path / 'surfaces.png')
    rt.main([p, t, s, '--surfaces', str(tmp_path / 'surfaces.png')])
    assert double.appels == []                                               # aucun appel : tous les trous sont des surfaces
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))).astype(int)
    x0, y0, x1, y1 = boite
    assert np.abs(fond[y0:y1, x0:x1] - vide[y0:y1, x0:x1]).max() <= 2       # la carte lisse, sans le texte
    hors = np.ones((H, L), bool); hors[y0:y1, x0:x1] = False
    assert (fond[hors] == page[hors]).all()


def test_une_surface_ne_part_pas_a_l_api_avec_un_trou_de_ciel(tmp_path, monkeypatch):
    """Un trou de ciel et une surface : un appel, dont le masque ne porte que le trou de ciel ; la surface se repeint par calcul."""
    rt = _module(); double = Double(lambda l, h: Image.fromarray(_ciel(h, l))); monkeypatch.setattr(rt.commun, 'appel_images', double)
    H, L = 1088, 1920; page, dedans = _carte(H, L); vide = page.copy(); page[480:620, 480:1400] = (60, 70, 120)
    boite, ciel = (470, 470, 1410, 630), (100, 850, 500, 1050)
    trous = _trous(H, L, [boite, ciel]); p, t, s = _ecrire(tmp_path, page, trous)
    Image.fromarray(_surfaces(H, L, [boite])).save(tmp_path / 'surfaces.png')
    rt.main([p, t, s, '--surfaces', str(tmp_path / 'surfaces.png')])
    assert len(double.appels) == 1
    envoye = double.appels[0]['envoi']['mask'][..., 3] < 128
    assert (envoye == (_trous(H, L, [ciel])[..., 3] < 128)).all()
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png'))).astype(int); x0, y0, x1, y1 = boite
    assert np.abs(fond[y0:y1, x0:x1] - vide[y0:y1, x0:x1]).max() <= 2


def test_etendre_ne_touche_pas_la_matiere_d_un_panneau(tmp_path, monkeypatch):
    """Un trou de ciel collé au-dessus d'une carte qui porte une surface ; l'API redessine la carte 6 px plus bas (son bord bouge) :
    etendre prenait ce bord hors du trou, la carte de la page y était remplacée (Confidentialité : 232 730 px, bord bas des cartes
    déplacé de 4 à 6 px, 2026-11-30). La matière du panneau (intérieur, liseré, ombre) reste au pixel hors des trous."""
    H, L = 1088, 1920
    rt = _module(); monkeypatch.setattr(rt.commun, 'appel_images', Double(lambda l, h: Image.fromarray(_carte(h, l, 6)[0])))
    page, dedans = _carte(H, L); page[480:620, 480:1400] = (60, 70, 120)
    boite, ciel = (470, 470, 1410, 630), (500, 200, 1400, 384)               # le trou de ciel s'arrête 2 px au-dessus de l'ombre
    trous = _trous(H, L, [boite, ciel]); p, t, s = _ecrire(tmp_path, page, trous)
    Image.fromarray(_surfaces(H, L, [boite])).save(tmp_path / 'surfaces.png')
    rt.main([p, t, s, '--surfaces', str(tmp_path / 'surfaces.png')])
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png')))
    carte = np.zeros((H, L), bool); carte[386:715, 386:1515] = True                                            # ombre comprise
    garde = carte & ~nd.binary_dilation(_trous(H, L, [boite, ciel])[..., 3] < 128, iterations=rt.FONDU)       # hors des trous et du fondu
    assert (fond[garde] == page[garde]).all(), int((fond[garde] != page[garde]).any(-1).sum())


def test_etendre_ne_remplace_pas_un_decor_bleu_clair(tmp_path, monkeypatch):
    """Un décor bleu clair gardé au fond (la porte d'un coffre), collé à un trou : l'API le redessine ; etendre le prenait pour du ciel
    et en remplaçait un pan (Confidentialité, porte du coffre, 2026-11-30). Il n'est pas le ciel de la page (sa teinte) : au pixel."""
    H, L = 1088, 1920
    page = _ciel(H, L); page[400:800, 900:1200] = (118, 150, 235)                                     # la porte, H 224°, S 0,5 (médiane
    # mesurée sur celle du coffre : 0,50, contre 0,38 pour le ciel de la page)
    def rendu(l, h):
        c = _ciel(h, l).copy(); c[400:800, 900:1200] = (118, 150, 235)                               # l'API la redessine, rayée
        r = c.astype(int); r[400:800, 900:1200] += ((np.arange(400) // 20 % 2) * 2 - 1)[:, None, None] * np.array([30, 26, 8])
        return Image.fromarray(r.clip(0, 255).astype(np.uint8))
    rt = _module(); monkeypatch.setattr(rt.commun, 'appel_images', Double(rendu))
    trous = _trous(H, L, [(600, 450, 900, 750)])                                                     # le trou la touche
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s])
    fond = np.asarray(Image.open(os.path.join(s, 'fond.png')))
    porte = np.zeros((H, L), bool); porte[400:800, 900 + rt.FONDU:1200] = True                          # hors du fondu de 3 px
    assert (fond[porte] == page[porte]).all(), int((fond[porte] != page[porte]).any(-1).sum())


def test_contours_noirs_du_dessin_ne_sont_pas_une_retouche_noire():
    """Les contours noirs du style kawaii (nuages cernés de 3 px) ne font pas échouer le repeint : seule une plage noire épaisse ou
    transparente compte (kumo, calendrier, 2026-12-07 : 2,7 et 3,9 % de « noir », rien que des contours)."""
    R = _module()
    m = np.ones((200, 200), bool); t = np.full((200, 200, 3), (162, 224, 245), np.uint8)
    for y in range(10, 200, 25): t[y:y + 3] = 0                                   # 12 % de traits de 3 px
    assert R.noire(Image.fromarray(t), m) < R.NOIR
    t[50:90, 50:90] = 0                                                          # une plage noire de 40 px : l'appel a échoué
    assert R.noire(Image.fromarray(t), m) > R.NOIR
    a = np.dstack([np.full((200, 200, 3), 200, np.uint8), np.full((200, 200), 255, np.uint8)]); a[0:4, :, 3] = 0
    assert R.noire(Image.fromarray(a, 'RGBA'), m) > R.NOIR                        # le transparent compte toujours, même mince


def test_aide_et_arguments_manquants():
    """--help affiche l'aide (code 0) ; sans ses trois arguments, le script dit son usage (code 2) au lieu d'un ValueError (relevé au
    découpage du skill, 2026-12-08)."""
    import subprocess, sys
    script = os.path.join(ICI, 'remplir-trous.py')
    r = subprocess.run([sys.executable, script, '--help'], capture_output=True, text=True)
    assert r.returncode == 0 and 'Usage : remplir-trous.py' in r.stdout, r.stdout + r.stderr
    r = subprocess.run([sys.executable, script, 'page.png'], capture_output=True, text=True)
    assert r.returncode == 2 and 'Usage : remplir-trous.py' in r.stderr and 'Traceback' not in r.stderr, r.stderr


def test_effort_choisi_pour_comparer(tmp_path, monkeypatch):
    """--effort : le fond d'une même page repeint dans les cinq efforts, pour les comparer (Voky, 2026-12-08, « 2b ») ; commun.EFFORT sans."""
    rt = _module(); double = Double(); monkeypatch.setattr(rt.commun, 'appel_images', double)
    page, trous = _page(1088, 1920), _trous(1088, 1920, [(100, 200, 400, 600)])
    p, t, s = _ecrire(tmp_path, page, trous)
    rt.main([p, t, s, '--effort', 'xhigh'])
    assert double.appels[0]['champs']['quality'] == 'xhigh'
