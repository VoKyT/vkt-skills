"""Tests de commun.py : uv run -q --with pytest --with numpy --with scipy python -m pytest -p no:cacheprovider test_commun.py"""
import numpy as np
from PIL import Image
import commun


def _bord(F, B, a):
    """Une image de fond B avec, au milieu, un pixel de bord antialiasé P = a·F + (1 − a)·B."""
    p = np.zeros((7, 7, 3)); p[...] = B; p[3, 3] = a * np.array(F, float) + (1 - a) * np.array(B, float)
    al = np.zeros((7, 7)); al[3, 3] = a; return p.round().astype(np.uint8), al


def test_demeler_rend_la_couleur_de_l_element():
    p, al = _bord((200, 30, 30), (72, 178, 253), 0.4)
    assert np.abs(commun.demeler(p, al)[3, 3].astype(int) - (200, 30, 30)).max() <= 1


def test_demeler_garde_l_opaque():
    p, al = _bord((200, 30, 30), (72, 178, 253), 0.97)
    assert (commun.demeler(p, al) == p).all()


def test_rive_sans_le_bord_de_la_page():
    r = commun.rive((0, 10, 50, 60), 100, 100)
    assert not r[30, 0:3].any()                      # côté gauche posé sur le bord de la page : pas un bord de zone
    assert r[30, 47:50].all() and r[10:13, 25].all() and r[57:60, 25].all()


def test_rive_d_une_zone_interieure_a_ses_quatre_cotes():
    r = commun.rive((20, 20, 60, 60), 100, 100)
    assert r[40, 20] and r[40, 59] and r[20, 40] and r[59, 40] and not r[40, 40]


def test_dans_silhouette_a_la_moitie_des_pixels():
    m = np.zeros((10, 10), bool); m[0, :] = True
    s = np.zeros((10, 10), bool); s[0, :6] = True
    assert commun.dans_silhouette(m, s)
    s[0, 5] = False; s[0, 4] = False
    assert not commun.dans_silhouette(m, s)


def _colle_a_gauche():
    m = np.zeros((1000, 1000), bool); m[100:300, 0:200] = True; return m, (0, 100, 200, 200)


def test_decolle_saute_detache_du_bord_gauche():
    m, b = _colle_a_gauche()
    assert commun.decolle(m, b, 'saute') > 1        # scale(.97) autour du milieu du bas : le bord gauche rentre de 3 px


def test_decolle_flotte_bas_reste_au_bord():
    m, b = _colle_a_gauche()
    assert commun.decolle(m, b, 'flotte-bas') <= 0.5


def test_decolle_sans_bord_de_page():
    m = np.zeros((1000, 1000), bool); m[100:300, 100:300] = True
    assert commun.decolle(m, (100, 100, 200, 200), 'saute') == 0


def _objet_clair():
    """Deux morceaux colorés reliés par un pont clair (façade) que la silhouette voit ; dessous, un îlot clair vu aussi, qui
    touche le pourtour de la zone ; le reste est du ciel."""
    c = np.zeros((300, 300), bool); c[50:100, 40:90] = True; c[50:100, 150:200] = True
    s = np.zeros((300, 300), bool); s[50:100, 40:200] = True; s[100:290, 20:260] = True
    fond = np.ones((300, 300), bool); fond[c] = False
    s[100:140, 40:200] = False                       # du ciel sépare l'objet de son îlot
    return c, s, fond, commun.rive((10, 10, 280, 280), 300, 300)


def test_clair_prend_le_pont_entre_les_morceaux():
    c, s, fond, rive = _objet_clair()
    k = commun.clair(c, s, fond, rive)
    assert k[75, 120] and not k[75, 60]              # le pont clair (façade) ; pas les pixels déjà colorés


def test_clair_laisse_l_ilot_et_le_ciel():
    c, s, fond, rive = _objet_clair()
    k = commun.clair(c, s, fond, rive)
    assert not k[200, 120]                           # îlot qui touche le pourtour de la zone : il reste au fond
    assert not k[30, 120]                            # ciel au-dessus : hors de la silhouette


def _hsv(p):
    from PIL import Image
    return np.asarray(Image.fromarray(p).convert('HSV')).astype(float) / 255


def _calque_et_fond():
    """Ciel partout ; un carré violet (l'élément) ; collés à lui dans le calque : une bosse de ciel en haut, une poche de ciel
    enfermée au milieu, un plateau lavande en bas."""
    CIEL, VIOLET, PLATEAU = (166, 228, 252), (120, 60, 200), (206, 175, 252)
    p = np.zeros((200, 200, 3), np.uint8); p[...] = CIEL
    L = np.zeros((200, 200), bool); L[60:140, 60:140] = True; p[60:140, 60:140] = VIOLET
    p[90:110, 90:110] = CIEL                         # poche de ciel enfermée (vitre, ciel entre des cordes)
    L[45:60, 80:120] = True                          # bosse de ciel prise par le détoureur, couleur du ciel
    L[140:150, 70:130] = True; p[140:150, 70:130] = PLATEAU
    return L, p


def test_bouts_de_fond_retire_le_ciel_colle():
    L, p = _calque_et_fond()
    assert any(m[50, 100] for m in commun.bouts_de_fond(L, p, _hsv(p)))


def test_bouts_de_fond_garde_la_poche_et_le_plateau():
    L, p = _calque_et_fond()
    b = commun.bouts_de_fond(L, p, _hsv(p))
    assert not any(m[100, 100] for m in b) and not any(m[145, 100] for m in b)


def test_bouts_de_fond_voit_le_ciel_d_une_petite_poche():
    """Une petite poche de ciel entre des nuages n'est pas une grande plage (commun.ciel) : le ciel qu'un calque y emporte reste
    du fond (panneau de l'équipe de Recrutez, 2026-11-20)."""
    NUAGE, CIEL, VIOLET = (238, 232, 252), (156, 213, 253), (120, 60, 200)
    p = np.zeros((1000, 1000, 3), np.uint8); p[...] = NUAGE; p[420:460, 420:460] = CIEL           # poche : 0,16 % de l'image
    L = np.zeros((1000, 1000), bool); L[440:520, 440:520] = True; p[440:520, 460:520] = VIOLET; p[460:520, 440:460] = VIOLET
    assert not commun.ciel(p, _hsv(p))[450, 450]       # coin du calque dans la poche : du ciel, pas une grande plage
    assert any(m[450, 450] for m in commun.bouts_de_fond(L, p, _hsv(p)))


def _encoche(icone=False):
    """Un carré violet dont l'encoche du haut (30 × 40) est du ciel pris dans le calque : bordée de violet sur trois côtés, de ciel
    libre sur un seul (un tiers de son pourtour). Avec une icône violette dedans, c'est un écran clair."""
    CIEL, VIOLET = (166, 228, 252), (120, 60, 200)
    p = np.zeros((300, 300, 3), np.uint8); p[...] = CIEL
    L = np.zeros((300, 300), bool); L[100:200, 100:200] = True; p[100:200, 100:200] = VIOLET; p[100:130, 130:170] = CIEL
    if icone: p[110:120, 145:155] = VIOLET
    return L, p


def test_bouts_de_fond_retire_une_plage_pleine_a_demi_bordee():
    L, p = _encoche()
    assert any(m[115, 150] for m in commun.bouts_de_fond(L, p, _hsv(p)))


def test_bouts_de_fond_garde_un_ecran_clair_et_ses_icones():
    L, p = _encoche(icone=True)
    assert not any(m[105, 135] for m in commun.bouts_de_fond(L, p, _hsv(p)))


def _corps_et_colline():
    """Un calque : un corps violet et, à 100 px, une colline verte détachée (le détoureur les reliait par du ciel, retiré)."""
    CIEL = (166, 228, 252)
    p = np.zeros((300, 400, 3), np.uint8); p[...] = CIEL
    L = np.zeros((300, 400), bool); L[100:200, 50:150] = True; p[100:200, 50:150] = (120, 60, 200)
    L[150:200, 250:330] = True; p[150:200, 250:330] = (80, 180, 60)
    return L, p


def test_miettes_garde_un_morceau_de_l_element():
    L, p = _corps_et_colline(); hsv = _hsv(p); ciel = commun.ciel(p, hsv); fond = ciel | commun.nuage(hsv)
    sien = np.zeros_like(L); sien[150:200, 250:330] = True       # la colline est à l'élément (inventaire.npz)
    assert not commun.miettes(L, ciel, fond & ~L, p, sien=sien)


def test_miettes_retire_un_morceau_loin_qui_n_est_pas_l_element():
    L, p = _corps_et_colline(); hsv = _hsv(p); ciel = commun.ciel(p, hsv); fond = ciel | commun.nuage(hsv)
    assert commun.miettes(L, ciel, fond & ~L, p)


def test_miettes_garde_le_signe_d_un_second_corps():
    """Deux corps proches (Yier et Bubu, scène des ours de kumo, 2026-12-07) : le trait d'effort de Yier, à 30 px d'elle mais à
    plus de 60 px du plus grand corps, Bubu, reste ; un bout loin de tous les deux part encore."""
    CIEL = (166, 228, 252)
    p = np.zeros((300, 520, 3), np.uint8); p[...] = CIEL
    L = np.zeros((300, 520), bool)
    L[100:220, 300:420] = True; p[100:220, 300:420] = (220, 166, 138)          # Bubu, le plus grand
    L[100:218, 170:288] = True; p[100:218, 170:288] = (250, 250, 250)          # Yier, à 12 px
    L[150:160, 120:140] = True; p[150:160, 120:140] = (250, 220, 40)           # trait jaune à 30 px de Yier, 160 px de Bubu
    hsv = _hsv(p); ciel = commun.ciel(p, hsv); fond = ciel | commun.nuage(hsv)
    assert not commun.miettes(L, ciel, fond & ~L, p)
    L[30:40, 10:30] = True; p[30:40, 10:30] = (250, 220, 40)                   # un bout à plus de 60 px de tout corps
    assert len(commun.miettes(L, ciel, fond & ~L, p)) == 1


def _trait_dans_sa_lueur():
    """Un trait jaune pâle entouré de sa lueur chaude (ni ciel ni nuage : blanc jaune), puis du ciel ; un calque à côté."""
    CIEL, LUEUR, TRAIT = (166, 228, 252), (252, 246, 222), (250, 236, 140)
    p = np.zeros((200, 200, 3), np.uint8); p[...] = CIEL; p[60:120, 40:160] = LUEUR; p[85:95, 70:130] = TRAIT
    L = np.zeros((200, 200), bool); L[130:190, 40:160] = True
    return p, L


def test_un_signe_flotte_dans_sa_lueur():
    p, L = _trait_dans_sa_lueur(); hsv = _hsv(p); elem = commun.elements(p, hsv, np.zeros_like(L))
    trait = np.zeros_like(L); trait[85:95, 70:130] = True
    fond = commun.ciel(p, hsv) | commun.nuage(hsv)
    assert not commun.signe(trait, fond & ~L, p)     # la lueur chaude n'est ni ciel ni nuage : l'ancien fond libre ne voyait pas le signe
    assert commun.signe(trait, commun.libre_autour(elem, L), p)


def test_bouts_de_fond_laissent_le_liseré_de_l_objet():
    """Le liseré clair d'un panneau touche une poche de ciel prise dans le calque : la poche part, le liseré reste au panneau
    (son coin partait avec la poche, Recrutez, 2026-11-20)."""
    CIEL, VIOLET, LISERE = (166, 228, 252), (120, 60, 200), (200, 225, 252)
    p = np.zeros((300, 300, 3), np.uint8); p[...] = CIEL
    L = np.zeros((300, 300), bool); L[100:200, 60:170] = True; p[100:200, 60:150] = VIOLET; p[100:200, 150:153] = LISERE
    b = commun.bouts_de_fond(L, p, _hsv(p))
    assert any(m[150, 165] for m in b)               # la poche de ciel, loin du panneau
    assert not any(m[150, 151] for m in b)           # le liseré, collé au violet


def test_taille_gif_tient_le_budget_et_les_proportions():
    """Chaque image d'un GIF garde les proportions de l'élément, en multiples de 16, et toutes ensemble tiennent dans le budget de
    pixels d'une requête (8 294 400) : 960 × 960 pour 9 images, mesuré sur l'essai du 2026-11-20."""
    l, h = commun.taille_gif(1067, 487, 9)
    assert l % 16 == 0 and h % 16 == 0 and l * h * 9 <= 8_294_400 and abs(l / h - 1067 / 487) < 0.05
    assert commun.taille_gif(1536, 1536, 9) == (960, 960)


def test_taille_gif_tient_dans_la_planche_de_9_images():
    """L'API pose les 9 images d'un GIF sur une planche de 3 × 3, de 3 840 px au plus de côté : chaque image a 1 280 px au plus de
    côté. Calque e01 de Recrutez (1067 × 487 dans la page) : 1408 × 640 refusé (400 « No supported sheet fits 9 GIF frames at size
    '1408x640' »), 1264 × 576 passé (2026-11-20)."""
    for l, h in ((1067, 487), (487, 1067), (1250, 900)):
        L, H = commun.taille_gif(l, h, 9)
        assert max(L, H) <= 1280 and L % 16 == 0 and H % 16 == 0 and abs(L / H - l / h) < 0.05 * l / h, (l, h, L, H)


def test_taille_gif_d_un_petit_element():
    """Un petit élément se génère à 1,5 fois sa taille dans la page, et à 512 px au moins sur son grand côté."""
    l, h = commun.taille_gif(300, 200, 9)
    assert l == 512 and h in (336, 352) and l % 16 == 0 and h % 16 == 0


def test_contour_gif_couvre_toutes_les_images():
    """Le contour utile d'un GIF est l'union de ses images : un personnage qui lève le bras dans une seule image en fait partie."""
    from PIL import Image
    a = Image.new('RGBA', (100, 100), (0, 0, 0, 0)); a.paste((60, 50, 40, 255), (40, 40, 60, 90))
    b = a.copy(); b.paste((60, 50, 40, 255), (60, 10, 70, 40))          # le bras levé
    import io; f = io.BytesIO(); a.save(f, 'GIF', save_all=True, append_images=[b], disposal=2, transparency=0); f.seek(0)
    assert commun.contour_gif(f) == (0.4, 0.7, 0.1, 0.9)


def test_corps_images_porte_les_champs_et_les_fichiers(tmp_path):
    """Le corps multipart d'un appel à l'API d'images (remplir-trous.py, animer-gif.py) porte chaque champ et chaque fichier."""
    f = tmp_path / 'a.png'; f.write_bytes(b'PNGDATA')
    corps, borne = commun.corps_images(dict(model='m', output_format='gif', frame_count='9'), [('image[]', str(f))])
    assert b'name="output_format"\r\n\r\ngif\r\n' in corps and b'name="frame_count"\r\n\r\n9\r\n' in corps
    assert b'name="image[]"; filename="a.png"' in corps and b'PNGDATA' in corps and corps.endswith(f'--{borne}--\r\n'.encode())


def _faux_api(monkeypatch, reponses):
    """urlopen remplacé : chaque réponse est un code HTTP (refus, corps d'erreur OpenAI) ou un dict (succès). Rend (appels, attentes)."""
    import io, json, time, urllib.error, urllib.request
    appels, attentes = [], []
    def urlopen(req, timeout=None):
        r = reponses[min(len(appels), len(reponses) - 1)]; appels.append(req)
        if isinstance(r, dict): return io.BytesIO(json.dumps(r).encode())
        code, type_ = r
        corps = json.dumps({'error': {'message': 'Rate limit reached' if type_ != 'insufficient_quota' else 'You exceeded your current quota',
                                      'type': type_, 'code': type_}}).encode()
        raise urllib.error.HTTPError(req.full_url, code, 'refus', {}, io.BytesIO(corps))
    monkeypatch.setattr(urllib.request, 'urlopen', urlopen)
    monkeypatch.setattr(time, 'sleep', attentes.append)
    monkeypatch.setattr(commun, 'cle_openai', lambda: 'sk-test')
    return appels, attentes


VERIF = {'genre': 'element', 'destination': (500, 500)}


def _verif_neutre(monkeypatch):
    monkeypatch.setattr(commun, 'verifier_appel', lambda champs, verification: None)


def test_appel_images_exige_la_verification(monkeypatch):
    """Sans verification, aucun appel (Voky, 2026-12-11)."""
    import pytest
    appels, _ = _faux_api(monkeypatch, [{'data': [1]}])
    with pytest.raises(SystemExit): commun.appel_images('generations', {'model': 'm', 'size': '1024x1024'}, [])
    assert appels == []


def test_appel_images_refuse_par_le_verificateur(monkeypatch, tmp_path):
    """Le cas du 2026-12-11 : un élément de 187 × 140 px en max : refusé, aucun appel."""
    import pytest
    monkeypatch.setenv('MAQUETTE_REGISTRE', str(tmp_path))
    appels, _ = _faux_api(monkeypatch, [{'data': [1]}])
    with pytest.raises(SystemExit):
        commun.appel_images('generations', {'model': 'gpt-image-2.6-sunburst', 'size': '944x704', 'quality': 'max'}, [], verification={'genre': 'element', 'destination': (187, 140)})
    assert appels == []
    j = (tmp_path / 'verifications.jsonl').read_text()
    assert '"conforme": false' in j and 'max' in j, j


def test_appel_images_une_image_un_modele_un_effort(monkeypatch):
    """Réfutateur, 2026-12-11 : n=10, un autre modèle ou un effort absent passaient sans contrôle."""
    import pytest
    appels, _ = _faux_api(monkeypatch, [{'data': [1]}])
    for champs in ({'model': 'gpt-image-2.6-sunburst', 'size': '944x704', 'quality': 'medium', 'n': '10'},
                   {'model': 'un-autre-modele', 'size': '944x704', 'quality': 'medium'},
                   {'model': 'gpt-image-2.6-sunburst', 'size': '944x704'}):
        with pytest.raises(SystemExit): commun.appel_images('generations', champs, [], verification=VERIF)
    assert appels == []


def test_appel_images_relance_sur_429(monkeypatch):
    """Un 429 de cadence (rate_limit_exceeded) attend puis se relance : deux refus, puis la réponse."""
    _verif_neutre(monkeypatch)
    appels, attentes = _faux_api(monkeypatch, [(429, 'rate_limit_exceeded'), (429, 'rate_limit_exceeded'), {'data': [1]}])
    assert commun.appel_images('generations', {'model': 'm'}, [], verification=VERIF) == {'data': [1]}
    assert len(appels) == 3 and len(attentes) == 2


def test_appel_images_ne_relance_pas_le_quota(monkeypatch):
    """Un 429 de quota (insufficient_quota) ne passera pas en attendant : arrêt au premier refus, aucune attente."""
    _verif_neutre(monkeypatch)
    import pytest
    appels, attentes = _faux_api(monkeypatch, [(429, 'insufficient_quota')])
    with pytest.raises(SystemExit): commun.appel_images('generations', {'model': 'm'}, [], verification=VERIF)
    assert len(appels) == 1 and attentes == []


def test_appel_images_s_arrete_apres_les_relances(monkeypatch):
    """Des 429 sans fin : relances fois au plus, puis arrêt."""
    _verif_neutre(monkeypatch)
    import pytest
    appels, attentes = _faux_api(monkeypatch, [(429, 'rate_limit_exceeded')])
    with pytest.raises(SystemExit): commun.appel_images('generations', {'model': 'm'}, [], relances=2, verification=VERIF)
    assert len(appels) == 3 and len(attentes) == 2


def test_attente_429():
    """Retry-After en secondes s'il se lit ; sinon base · 2^essai plafonné, plus un aléa de 0 à 50 % (les appels relancés ensemble se séparent)."""
    assert commun.attente_429(0, '7') == 7.0
    assert commun.attente_429(5, None, alea=0) == 300.0
    assert commun.attente_429(1, None, base=20, alea=1) == 60.0


def test_effort_et_complexite():
    """Effort medium, complexité basse : commun.py en est la seule source Python (Voky, 2026-11-21 : « l'effort Medium » ;
    2026-12-09 : « désormais, on sera en effort médium […] et complexité basse » ; medium du 2026-12-07 au 2026-12-08)."""
    import pathlib
    assert commun.EFFORT == 'medium' and commun.COMPLEXITE == 'low'
    skills = pathlib.Path(__file__).resolve().parents[2]
    for f in ('repeindre-le-fond/scripts/remplir-trous.py', 'animer-en-gif/scripts/animer-gif.py'):   # ils importent commun par chemin
        src = (skills / f).read_text()
        assert "quality='medium'" not in src and "quality='high'" not in src and "complexity='high'" not in src, f


def test_aucune_fonction_definie_deux_fois():
    """Une fonction de commun.py redéfinie plus bas masque la première sans erreur : clair(hsv) d'aligner.py écrasé par
    clair(occupe, …) de l'inventaire faisait planter aligner.py (TypeError, 2026-11-26)."""
    import ast, collections, os
    arbre = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'commun.py')).read())
    noms = collections.Counter(n.name for n in arbre.body if isinstance(n, ast.FunctionDef))
    assert [n for n, k in noms.items() if k > 1] == []


def test_bouts_de_fond_retire_la_poche_de_ciel_contre_le_bord_de_la_page():
    """Une poche de ciel que le calque emporte entre lui et le bord de la page, bordée de nuage en haut et en bas : un bout de fond
    (pancarte e16 de Recrutez, x 1870-1920, 795 px, 2026-11-27). Ni fondue dans le nuage qui la borde, ni plage à demi bordée : elle
    passait. Le ciel vu à travers un calque coupé par la page, bordé par lui seul, reste."""
    NUAGE, CIEL, VIOLET = (238, 232, 252), (126, 207, 230), (120, 60, 200)
    p = np.zeros((300, 300, 3), np.uint8); p[...] = NUAGE
    L = np.zeros((300, 300), bool); L[100:200, 200:299] = True; p[100:200, 200:280] = VIOLET; p[120:180, 280:300] = CIEL   # la poche,
    # la dernière colonne de la page hors du calque (le détoureur la laisse sous 0,3 d'alpha)
    b = commun.bouts_de_fond(L, p, _hsv(p))
    assert any(m[150, 295] for m in b)
    q = p.copy(); q[100:200, 280:300] = VIOLET; q[130:170, 285:300] = CIEL       # fenêtre de ciel bordée par le calque et la page
    assert not any(m[150, 295] for m in commun.bouts_de_fond(L, q, _hsv(q)))


def test_contour_gif_pose_un_gif_large_au_pixel(tmp_path):
    """Le contour utile pose le GIF dans la page : contour × taille doit retomber sur le pixel. À 3 décimales, la marge de 2 px d'un
    GIF de 1 269 px devenait 0,002, soit 2,54 px (0,5 px d'erreur ; relecture de 98bf4f0). Sur des GIF de 1 200 à 1 300 px, l'écart
    au pixel reste sous 0,01 px."""
    from PIL import Image
    for W in (1200, 1269, 1300):
        a = np.full((20, W), 255, np.uint8); a[3:17, 2:W - 3] = 0
        p = Image.fromarray(a, 'P'); p.putpalette([86, 75, 68] + [0, 0, 0] * 255); f = tmp_path / f'g{W}.gif'
        p.save(f, transparency=255)
        x0, x1, y0, y1 = commun.contour_gif(f)
        for c, n, v in ((x0, W, 2), (x1, W, W - 3), (y0, 20, 3), (y1, 20, 17)):
            assert abs(c * n - v) < 0.01, (W, c * n, v)


def test_tous_les_scripts_du_skill_se_compilent():
    """Chaque script du skill se compile : 59823e3 (apostrophe d'une aide) ne s'analysait pas et passait la suite, aucun test ne lançant
    detourer-scene.py avec cette ligne ; les agents de page le lancent depuis le worktree."""
    import pathlib
    ici = pathlib.Path(__file__).parent; scripts = sorted(ici.glob('*.py'))
    assert len(scripts) > 10
    for f in scripts: compile(f.read_text(), str(f), 'exec')                                   # SyntaxError : le test échoue


def test_segments_coupes_garde_un_segment_au_bout_du_bord():
    """Un segment collé à l'extrémité du bord compte entier : la fermeture ne le rogne pas (relecture de 8f8838c : 1 px au coin perdu)."""
    m = np.zeros((40, 50), bool); m[10:30, 49:50] = True
    assert commun.segments_coupes(m, (0, 0, 50, 20), 'bas') == [(49, 50)]
    m = np.zeros((40, 50), bool); m[10:30, 0:3] = True
    assert commun.segments_coupes(m, (0, 0, 50, 20), 'bas') == [(0, 3)]


def test_segments_coupes_ne_compte_que_ce_que_l_image_garde():
    """Comme bords_coupes : un segment demande l'image gardée d'un côté et l'élément de l'autre ; l'élément des deux côtés, rien de
    gardé (sous une autre exclusion), n'est pas un segment que la permission couvre."""
    m = np.zeros((40, 50), bool); m[10:30, 5:15] = True; m[10:30, 30:40] = True
    garde = np.zeros((40, 50), bool); garde[:20, 30:50] = True
    assert commun.segments_coupes(m, (0, 0, 50, 20), 'bas', garde=garde) == [(30, 40)]
    assert commun.segments_coupes(m, (0, 0, 50, 20), 'bas') == [(5, 15), (30, 40)]


def test_la_garde_d_un_retrait_ne_compte_au_dela_du_bord_que_le_meme_morceau():
    """coupes_de_retrait : au-delà d'un bord de la zone, seul compte ce qui est d'un tenant (dans la couleur) avec la partie retirée ; un
    autre objet de la même couleur dans les mêmes colonnes (voile au-dessus de la lueur d'un parachute, écran blanc au-delà du cadre
    d'un portable) n'est pas une coupe. Un objet que la zone traverse reste une coupe."""
    import numpy as np
    H, W = 120, 120; hsv = np.zeros((H, W, 3)); hsv[..., 2] = 1.0                                 # tout blanc
    r = commun.retrait('blanc:20,40,100,100')
    retire = np.zeros((H, W), bool); retire[42:60, 30:90] = True                                   # retiré au haut de la zone
    alpha = np.zeros((H, W)); alpha[20:36, 30:90] = 1                                              # au-dessus : un autre objet, séparé
    assert commun.coupes_de_retrait(r, retire, hsv, alpha) == []
    alpha[36:42, 50:54] = 1                                                                        # relié : la zone le tranche
    assert commun.coupes_de_retrait(r, retire, hsv, alpha) == ['haut']


def test_la_garde_d_un_retrait_relie_a_travers_un_ecart_d_anticrenelage():
    """Un écart de 1 à 2 px d'alpha sous 0,5 (anticrénelage de BiRefNet) entre la partie retirée et la partie gardée ne cache pas la
    coupe : le même morceau se relie à travers lui (relecture de la correction 5)."""
    import numpy as np
    H, W = 120, 120; hsv = np.zeros((H, W, 3)); hsv[..., 2] = 1.0
    r = commun.retrait('blanc:20,40,100,100')
    retire = np.zeros((H, W), bool); retire[42:60, 30:90] = True
    alpha = np.zeros((H, W)); alpha[20:40, 50:54] = 1; alpha[40:42, 50:54] = 0.3                 # gardé au-dessus, écart pâle de 2 px
    assert commun.coupes_de_retrait(r, retire, hsv, alpha) == ['haut']
    alpha[:] = 0; alpha[30:38, 50:54] = 1                                                          # un vrai vide de 4 px : autre morceau
    assert commun.coupes_de_retrait(r, retire, hsv, alpha) == []
    alpha[30:42, 50:54] = 1; hsv[40:42, 50:54, 1] = 0.9                                            # 2 px opaques d'une autre couleur (le bord
    assert commun.coupes_de_retrait(r, retire, hsv, alpha) == []                                    # jaune d'un trait) : autre morceau



def test_taille_gif_garde_la_planche_dans_la_forme_de_l_api():
    """La planche de 3 × 3 images respecte toutes les limites de l'API, forme de 3 pour 1 comprise : un élément de 1762 × 592 (2,98 pour 1)
    donnait 1280 × 416 par image, une planche de 3840 × 1248 (3,08 pour 1, l'arrondi à 16 px), refusée en 400 (faq-bas, 2026-11-30).
    Proportions de l'élément gardées à 5 % près (l'arrondi à 16 px), jusqu'à 2,9 pour 1 ; au-delà de 3 pour 1, la planche ne le peut pas."""
    for l, h in [(1762, 592), (592, 1762), (2000, 500), (1700, 600), (1800, 590)] + [(x, 592) for x in range(1700, 1800, 7)]:
        L, H = commun.taille_gif(l, h, 9)
        pl, ph = 3 * L, 3 * H
        assert L % 16 == 0 and H % 16 == 0 and max(pl, ph) <= commun.BORD_API, (l, h, L, H)
        assert max(pl, ph) <= commun.FORME_API * min(pl, ph), (l, h, L, H, pl / ph)
        assert 9 * L * H <= commun.PIXELS_API[1], (l, h, L, H)
        if max(l, h) <= 2.9 * min(l, h): assert abs(L / H - l / h) <= 0.05 * l / h, (l, h, L, H)


def test_remplir_dit_pourquoi_il_refuse_un_point():
    """--remplir refusait un point déjà opaque et un point pris dans un mur par le même « pas dans un clair » (qa-comparatif,
    2026-12-02) : le message dit lequel, et le geste qui corrige."""
    import pytest
    p = np.full((40, 40, 3), 240, np.uint8); p[10:30, 10:30] = (40, 40, 40); p[18:22, 18:22] = 240   # un clair de 4 px dans un carré sombre
    garde = np.ones((40, 40), bool); garde[:, :5] = False
    with pytest.raises(ValueError, match='hors de la zone'): commun.remplissage('2,20', p, garde)
    with pytest.raises(ValueError, match='mur'): commun.remplissage('20,20,4', p, garde)


def test_ecran2_absent_d_une_page_d_un_seul_ecran():
    """Une page d'un seul écran, peinte en 1088 px (1080 arrondi au multiple de 16 de l'API), n'a pas d'écran 2 : ses calques posés
    au bas de la page n'y entrent pas (kumo, Nos apps secrètes, 2026-12-07 : pot de crayons et ours jugés « trop proches »).
    Une page plus haute garde la règle."""
    c = np.zeros((1088, 400), np.int16) - 1; c[1000:1086, 10:50] = 0; c[100:200, 10:50] = 1
    assert commun.calques_ecran2(c, 2) == []
    c = np.zeros((2000, 400), np.int16) - 1; c[1000:1086, 10:50] = 0; c[100:200, 10:50] = 1
    assert commun.calques_ecran2(c, 2) == [0]
