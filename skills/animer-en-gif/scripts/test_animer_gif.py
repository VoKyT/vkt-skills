"""Tests d'animer-gif.py, lancé comme en ligne de commande, l'API remplacée par un faux (commun.appel_images) qui rend un GIF fait ici :
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_animer_gif.py"""
import base64, io, json, pathlib, runpy, sys
import numpy as np
from PIL import Image, ImageSequence
from scipy import ndimage as nd
import commun

SCRIPT = pathlib.Path(__file__).with_name('animer-gif.py')
CIEL = (193, 223, 252)                               # le ciel de la page sous la transparence du calque e01 de Recrutez (moyenne)
PALETTE = [(86, 75, 68), (120, 60, 200), (250, 200, 40)]   # corps d'un fantôme (#564b44), violet, jaune
# Le prompt commun des onze GIF de Recrutez (G5, 2026-11-20) : un appel sans --sans-fantome le garde mot pour mot.
PROMPT_G5 = ("Animate this exact illustration into a short seamless looping animation, in place: small gentle motions only (characters "
             "bounce softly, wave their short round arms, blink; sparkles twinkle; leaves and flags sway). {details} Keep everything "
             "else EXACTLY identical to the image: same characters, faces, objects, colors, framing and scale; nothing moves out of its "
             "place. The ghosts are cute kawaii ghosts with very short round arms, no elbows, no wrists, no fingers; their bodies keep "
             "the mascot's soft warm charcoal color (#6b625b): never lighter, never washed out, never blurred. Transparent background. "
             "The last frame flows back into the first one so the loop is seamless.")


def _gif(images):
    """Un GIF comme ceux de l'API : chaque image en indices sur une palette exacte (255 : transparent), 160 ms par image."""
    pal = [v for c in PALETTE for v in c] + [0, 0, 0] * (256 - len(PALETTE)); ims = []
    for i in images:
        p = Image.fromarray(i.astype(np.uint8), 'P'); p.putpalette(pal); ims.append(p)
    b = io.BytesIO(); ims[0].save(b, 'GIF', save_all=True, append_images=ims[1:], duration=160, loop=0, disposal=2, transparency=255,
                                  optimize=False)
    return b.getvalue()


def _gif_api(H, W, y0, y1, x0, x1, n=3):
    """n images de H × W : un bloc violet sur [y0, y1) × [x0, x1), un carré de corps qui s'y déplace (images toutes différentes)."""
    out = []
    for k in range(n):
        i = np.full((H, W), 255); i[y0:y1, x0:x1] = 1; i[y0 + 2:y0 + 6, x0 + 2 + 3 * k:x0 + 6 + 3 * k] = 0; out.append(i)
    return out


def _images(f):
    return [np.asarray(i.convert('RGBA')).copy() for i in ImageSequence.Iterator(Image.open(f))]


def _lancer(monkeypatch, element, sortie, *options, gif):
    """Lance animer-gif.py <element> <sortie> <options> ; l'API rend gif. Rend ce qu'elle a reçu : point, champs, images (RGBA)."""
    recu = []

    def api(point, champs, fichiers, *a, **k):
        recu.append(dict(point=point, champs=dict(champs), images=[np.asarray(Image.open(f).convert('RGBA')).copy() for _, f in fichiers]))
        return {'data': [{'b64_json': base64.b64encode(gif).decode()}], 'usage': {'output_tokens': 1}}
    monkeypatch.setattr(commun, 'appel_images', api)
    monkeypatch.setattr(sys, 'argv', ['animer-gif.py', str(element), str(sortie), *options])
    runpy.run_path(str(SCRIPT), run_name='__main__')
    return recu


def _calque(tmp_path, H=30, W=50):
    """Un calque de decouper.py : découpé à son contour (corps à l'alpha 254 du détoureur sur tout le cadre)."""
    a = np.zeros((H, W, 4), np.uint8); a[...] = (120, 60, 200, 254); f = tmp_path / 'calque.png'; Image.fromarray(a, 'RGBA').save(f)
    return f


def test_rien_de_cache_sous_la_transparence_ne_part_a_l_api(monkeypatch, tmp_path):
    """Ce que l'original cache sous sa transparence ne part pas à l'API : elle y peignait ciel et nuages (calque e01 de Recrutez, le
    ciel de la page à 193, 223, 252 sous l'alpha 0, 2026-11-20). Sous l'alpha 0,05 (le hors-calque de commun.demeler) : RGBA à zéro ;
    le reste, bord antialiasé compris, au pixel près."""
    a = np.zeros((40, 80, 4), np.uint8); a[...] = (*CIEL, 0)
    a[10:30, 20:60] = (120, 60, 200, 254)            # le corps
    a[9, 20:60] = (120, 60, 200, 100)                # son bord antialiasé, démêlé : la couleur de l'élément
    a[8, 20:60] = (*CIEL, 5)                         # le voile d'alpha faible du détoureur : le ciel de la page
    f = tmp_path / 'calque.png'; Image.fromarray(a, 'RGBA').save(f)
    envoi = _lancer(monkeypatch, f, tmp_path / 'sortie', gif=_gif(_gif_api(48, 96, 4, 44, 4, 92)))[0]['images'][0]
    cache = a[..., 3] < 13
    assert (envoi[cache] == 0).all(), 'le ciel caché sous la transparence part à l\'API'
    assert (envoi[~cache] == a[~cache]).all()


def test_sans_fantome_ne_parle_d_aucun_personnage(monkeypatch, tmp_path):
    """--sans-fantome (montage.json : "sans_fantome": true) : le prompt commun ne fait plus sauter de personnages et ne décrit plus
    les fantômes, ce qui en faisait inventer à un bâtiment (calque e01 de Recrutez, 2026-11-20) ; il interdit d'en ajouter. Sans
    l'option, le prompt est celui des onze GIF de Recrutez, mot pour mot."""
    f = _calque(tmp_path); gif = _gif(_gif_api(48, 80, 4, 44, 4, 76))
    p = _lancer(monkeypatch, f, tmp_path / 'a', '--sans-fantome', '--details', 'The windows twinkle.', gif=gif)[0]['champs']['prompt']
    assert 'The windows twinkle.' in p and 'add no ghost' in p, p
    for mot in ('characters bounce', 'arms', 'kawaii', '#6b625b', 'same characters'):
        assert mot not in p, mot
    assert json.load(open(tmp_path / 'a' / 'job.json'))['sans_fantome'] is True
    p = _lancer(monkeypatch, f, tmp_path / 'b', '--details', 'The windows twinkle.', gif=gif)[0]['champs']['prompt']
    assert p == PROMPT_G5.format(details='The windows twinkle.')


def test_un_calque_est_couvert_exactement_par_son_gif(monkeypatch, tmp_path):
    """Le GIF de l'API n'a ni le cadre ni les proportions de son original (2 à 4 % d'écart sur un calque, 2026-11-20). Un calque est
    découpé à son contour : l'image 1 de son GIF le couvre en entier, étirée à ses proportions (une échelle par axe, plus proche voisin),
    dans le cadre de l'original (original.png) plus MARGE px transparents (voir test_le_gif_pose_garde_deux_px_transparents_sur_chaque_bord).
    Palette exacte : aucune couleur ne change (un réencodage par Pillow éclaircissait les fantômes, 85 → 89) ; brut.gif garde le GIF
    de l'API ; job.json dit la taille et le contour du GIF posé."""
    f = _calque(tmp_path, 90, 150); api = _gif(_gif_api(120, 192, 12, 108, 6, 186))   # contenu 180 × 96 : 1,2 et 1,07 px par px
    _lancer(monkeypatch, f, tmp_path / 's', gif=api); s = tmp_path / 's'
    ims = _images(s / 'element.gif'); g, o = _sur_l_original(s)
    assert len(ims) == 3 and _iou(g, o) > 0.98, _iou(g, o)
    dedans = nd.binary_erosion(o)   # à l'arrondi d'un pixel près, au bord
    assert all((i[..., 3] == 255)[dedans].all() for i in ims), 'le GIF ne couvre pas toute la boîte du calque'
    assert all({tuple(c) for c in i[i[..., 3] == 255][:, :3]} <= set(PALETTE) for i in ims), 'couleurs changées'   # les opaques
    assert [i.info['duration'] for i in ImageSequence.Iterator(Image.open(s / 'element.gif'))] == [160] * 3
    job = json.load(open(s / 'job.json'))
    assert job['taille'] == [ims[0].shape[1], ims[0].shape[0]] and job['contour'] == list(commun.contour_gif(s / 'element.gif'))
    assert job['aligne_sur_l_original']['etire'] is True and (s / 'brut.gif').read_bytes() == api


def test_une_image_a_part_garde_son_echelle_et_ses_pixels(monkeypatch, tmp_path):
    """Une image à part garde ses marges : son GIF prend le cadre de l'original à une seule échelle (aucune déformation ; écart de
    proportions jusqu'à 10 % mesuré), son image 1 posée sur le contour de l'original (alpha > 40, le seuil de contour-alpha.sh : le
    voile d'alpha faible n'en est pas) ; chaque image seulement translatée, ses pixels ceux de l'API, aucun rééchantillonnage."""
    a = np.zeros((100, 100, 4), np.uint8); a[...] = (60, 60, 60, 10)          # voile d'alpha faible
    a[20:80, 30:70] = (120, 60, 200, 255)                                      # contour 40 × 60 en (30, 20)
    f = tmp_path / 'image.png'; Image.fromarray(a, 'RGBA').save(f)
    brut = _gif_api(140, 100, 10, 130, 10, 90)                                  # contenu 80 × 120 : 2 px par px
    _lancer(monkeypatch, f, tmp_path / 's', gif=_gif(brut)); s = tmp_path / 's'
    ims = _images(s / 'element.gif'); g, o = _sur_l_original(s)
    assert _iou(g, o) > 0.98, _iou(g, o)
    rgba = np.array([(*c, 255) for c in PALETTE] + [(0, 0, 0, 0)] * (256 - len(PALETTE)), np.uint8)
    ys, xs = np.nonzero(ims[0][..., 3] == 255); dy, dx = ys.min() - 10, xs.min() - 10   # une translation, la même pour toutes
    for i, b in zip(ims, [rgba[k] for k in brut]):
        assert (i[10 + dy:130 + dy, 10 + dx:90 + dx] == b[10:130, 10:90]).all(), 'contenu déformé ou rééchantillonné'
        assert int((i[..., 3] == 255).sum()) == int((b[..., 3] == 255).sum())
    job = json.load(open(s / 'job.json'))
    assert job['contour'] == list(commun.contour_gif(s / 'element.gif')) and job['aligne_sur_l_original']['etire'] is False


def test_le_gif_pose_garde_deux_px_transparents_sur_chaque_bord(monkeypatch, tmp_path):
    """L'alpha d'un GIF est binaire : étiré sur le contour d'un calque, chaque bord du fichier portait des pixels opaques, que le
    contrôle 4 de verifier_montage compte comme une coupe (page travailler, 2026-11-28 : 39 « GIF à refaire » des sept pages, bruts de
    l'API entiers). Le GIF posé garde MARGE px transparents au moins sur chaque bord ; le calque y reste couvert par l'image 1 ;
    original.png prend la même marge (mêmes proportions que le GIF)."""
    f = _calque(tmp_path, 90, 150); _lancer(monkeypatch, f, tmp_path / 's', gif=_gif(_gif_api(120, 192, 12, 108, 6, 186))); s = tmp_path / 's'
    ims = _images(s / 'element.gif'); M = commun.MARGE_FICHIER; g, o = _sur_l_original(s)
    for i in ims:
        bord = np.ones(i.shape[:2], bool); bord[M:-M, M:-M] = False
        assert (i[bord][:, 3] == 0).all(), 'pixel opaque au bord du fichier'
        assert (i[..., 3] == 255)[nd.binary_erosion(o)].all(), 'le contenu ne couvre plus la boîte du calque'
    O = np.asarray(Image.open(s / 'original.png')); assert O.shape[0] > 90 and O.shape[1] > 150, 'original.png sans la marge'


def test_reposer_refait_element_gif_depuis_brut_gif_sans_l_api(monkeypatch, tmp_path):
    """--reposer : element.gif et job.json se refont depuis brut.gif et job.json du dossier, sans appel à l'API (les GIF déjà faits
    des sept pages se corrigent sans régénération). Même GIF qu'une pose neuve ; prompt, jetons, images et durée du job gardés."""
    f = _calque(tmp_path); api = _gif(_gif_api(40, 64, 4, 36, 2, 62)); s = tmp_path / 's'
    _lancer(monkeypatch, f, s, gif=api); neuf = (s / 'element.gif').read_bytes(); job = json.load(open(s / 'job.json'))
    (s / 'element.gif').write_bytes(b''); vieux = dict(job, taille=[60, 36], contour=[0.0, 1.0, 0.0, 1.0])
    (s / 'job.json').write_text(json.dumps(vieux))

    def interdit(*a, **k): raise AssertionError("--reposer a appelé l'API")
    monkeypatch.setattr(commun, 'appel_images', interdit)
    monkeypatch.setattr(sys, 'argv', ['animer-gif.py', str(f), str(s), '--reposer'])
    runpy.run_path(str(SCRIPT), run_name='__main__')
    assert (s / 'element.gif').read_bytes() == neuf
    assert json.load(open(s / 'job.json')) == job
    assert (s / 'brut.gif').read_bytes() == api


def test_un_calque_marge_reste_etire_sur_son_contour(monkeypatch, tmp_path):
    """Un calque garde maintenant commun.MARGE_FICHIER px transparents autour de son contour (decouper.py, detourer-scene.py) : il reste
    « découpé à son contour », son GIF étiré sur la boîte du contour, pas centré comme une image à part."""
    M = commun.MARGE_FICHIER
    a = np.zeros((30 + 2 * M + 2, 50 + 2 * M + 2, 4), np.uint8); a[M:-M, M:-M] = (120, 60, 200, 30)   # bord anticrénelé faible
    a[M + 1:-M - 1, M + 1:-M - 1] = (120, 60, 200, 254); f = tmp_path / 'calque.png'; Image.fromarray(a, 'RGBA').save(f)
    _lancer(monkeypatch, f, tmp_path / 's', gif=_gif(_gif_api(40, 64, 4, 36, 2, 62)))
    assert json.load(open(tmp_path / 's' / 'job.json'))['aligne_sur_l_original']['etire'] is True


def _rafale_decalee(H, W, dxs):
    """Images de l'API dont le contenu (bloc violet, socle compris) glisse de dx px par image : les colonnes de sa planche 3 × 3."""
    out = []
    for k, dx in enumerate(dxs):
        i = np.full((H, W), 255); i[8:36, 10 + dx:40 + dx] = 1; i[12:16, 14 + dx + k:18 + dx + k] = 0; out.append(i)
    return out


def test_recaler_pose_chaque_image_sur_le_socle_de_la_premiere(monkeypatch, tmp_path):
    """--recaler : l'API décale en x les images d'une même colonne de sa planche (Recrutez : 0/14/26 px, 0/8/16, 0/4/10 ; recaler-gif.py
    de la paillasse) ; chaque image se translate (px entiers) pour que son socle (bas 20 % du contenu) rejoigne celui de la première,
    couleurs exactes, rien de redessiné. Les décalages vont dans job.json ; --reposer les refait."""
    f = _calque(tmp_path); api = _gif(_rafale_decalee(44, 80, [0, 4, 10]))
    _lancer(monkeypatch, f, tmp_path / 's', '--recaler', gif=api); s = tmp_path / 's'
    ims = _images(s / 'element.gif'); bloc = [np.nonzero((i[..., 3] == 255).any(0))[0] for i in ims]
    assert all(b.min() == bloc[0].min() and b.max() == bloc[0].max() for b in bloc), [(b.min(), b.max()) for b in bloc]
    job = json.load(open(s / 'job.json')); assert job['aligne_sur_l_original']['recale'] == [[0, 0], [-4, 0], [-10, 0]]
    neuf = (s / 'element.gif').read_bytes()
    monkeypatch.setattr(sys, 'argv', ['animer-gif.py', str(f), str(s), '--reposer']); runpy.run_path(str(SCRIPT), run_name='__main__')
    assert (s / 'element.gif').read_bytes() == neuf, '--reposer perd le recalage'


def test_recaler_refuse_un_contenu_qui_sortirait_du_cadre(monkeypatch, tmp_path):
    """Un recalage qui pousserait du contenu hors du cadre de l'API est refusé (Marketing : 42 et 58 px, non recalé) : rien d'écrit."""
    r = _rafale_decalee(44, 80, [0, 10, 0]); r[1][8:12, 0:4] = 2              # un bras au bord gauche : recalé de -10, il sortirait
    f = _calque(tmp_path); api = _gif(r)
    import pytest
    with pytest.raises(SystemExit, match='recal'):
        _lancer(monkeypatch, f, tmp_path / 's', '--recaler', gif=api)
    assert not (tmp_path / 's' / 'element.gif').exists()


def test_un_refus_apres_l_api_garde_le_job_et_permet_de_reposer(monkeypatch, tmp_path):
    """Un refus après l'appel à l'API (--recaler : du contenu sortirait du cadre) écrit d'abord job.json, jetons compris : le GIF payé se
    repose sans l'API (--reposer, sans --recaler), et le refus garde son code (comparatif-fantome de QA, 2026-11-29 : brut.gif écrit, ni
    job.json ni jetons)."""
    r = _rafale_decalee(44, 80, [0, 10, 0]); r[1][8:12, 0:4] = 2
    f = _calque(tmp_path); s = tmp_path / 's'
    import pytest
    with pytest.raises(SystemExit, match='recal') as e:
        _lancer(monkeypatch, f, s, '--recaler', gif=_gif(r))
    assert isinstance(e.value.code, str), 'le refus perd son code 1'
    job = json.load(open(s / 'job.json'))
    assert job['usage'] == {'output_tokens': 1} and job['aligne_sur_l_original']['original'] == 'calque.png', job
    assert not (s / 'element.gif').exists()
    monkeypatch.setattr(commun, 'appel_images', lambda *a, **k: (_ for _ in ()).throw(AssertionError('appel à l\'API')))
    monkeypatch.setattr(sys, 'argv', ['animer-gif.py', str(f), str(s), '--reposer']); runpy.run_path(str(SCRIPT), run_name='__main__')
    assert (s / 'element.gif').exists() and json.load(open(s / 'job.json'))['usage'] == {'output_tokens': 1}


def _a_l_echelle(m, L, H):
    """Le masque m ramené à L × H au plus proche voisin."""
    return np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((L, H), Image.NEAREST)) > 127


def _sur_l_original(s):
    """L'image 1 d'element.gif et original.png, posés comme le montage les pose (même <img> : même largeur, chacun ses proportions),
    ramenés au cadre du GIF : (masque de l'image 1, masque de l'original)."""
    g = _images(s / 'element.gif')[0][..., 3] == 255; o = np.asarray(Image.open(s / 'original.png').convert('RGBA'))[..., 3] > 40
    H, L = g.shape; ho = round(L * o.shape[0] / o.shape[1]); assert abs(ho - H) <= 1, (ho, H)   # mêmes proportions
    return g, _a_l_echelle(o, L, H)[:H] if ho >= H else np.pad(_a_l_echelle(o, L, ho), ((0, H - ho), (0, 0)))


def _iou(a, b): return (a & b).sum() / (a | b).sum()


def test_l_image_1_se_pose_sur_l_original_meme_quand_le_mouvement_deborde(monkeypatch, tmp_path):
    """Un bras levé dans les images 2 et 3 élargit l'union des images d'un côté : poser l'union sur le contour de l'original décalait et
    rétrécissait l'image 1 (Confidentialité : dossier +6, +6 px, salut +8, +6 px ; Mentions légales +1, +9 et +4, -4 ; 58 GIF servis sur
    75 au-delà de 2 px, 2026-11-30). L'image 1 se pose sur l'original (recouvrement maximal, échelle unique, chaque image seulement
    translatée) ; original.png reçoit la marge que le mouvement demande, le même cadre que le GIF."""
    a = np.zeros((100, 100, 4), np.uint8); a[20:80, 30:70] = (120, 60, 200, 255)          # contour 40 × 60 en (30, 20)
    f = tmp_path / 'image.png'; Image.fromarray(a, 'RGBA').save(f)
    brut = []
    for k in range(3):                                                                    # l'élément à 2 px du GIF par px, en (10, 10)
        i = np.full((140, 200), 255); i[10:130, 10:90] = 1; i[14:18, 14 + 3 * k:18 + 3 * k] = 0
        if k: i[30:40, 90:190] = 2                                                         # le bras, 100 px vers la droite
        brut.append(i)
    _lancer(monkeypatch, f, tmp_path / 's', gif=_gif(brut)); s = tmp_path / 's'
    g, o = _sur_l_original(s)
    assert _iou(g, o) > 0.97, _iou(g, o)
    ims = _images(s / 'element.gif')
    assert all((i[:2, :, 3] == 0).all() and (i[-2:, :, 3] == 0).all() and (i[:, :2, 3] == 0).all() and (i[:, -2:, 3] == 0).all() for i in ims)
    assert sum(int((i[..., 3] == 255).sum()) for i in ims) == sum(int((b != 255).sum()) for b in brut), 'contenu perdu ou rééchantillonné'


def test_un_calque_qui_saute_garde_l_image_1_sur_sa_boite(monkeypatch, tmp_path):
    """Un calque découpé à son contour dont le contenu saute de 6 px dans une image : l'image 1 couvre la boîte du calque (étirée à
    ses proportions), le saut sort dans une marge qu'original.png reçoit aussi."""
    f = _calque(tmp_path, 90, 150)                                                         # 150 × 90, opaque partout
    brut = []
    for k, dy in enumerate((0, -18, 0)):                                                   # 180 × 96 : 1,2 et 1,07 px par px
        i = np.full((144, 210), 255); i[30 + dy:126 + dy, 15:195] = 1; i[42 + dy:54 + dy, 27 + 9 * k:39 + 9 * k] = 0; brut.append(i)
    _lancer(monkeypatch, f, tmp_path / 's', gif=_gif(brut)); s = tmp_path / 's'
    g, o = _sur_l_original(s)
    assert _iou(g, o) > 0.95, _iou(g, o)
    assert np.asarray(Image.open(s / 'original.png')).shape[0] > 90, "original.png n'a pas reçu la marge du saut"


def test_une_fenetre_reste_opaque_et_garde_son_contour(monkeypatch, tmp_path):
    """--fenetre (l'illustration entière d'une case, ciel peint compris : forme a des pages de profil en fiche, 2026-12-02) : le prompt
    ne demande plus un fond transparent, qui faisait vider ou détourer la fenêtre par l'API (qa-mission, 4 appels perdus sur 7) ;
    chaque image posée est recoupée au contour de l'original, ses trous remplis par l'original (ciel immobile), ses débords retirés."""
    H, W = 30, 50
    a = np.zeros((H, W, 4), np.uint8); a[2:H - 2, 2:W - 2] = (193, 223, 252, 255); f = tmp_path / 'fenetre.png'
    Image.fromarray(a, 'RGBA').save(f)
    api = []
    for k in range(3):                                   # l'API vide un coin de la fenêtre et déborde d'une colonne hors d'elle
        i = np.full((48, 80), 1); i[0:10, 0:16] = 255; i[20:24, 30 + 3 * k:34 + 3 * k] = 0; api.append(i)
    p = _lancer(monkeypatch, f, tmp_path / 'g', '--fenetre', '--details', 'The ghost waves.', gif=_gif(api))[0]['champs']['prompt']
    assert 'Transparent background' not in p and 'opaque' in p and 'The ghost waves.' in p, p
    ims = _images(tmp_path / 'g' / 'element.gif')
    o = np.asarray(Image.open(tmp_path / 'g' / 'original.png').convert('RGBA'))
    assert ims[0].shape == o.shape and (o == a).all()                 # le cadre de l'original, l'original servi tel quel
    for im in ims:
        assert ((im[..., 3] >= 128) == (o[..., 3] >= 128)).all()   # le contour de l'original au cadre du GIF, ni trou ni débord
    assert json.load(open(tmp_path / 'g' / 'job.json'))['fenetre'] is True


def test_une_fenetre_a_l_echelle_de_l_api_garde_tout_son_cadre(monkeypatch, tmp_path):
    """Une fenêtre dont le GIF de l'API est plus grand que l'original : chaque image est étirée sur le cadre de l'original, tout
    entière ; elle sortait réduite à son quart haut gauche (cadre-1 du QA, 2026-12-02), puis zoomée par une échelle estimée sur le
    contour d'une image opaque (Priorités, 1,16 × 1,19)."""
    a = np.zeros((100, 100, 4), np.uint8); a[20:80, 30:70] = (193, 223, 252, 255); f = tmp_path / 'fenetre.png'
    Image.fromarray(a, 'RGBA').save(f)
    brut = _gif_api(140, 100, 10, 130, 10, 90)                                  # contenu 80 × 120 : 2 px par px
    _lancer(monkeypatch, f, tmp_path / 'sans', gif=_gif(brut)); _lancer(monkeypatch, f, tmp_path / 'f', '--fenetre', gif=_gif(brut))
    sans, avec = _images(tmp_path / 'sans' / 'element.gif'), _images(tmp_path / 'f' / 'element.gif')
    assert avec[0].shape == a.shape, avec[0].shape                            # le cadre de l'original, tout entier
    for i in avec:
        assert ((i[..., 3] >= 128) == (a[..., 3] >= 128)).all()
        assert (i[25:75, 35:65, :3] != (193, 223, 252)).any()                  # le contenu de l'API, étiré, pas l'original seul


def test_une_fenetre_recadree_par_l_api_retombe_sur_son_original(monkeypatch, tmp_path):
    """L'API recadre parfois la fenêtre (prix-3-en du QA : 11 px du haut hors de son image, l'image 1 posée 10 px trop haut, 2026-12-02) :
    --fenetre cale l'image 1 sur l'original par la couleur (translation), la même pour les 9 images."""
    H, W = 60, 100
    yy, xx = np.mgrid[:H, :W]
    a = np.zeros((H, W, 4), np.uint8); a[..., 3] = 255
    a[..., 0] = (xx * 2).astype(np.uint8); a[..., 1] = (yy * 4).astype(np.uint8); a[..., 2] = 120
    a[20:30, 40:50, :3] = (250, 200, 40)                                       # un repère
    f = tmp_path / 'fenetre.png'; Image.fromarray(a, 'RGBA').save(f)
    pal = [v for i in range(256) for v in (i, i, i)]
    decale = np.roll(a, -6, axis=0)                                            # l'API montre l'image 6 px plus haut
    ims = [Image.fromarray(decale, 'RGBA').convert('RGB').quantize(255) for _ in range(3)]
    b = io.BytesIO(); ims[0].save(b, 'GIF', save_all=True, append_images=ims[1:], duration=160, loop=0, optimize=False)
    _lancer(monkeypatch, f, tmp_path / 'g', '--fenetre', gif=b.getvalue())
    im = _images(tmp_path / 'g' / 'element.gif')[0]
    ys, xs = np.nonzero((im[..., 0] > 230) & (im[..., 1] > 180) & (im[..., 2] < 80))
    assert abs(ys.min() - 20) <= 1 and abs(xs.min() - 40) <= 1, (ys.min(), xs.min())


def test_personnages_remplacent_la_phrase_des_fantomes(monkeypatch, tmp_path):
    """--personnages : des personnages qui ne sont pas des fantômes (Yier et Bubu de kumo, 2026-12-07) : leur description remplace
    la phrase des fantômes et leur couleur #6b625b, les gestes des personnages restent."""
    f = _calque(tmp_path); gif = _gif(_gif_api(48, 80, 4, 44, 4, 76))
    p = _lancer(monkeypatch, f, tmp_path / 'a', '--personnages', 'Yier is a round white panda; Bubu is a round brown bear.', gif=gif)[0]['champs']['prompt']
    assert 'Yier is a round white panda; Bubu is a round brown bear.' in p and 'characters bounce softly' in p
    assert 'ghost' not in p and '#6b625b' not in p


def test_effort_choisi_pour_comparer(monkeypatch, tmp_path):
    """--effort : le GIF d'un même élément dans les cinq efforts, de low à max, pour les comparer (Voky, 2026-12-08) ; commun.EFFORT sans
    l'option."""
    f = _calque(tmp_path); gif = _gif(_gif_api(48, 80, 4, 44, 4, 76))
    assert _lancer(monkeypatch, f, tmp_path / 'a', '--effort', 'low', gif=gif)[0]['champs']['quality'] == 'low'
    assert _lancer(monkeypatch, f, tmp_path / 'x', '--effort', 'xhigh', gif=gif)[0]['champs']['quality'] == 'xhigh'   # les cinq efforts
    assert _lancer(monkeypatch, f, tmp_path / 'b', gif=gif)[0]['champs']['quality'] == 'high'          # EFFORT_GIF : oreilles entières (Voky, « 2a »)


def test_apparitions_mjs_s_analyse():
    """apparitions.mjs passe node --check (le test de compilation ne lisait que les .py)."""
    import pathlib, shutil, subprocess, pytest
    if not shutil.which('node'): pytest.skip('node absent')
    r = subprocess.run(['node', '--check', str(pathlib.Path(__file__).with_name('apparitions.mjs'))], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def _planche_degradee(tmp_path, fenetre):
    """Une planche 4 × 2 de Nano Banana 3 (cases 120 × 80) passée par decouper-planche.py, et son original : un dégradé (bien plus de
    256 couleurs) et un disque qui glisse d'une image à l'autre ; fenetre : opaque, sinon le disque seul sur fond transparent.
    Rend (original, dossier)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('dp', SCRIPT.with_name('decouper-planche.py'))
    dp = importlib.util.module_from_spec(spec); spec.loader.exec_module(dp)
    yy, xx = np.mgrid[0:80, 0:120]

    def case(k):
        c = np.zeros((80, 120, 4), np.uint8)
        c[..., 0] = xx * 2; c[..., 1] = yy * 3; c[..., 2] = (xx + 2 * yy) % 256; c[..., 3] = 255 if fenetre else 0
        d = (yy - 40) ** 2 + (xx - 50 - 2 * k) ** 2 < 900; c[d, 3] = 255
        c[d, :3] = np.stack([255 - yy[d] * 3, 40 + xx[d] * 2, 30 + (xx[d] - 50) ** 2 // 6 + yy[d]], -1).clip(0, 255)
        return c
    a = np.zeros((160, 480, 4), np.uint8)
    for k in range(8):
        r, col = divmod(k, 4); a[r * 80:(r + 1) * 80, col * 120:(col + 1) * 120] = case(k)
    Image.fromarray(a, 'RGBA').save(tmp_path / 'planche.png')
    o = case(0)[3:77, 3:117]; f = tmp_path / 'original.png'; Image.fromarray(o, 'RGBA').save(f); s = tmp_path / 'gif'
    dp.main([str(tmp_path / 'planche.png'), str(s), '--original', 'original.png', '--grille', '4x2'] + (['--fenetre'] if fenetre else []))
    return f, s


def _reposer(monkeypatch, f, s, *options):
    monkeypatch.setattr(commun, 'appel_images', lambda *a, **k: (_ for _ in ()).throw(AssertionError("appel à l'API")))
    monkeypatch.setattr(sys, 'argv', ['animer-gif.py', str(f), str(s), '--reposer', *options]); runpy.run_path(str(SCRIPT), run_name='__main__')


# element.gif de _planche_degradee, posé par animer-gif.py avant le WebP (commit 4edc709, Pillow 13.0.0) : il ne change pas d'un octet.
GIF_AVANT = {False: '8a1ece2d568a9270eb148382ae9d348cc07cec6c536e36a57d3bb33dcb0d5746', True: 'f30f92edfe3c8efa3632cd6180ef6e1ce9a68c9073c6c970d31818b1e534c041'}


def test_reposer_garde_element_gif_a_l_octet(monkeypatch, tmp_path):
    import hashlib
    for fenetre in (False, True):
        d = tmp_path / str(fenetre); d.mkdir(); f, s = _planche_degradee(d, fenetre)
        _reposer(monkeypatch, f, s, *(['--fenetre'] if fenetre else []))
        h = hashlib.sha256((s / "element.gif").read_bytes()).hexdigest(); assert h == GIF_AVANT[fenetre], (fenetre, h)


def test_reposer_ecrit_un_webp_en_couleurs(monkeypatch, tmp_path):
    """--reposer écrit aussi element.webp : les 8 images d'element.gif, mêmes calage et cadre, calculées sur les cases en couleurs pleines
    de decouper-planche.py (les 256 couleurs du GIF font des taches sur les dégradés, Voky, 2026-12-12) ; 400 ms, en boucle ; la
    transparence de l'original gardée."""
    for fenetre in (False, True):
        d = tmp_path / str(fenetre); d.mkdir(); f, s = _planche_degradee(d, fenetre)
        _reposer(monkeypatch, f, s, *(['--fenetre'] if fenetre else []))
        w = Image.open(s / 'element.webp'); im, ms = [], []
        for k in range(w.n_frames):                                                           # la durée se lit après load()
            w.seek(k); w.load(); ms.append(w.info['duration']); im.append(np.asarray(w.convert('RGBA')).copy())
        assert len(im) == 8 and ms == [400] * 8 and w.info.get('loop', 0) == 0, (fenetre, ms)
        g = _images(s / 'element.gif')
        assert im[0].shape == g[0].shape, (fenetre, im[0].shape, g[0].shape)                    # le cadre du GIF
        assert len(np.unique(im[3][im[3][..., 3] > 0][:, :3], axis=0)) > 256, fenetre
        for a, b in zip(im, g):                                                                 # même pose : contour et couleurs proches
            assert ((a[..., 3] >= 128) != (b[..., 3] == 255)).mean() < 0.01, fenetre
            m = (a[..., 3] >= 128) & (b[..., 3] == 255)
            assert np.abs(a[..., :3].astype(int) - b[..., :3])[m].mean() < 8, fenetre
        o = np.asarray(Image.open(s / 'original.png').convert('RGBA')).astype(int)   # l'image 1, posée sur l'original : ses couleurs
        m = (o[..., 3] == 255) & (im[0][..., 3] >= 128) & (g[0][..., 3] == 255)      # pleines, plus près de lui que le GIF
        ecart = lambda x: np.abs(x[..., :3].astype(int) - o[..., :3])[m].mean()
        assert ecart(im[0]) < 0.7 * ecart(g[0]), (fenetre, ecart(im[0]), ecart(g[0]))
        if not fenetre: assert (im[0][0, 0, 3] == 0), 'transparence perdue'
