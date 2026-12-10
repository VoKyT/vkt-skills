"""Gestes de découpe des pages versés dans detourer-scene.py (2026-11-29) : chaque option sur un témoin qui reproduit le cas d'une page,
la marge transparente du fichier (commun.MARGE_FICHIER) et le refus d'une image coupée (code 1) gardés avec elle.
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_gestes_decoupe.py"""
import json, numpy as np
from scipy import ndimage as nd
from PIL import Image
import commun
from test_detourer_scene import _detourer, _hors_planches, _marge, H, W

CIEL, ORANGE = (162, 224, 245), (230, 90, 40)
yy, xx = np.mgrid[:H, :W]


def _ciel():
    p = np.zeros((H, W, 3), np.uint8); p[:] = CIEL; return p


def _alpha(tmp_path, r):
    """L'alpha de la sortie posé sur la page (0 à 255), après les gardes communes : code 0, marge du fichier à chaque bord."""
    assert r.returncode == 0, r.stdout + r.stderr
    b = json.loads(r.stdout.strip().splitlines()[-1]); f = tmp_path / 'sortie' / 'scene.png'
    M = commun.MARGE_FICHIER; assert _marge(f) == (M, M, M, M), _marge(f)
    a = np.asarray(Image.open(f))[..., 3]; al = np.zeros((H, W), int); al[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['l']] = a
    return al


def test_le_ciel_vu_a_travers_un_objet_reste_transparent(tmp_path):
    """--jours : le ciel enfermé dans un objet (entre les cordes d'un parachute, scène de Recrutez, 2026-11-29 ; le cœur d'un anneau)
    reste transparent. Sans l'option, tout trou enfermé se ferme : un reflet bleuté sur une tête, un hublot ont la teinte du ciel (signes
    de QA). Une partie claire enfermée (blanc) se ferme toujours."""
    p = _ciel(); d = np.hypot(xx - 200, yy - 150); p[(d <= 50) & (d > 25)] = ORANGE                 # anneau
    p[60:110, 40:120] = ORANGE; p[66:104, 46:114] = CIEL; p[66:104, 54:58] = ORANGE; p[66:104, 70:74] = ORANGE   # nacelle à cordes
    p[66:104, 86:90] = ORANGE; p[66:104, 102:106] = ORANGE
    p[180:230, 40:120] = ORANGE; p[188:222, 48:112] = (250, 250, 250)                               # cadre au cœur blanc
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '20,40,300,260'))
    assert (al[140:161, 190:211] == 255).all(), 'témoin : sans --jours, le trou se ferme'
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '20,40,300,260', '--jours'))
    assert (al[140:161, 190:211] == 0).all(), 'cœur de l\'anneau rempli de ciel'
    assert (al[70:100, 60:68] == 0).all() and (al[70:100, 92:100] == 0).all(), 'jours entre les cordes remplis de ciel'
    assert (al[192:218, 52:108] == 255).all(), 'partie claire enfermée perdue'


def test_plein_rend_opaque_une_partie_claire_ouverte(tmp_path):
    """--plein x0,y0,x1,y1[,r] et --plein-ovale x0,y0,x1,y1 : la partie claire d'un objet que le détoureur laisse transparente parce
    qu'elle n'est pas enfermée (grille et fenêtre de QA, tableau et toile de l'accueil, bulle au contour ouvert) devient opaque, en
    pixels de la page, dans la boîte et hors des exclusions."""
    p = _ciel(); p[60:200, 60:200] = ORANGE; p[60:190, 70:190] = (250, 250, 250)                     # fenêtre ouverte en haut
    d = np.hypot((xx - 300) / 50, (yy - 130) / 40); p[(d <= 1) & (d > 0.8)] = ORANGE; p[(d <= 0.8) & (yy > 100)] = (250, 250, 250)
    p[124:136, 244:266] = CIEL                                                                     # bulle ouverte à gauche
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '40,40,370,230', '--fermer', '0'))
    assert (al[80:180, 90:170] == 0).all() and (al[120:150, 280:320] == 0).all(), 'témoin : le détoureur seul les laisse transparentes'
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '40,40,370,230', '--fermer', '0', '--plein', '70,60,190,190,4', '--plein-ovale', '258,98,342,162',
                                    '--exclure', '40,40,100,58'))
    assert (al[62:188, 72:188] == 255).all(), 'fenêtre'
    assert (al[110:150, 270:330] == 255).all(), 'bulle'


def test_plein_poly_suit_un_triangle_sans_marches(tmp_path):
    """--plein-poly x1,y1,x2,y2,x3,y3[,…] : une partie claire ouverte en polygone (la queue triangulaire d'une bulle, mission-1 de TPO,
    2026-11-29 : quatre --plein en escalier se lisaient en marches de 5 à 6 px) ; le reste de la boîte du polygone reste transparent."""
    p = _ciel(); p[60:200, 60:200] = ORANGE; p[60:190, 70:190] = (250, 250, 250)                     # partie claire ouverte en haut
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '40,40,230,230', '--fermer', '0', '--plein-poly', '70,60,190,60,130,188'))
    assert (al[64:70, 110:150] == 255).all() and (al[150:170, 125:135] == 255).all(), 'le triangle est opaque'
    assert (al[170:188, 72:90] == 0).all() and (al[170:188, 170:188] == 0).all(), 'hors du triangle, la boîte reste transparente'


def test_retirer_ote_le_fond_colle_par_sorte(tmp_path):
    """--retirer <sorte>:x0,y0,x1,y1[,seuil] ôte dans une zone ce que le détoureur a collé à l'objet : ciel (bleu soutenu, saturation
    au-dessus du seuil : sous un bureau de QA), blanc (nuage pastel que BiRefNet joint à un personnage), fil (alpha faible loin du
    corps : contour d'un nuage), miettes (morceaux détachés de moins de seuil px), morceau:x,y (le morceau détaché qui porte ce point :
    feuille d'arbre de l'accueil). Ailleurs, rien ne change."""
    p = _ciel(); p[(xx - 150) ** 2 + (yy - 150) ** 2 <= 40 ** 2] = ORANGE
    p[140:160, 190:240] = (40, 170, 255)                                                           # ciel soutenu collé à droite
    p[185:215, 120:180] = (225, 215, 240)                                                          # nuage pastel collé dessous
    p[60:74, 250:264] = ORANGE                                                                     # miette de 196 px
    p[60:90, 300:330] = ORANGE                                                                     # morceau détaché de 900 px
    args = ['--boite', '40,40,370,260', '--birefnet']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert al[150, 220] > 200 and al[205, 150] > 200 and al[66, 256] > 200 and al[75, 315] > 200, 'témoin'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'ciel:185,130,250,170', '--retirer', 'blanc:110,180,190,220',
                                    '--retirer', 'miettes:240,50,280,80,300', '--retirer', 'morceau:315,75'))
    assert (al[142:158, 196:240] == 0).all(), 'ciel'
    assert (al[195:215, 125:175] == 0).all(), 'blanc'
    assert (al[60:74, 250:264] == 0).all() and (al[60:90, 300:330] == 0).all(), 'miettes, morceau'
    assert (al[130:170, 130:170] == 255).all(), 'le corps reste'
    p = _ciel(); p[(xx - 150) ** 2 + (yy - 150) ** 2 <= 40 ** 2] = ORANGE; p[105:106, 125:176] = ORANGE  # fil d'un pixel, 5 px au-dessus
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '40,40,370,260', '--fermer', '0'))
    assert 0 < al[105, 130] < 160, 'témoin : le fil reste, pâle'
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '40,40,370,260', '--fermer', '0', '--retirer', 'fil:120,100,180,108'))
    assert (al[105, 125:176] == 0).all() and (al[130:170, 130:170] == 255).all(), 'fil'


def test_devant_ote_la_silhouette_d_une_image_posee_devant(tmp_path):
    """--devant <image.png> (place dans <image>.json, la ligne JSON de detourer-scene.py) : la silhouette d'une image à part posée par-
    dessus au montage (fantôme d'exemple de QA, fantôme devant le portable de TPO), élargie de 2 px, sort de l'image de dessous : sinon
    elle en garde une copie fixe que le GIF du dessus laisse voir en bougeant."""
    p = _ciel(); p[80:220, 80:300] = ORANGE; d = np.hypot(xx - 120, yy - 150) <= 30; p[d] = (86, 75, 68)
    a = np.zeros((64, 64, 4), np.uint8); a[np.hypot(*np.mgrid[-31.5:32, -31.5:32]) <= 30] = (86, 75, 68, 255)
    Image.fromarray(a).save(tmp_path / 'devant.png'); json.dump(dict(x=88, y=118, l=64, h=64), open(tmp_path / 'devant.json', 'w'))
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '60,60,320,240', '--devant', str(tmp_path / 'devant.png')))
    assert (al[d] == 0).all(), 'silhouette du dessus gardée'
    assert (al[150, 155:297] == 255).all() and (al[90:110, 82:297] == 255).all(), 'le dessous reste'


def test_disque_recoupe_une_icone_ronde_a_sa_pastille(tmp_path):
    """--disque : une icône ronde posée sur un panneau peint (questions de QA) sort avec le bas du panneau joint par le détoureur ; elle
    se recoupe au disque de sa pastille colorée (pixels saturés), plus 3 px d'ombre douce."""
    p = _ciel(); p[170:200, 100:260] = (200, 190, 215); p[(xx - 150) ** 2 + (yy - 150) ** 2 <= 30 ** 2] = (40, 90, 230)
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '80,100,280,220', '--birefnet'))
    assert al[190, 240] > 200, 'témoin : le panneau entre'
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '80,100,280,220', '--birefnet', '--disque'))
    assert (al[(np.hypot(xx - 150, yy - 150) > 34)] == 0).all() and (al[(np.hypot(xx - 150, yy - 150) <= 28)] == 255).all()


def test_fond_aplat_detoure_une_icone_sur_une_pastille_saturee(tmp_path):
    """--fond aplat : le fond est l'aplat uni du pourtour de la boîte (calendrier blanc sur la pastille bleue du TJM, Product Engineer) ;
    --fond verre y voyait l'aplat saturé entier comme scène (alpha 1 sur toute la boîte, 2026-11-27)."""
    p = _ciel(); p[60:240, 60:340] = (40, 120, 230); p[120:180, 170:230] = (250, 250, 250); p[130:140, 180:220] = (230, 60, 60)
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--fond', 'aplat', '--boite', '100,90,300,210'))
    assert (al[121:179, 171:229] == 255).all() and al[100, 110] == 0 and al[200, 290] == 0


GESTES = [['--plein', '150,150,250,200'], ['--plein-ovale', '150,150,250,200'], ['--retirer', 'miettes:100,40,300,260,50'],
          ['--retirer', 'fil:100,40,300,260'], ['--retirer', 'ciel:100,40,300,260'], ['--retirer', 'blanc:100,40,300,260'], ['--disque'],
          ['--birefnet'], ['--jours'], ['--remplir', '130,230'], ['--nuage'], ['--devant', 'DEVANT'], ['--retirer', 'morceau:119,147']]


import pytest


@pytest.mark.parametrize('geste', GESTES, ids=lambda g: ' '.join(g))
def test_les_gestes_gardent_le_refus_d_une_image_coupee(tmp_path, geste):
    """Chaque geste garde le refus d'une image coupée, sans rien écrire : par le haut de la boîte, par le bas d'une exclusion, et (fond
    verre) par le bord du panneau que le personnage traverse."""
    p = _ciel(); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = ORANGE
    p[220:240, 120:140] = (60, 60, 90); p[224:236, 124:136] = (250, 250, 252)                       # un carré blanc encadré (--remplir)
    morceau = lambda q: q.__setitem__((slice(140, 155), slice(112, 127)), ORANGE)                  # un morceau détaché (--retirer morceau)
    morceau(p)
    if geste[0] == '--devant':                                                                     # une image posée par-dessus, 4 × 4
        Image.fromarray(np.full((4, 4, 4), 255, np.uint8)).save(tmp_path / 'devant.png')
        json.dump(dict(x=104, y=124, l=4, h=4), open(tmp_path / 'devant.json', 'w')); geste = ['--devant', str(tmp_path / 'devant.png')]
    for args, attendu in ((['--boite', '100,120,300,260'], 'coupée : haut'),
                          (['--boite', '100,40,300,260', '--exclure', '50,0,350,130'], 'exclusion 1, bas')):
        r = _detourer(tmp_path, p, *args, *geste)
        assert r.returncode == 1 and attendu in r.stdout, (args, r.stdout + r.stderr)
        assert _hors_planches(tmp_path / 'sortie') == []
    if geste[0] in ('--jours', '--remplir'): return                                                 # fond ciel ; carré hors du panneau
    v = p.copy(); v[20:170] = (245, 222, 232); v[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = ORANGE   # panneau au-dessus de y 170
    morceau(v)
    r = _detourer(tmp_path, v, '--fond', 'verre', '--verre', '20,20,380,170', '--boite', '100,40,300,260', *geste)
    assert r.returncode == 1 and 'verre, bas' in r.stdout, r.stdout + r.stderr
    assert _hors_planches(tmp_path / 'sortie') == []


def test_un_retrait_de_couleur_ne_tranche_pas_un_personnage(tmp_path):
    """--retirer blanc|ciel ne prend que la couleur reliée au fond (hors de la silhouette) : le ventre blanc d'un personnage violet reste ;
    un personnage tout entier de la couleur (gris clair), que la zone couperait en deux, sort en code 1 (« retrait 1, droite »), sans
    rien écrire (sondes de la revue, 2026-11-29)."""
    p = _ciel(); d = np.hypot(xx - 200, yy - 150); p[d <= 50] = (120, 60, 200); p[d <= 35] = (240, 240, 244)
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '100,60,300,240', '--retirer', 'blanc:100,60,200,240'))
    assert (al[d <= 33] == 255).all(), 'ventre retiré'
    p = _ciel(); p[d <= 50] = (200, 200, 205)                                                      # gris : vu par BiRefNet seul
    r = _detourer(tmp_path / 'b', p, '--boite', '100,60,300,240', '--birefnet', '--retirer', 'blanc:100,60,200,240')
    assert r.returncode == 1 and 'retrait 1, droite' in r.stdout, r.stdout + r.stderr
    assert _hors_planches(tmp_path / 'b' / 'sortie') == []


def test_la_garde_voit_le_nuage_relie_hors_de_la_boite(tmp_path, monkeypatch):
    """Le contrôle voit ce que l'image garderait avec une boîte plus grande, --nuage compris : une boîte qui traverse le nuage relié
    sort en code 1 (sonde de la revue : code 0, 58 rangées opaques coupées net)."""
    p = _ciel(); p[20:280, 20:380] = (245, 222, 232); p[170:230, 90:310] = (226, 214, 246)
    p[(xx - 160) ** 2 + (yy - 130) ** 2 <= 45 ** 2] = ORANGE
    monkeypatch.setenv('FAUX_CIEL', '226,214,246')                                                 # BiRefNet ne voit pas le nuage
    r = _detourer(tmp_path, p, '--fond', 'verre', '--verre', '20,20,380,280', '--boite', '70,60,250,250', '--nuage')
    assert r.returncode == 1 and 'droite' in r.stdout, r.stdout + r.stderr


def test_fond_carte_laisse_le_nuage_de_la_carte_et_garde_la_scene(tmp_path):
    """--fond carte : le nuage pastel d'une carte de l'accueil, peint en bosses (clair au centre, ombré au bord), est le fond ; le verre
    lisse le prenait pour la scène, qui sortait à demi transparente tout autour ou coupée (cartes Projets, Recrutez, Photo, 2026-11-29).
    Le fond est la palette du nuage relevée hors de la boîte ; un tableau blanc encadré, enfermé, reste."""
    p = _ciel(); d = np.hypot((xx - 200) / 180, (yy - 150) / 130)
    t = np.clip(1 - d, 0, 1); carte = d <= 1
    p[carte] = np.stack([255 - 25 * (1 - t), 246 - 40 * (1 - t), 200 - 70 * (1 - t)], -1)[carte].astype(np.uint8)   # jaune pâle en bosses
    for cx in (120, 200, 280): b = np.hypot(xx - cx, yy - 60) <= 30; p[b] = (250, 238, 185)
    p[(xx - 150) ** 2 + (yy - 160) ** 2 <= 30 ** 2] = (86, 75, 68)                                 # un fantôme
    p[120:190, 210:300] = (60, 60, 90); p[126:184, 216:294] = (250, 250, 252)                       # un tableau blanc encadré
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--fond', 'carte', '--verre', '20,20,380,280', '--boite', '100,100,320,210'))
    assert (al[(xx - 150) ** 2 + (yy - 160) ** 2 <= 27 ** 2] == 255).all(), 'fantôme'
    assert (al[128:182, 218:292] == 255).all(), 'tableau'
    assert al[200, 110] == 0 and al[110, 260] == 0 and al[205, 300] == 0, 'nuage de la carte gardé'


def test_remplir_ferme_une_bulle_a_lobes_depuis_un_point(tmp_path):
    """--remplir x,y[,r] : le clair d'un tenant avec ce point, fermé de r px (3), devient opaque en pixels de la page : une bulle de
    pensée a des lobes, pas une ellipse (comparatif-fantome de QA). S'il fuit jusqu'au bord de la boîte, refus (code 2)."""
    p = _ciel(); bulle = np.zeros((H, W), bool)
    for cx, cy, r in ((200, 150, 45), (160, 130, 30), (240, 130, 30), (200, 105, 30)): bulle |= np.hypot(xx - cx, yy - cy) <= r
    p[bulle] = (90, 80, 110); inner = nd.binary_erosion(bulle, iterations=4); p[inner] = (252, 250, 255)
    p[126:134, 263:273] = (252, 250, 255); p[110:150, 273:300] = (252, 250, 255)                   # contour ouvert (8 px) sur un nuage blanc
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '100,50,300,220', '--fermer', '0'))
    assert al[150, 200] == 0, 'témoin : la bulle sort vide'
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '100,50,300,220', '--fermer', '0', '--remplir', '200,150,5'))
    attendu = nd.binary_erosion(inner, iterations=2); attendu[120:140, 258:275] = False               # hors de l'ouverture
    assert (al[attendu] == 255).all(), 'bulle'
    r = _detourer(tmp_path, p, '--boite', '100,50,300,220', '--fermer', '0', '--remplir', '200,150,1')
    assert r.returncode == 2 and 'remplir' in r.stderr, r.stdout + r.stderr


def test_l_anneau_d_un_trou_ferme_suit_le_trou(tmp_path):
    """Un trou enfermé passe à l'alpha 1 ; l'anneau de pixels mi-transparents autour de lui aussi (cadre-1 du Product Engineer : 361 px
    restaient entre 0,5 et 0,95 au bord des carrés)."""
    p = _ciel(); p[60:240, 60:340] = (40, 120, 230); p[100:200, 140:260] = (250, 250, 250); p[130:170, 180:220] = (40, 120, 230)
    p[129, 180:220] = p[170, 180:220] = (85, 150, 235)                                             # bord adouci du carré
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--fond', 'aplat', '--boite', '100,80,300,220'))
    assert (al[101:199, 141:259] == 255).all(), 'anneau mi-transparent'


def test_plein_ne_sort_pas_du_panneau(tmp_path):
    """--plein se borne au panneau (--verre) comme à la boîte : en fond verre, il rendait opaque la page hors du panneau."""
    p = _ciel(); p[20:200, 20:380] = (245, 222, 232); p[(xx - 200) ** 2 + (yy - 120) ** 2 <= 40 ** 2] = ORANGE
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--fond', 'verre', '--verre', '20,20,380,200', '--boite', '100,40,300,260',
                                    '--plein', '120,150,280,250', '--coupe-permise', 'scene:verre, bas=essai'))
    assert (al[205:250, 120:280] == 0).all(), 'plein hors du panneau'


def test_nuage_rend_a_la_scene_le_nuage_pastel_relie_sur_un_verre_pastel(tmp_path):
    """--nuage (fond verre) : le nuage lavande où s'assoit un personnage, sur un verre rose clair, s'écarte du verre de 10 à 25 : à
    moitié transparent par le calcul, invisible à BiRefNet (carte Product Manager de Recrutez, lobe gauche ; PE et TPO). Le nuage
    (commun.nuage, à 6 au moins du verre) d'un tenant avec le cœur de la scène y entre, opaque ; un nuage détaché et le verre restent
    dehors."""
    p = _ciel(); p[20:280, 20:380] = (245, 222, 232)                                                # verre rose clair
    p[170:230, 90:310] = (226, 214, 246); p[(xx - 200) ** 2 + (yy - 130) ** 2 <= 45 ** 2] = ORANGE   # nuage sous le personnage
    p[40:70, 300:360] = (226, 214, 246)                                                            # nuage détaché
    args = ['--fond', 'verre', '--verre', '20,20,380,280', '--boite', '70,60,330,250']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert al[200, 120] < 128, 'témoin : le nuage reste à moitié transparent'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--nuage'))
    assert (al[175:225, 95:305] == 255).all(), 'nuage relié'
    assert al[100, 90] == 0 and al[240, 200] == 0, 'le verre reste dehors'


def test_nuage_relie_garde_ses_plis(tmp_path):
    """Les plis d'un nuage (lignes lavande plus foncées, hors de commun.nuage) ne le trouent pas : sur la carte Product Manager, --nuage
    laissait des fils transparents dans le lobe (2026-11-29)."""
    p = _ciel(); p[20:280, 20:380] = (245, 222, 232)
    p[170:230, 90:310] = (226, 214, 246); p[200:202, 100:300] = (243, 212, 230)                   # un pli rosé (ni nuage ni scène)
    p[(xx - 200) ** 2 + (yy - 130) ** 2 <= 45 ** 2] = ORANGE
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--fond', 'verre', '--verre', '20,20,380,280', '--boite', '70,60,330,250', '--nuage'))
    assert (al[175:225, 95:305] == 255).all(), 'pli transparent dans le nuage'


def test_le_ciel_sous_une_voile_couleur_nuage_reste_transparent(tmp_path):
    """La voile du parachute de Recrutez est lavande, couleur de nuage : le calcul la range au fond, BiRefNet la rend ; le ciel entre
    ses cordes n'était donc enfermé que dans l'image finale, et se remplissait (2026-11-29). Le ciel enfermé dans la silhouette finale
    reste transparent."""
    p = _ciel(); p[60:80, 40:200] = (225, 215, 240)                                                # voile couleur nuage
    for x in (40, 80, 120, 160, 196): p[80:150, x:x + 4] = ORANGE                                   # cordes
    p[150:200, 40:200] = ORANGE                                                                    # le personnage sous la voile
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '20,40,260,240', '--birefnet', '--jours'))
    assert (al[60:80, 50:190] == 255).all(), 'la voile'
    assert (al[90:140, 50:76] == 0).all() and (al[90:140, 130:156] == 0).all(), 'ciel entre les cordes rempli'


def test_un_reflet_bleute_enferme_reste_sans_jours(tmp_path):
    """Par défaut, le reflet bleuté enfermé dans le corps d'un fantôme (203, 210, 239 : teinte du ciel, signes de QA) reste opaque ;
    --jours le retirerait, d'où l'option."""
    p = _ciel(); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 60 ** 2] = (86, 75, 68)
    p[(((xx - 185) / 25) ** 2 + ((yy - 120) / 10) ** 2) <= 1] = (203, 210, 239)
    al = _alpha(tmp_path, _detourer(tmp_path, p, '--boite', '100,60,300,240'))
    assert (al[115:126, 170:200] == 255).all(), 'reflet percé'


def test_la_planche_d_un_retrait_marque_la_partie_retiree(tmp_path):
    """La planche d'un retrait qui coupe marque en violet ce que le retrait a ôté (l'élément vu se calcule après lui : sans marque, la
    moitié retirée ne se voyait pas)."""
    p = _ciel(); p[np.hypot(xx - 200, yy - 150) <= 50] = (200, 200, 205)
    r = _detourer(tmp_path, p, '--boite', '100,60,300,240', '--birefnet', '--retirer', 'blanc:100,60,200,240')
    assert r.returncode == 1, r.stdout + r.stderr
    a = np.asarray(Image.open(tmp_path / 'sortie' / 'scene-coupe-retrait-1-droite.png').convert('RGB')).astype(int)
    assert ((a[..., 0] > 150) & (a[..., 1] < 60) & (a[..., 2] > 150)).sum() > 50, 'la partie retirée n\'est pas marquée'


def test_un_passage_efface_les_planches_d_avant(tmp_path):
    """Un passage efface les planches de coupe de sa sortie avant d'écrire les siennes : celles d'un passage refusé ne restent pas à côté
    d'une image réussie."""
    p = _ciel(); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = ORANGE
    assert _detourer(tmp_path, p, '--boite', '100,120,300,260').returncode == 1
    assert (tmp_path / 'sortie' / 'scene-coupe-haut.png').exists()
    assert _detourer(tmp_path, p, '--boite', '100,40,300,260').returncode == 0
    assert not list((tmp_path / 'sortie').glob('scene-coupe-*.png'))


def test_un_passage_sans_rien_de_detoure_efface_aussi_les_planches(tmp_path):
    """Même un passage qui ne détoure rien efface les planches d'avant : elles ne disent plus rien de la sortie (relecture de 8f8838c)."""
    p = _ciel(); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = ORANGE
    assert _detourer(tmp_path, p, '--boite', '100,120,300,260').returncode == 1
    assert (tmp_path / 'sortie' / 'scene-coupe-haut.png').exists()
    r = _detourer(tmp_path, _ciel(), '--boite', '100,120,300,260')
    assert r.returncode != 0 and 'rien de détouré' in r.stderr, r.stderr
    assert not list((tmp_path / 'sortie').glob('scene-coupe-*.png'))


def test_un_nom_a_crochets_efface_ses_planches(tmp_path):
    """Le nom de la sortie entre dans le motif d'effacement tel quel : des crochets n'en font pas une classe de caractères."""
    p = _ciel(); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 50 ** 2] = ORANGE
    assert _detourer(tmp_path, p, '--boite', '100,120,300,260', sortie='a[1].png').returncode == 1
    assert (tmp_path / 'sortie' / 'a[1]-coupe-haut.png').exists()
    assert _detourer(tmp_path, p, '--boite', '100,40,300,260', sortie='a[1].png').returncode == 0
    assert not list(f for f in (tmp_path / 'sortie').iterdir() if '-coupe-' in f.name)


def test_un_cote_permis_compte_ses_segments(tmp_path):
    """Une permission vaut pour un côté entier : deux coupes sur le même bord (un voisin en haut, un personnage en bas) passeraient sous
    une seule raison. stderr dit le nombre de segments coupés du côté permis, et la planche les numérote."""
    p = _ciel(); p[(xx - 300) ** 2 + (yy - 80) ** 2 <= 30 ** 2] = ORANGE; p[(xx - 300) ** 2 + (yy - 220) ** 2 <= 30 ** 2] = ORANGE
    p[60:240, 200:300] = ORANGE
    r = _detourer(tmp_path, p, '--boite', '100,20,300,280', '--coupe-permise', 'scene:droite=voisin')
    assert r.returncode == 0, r.stdout + r.stderr
    assert 'droite : 2 segments coupés' in r.stderr, r.stderr


def test_retirer_blanc_ote_la_lueur_qui_borde_un_jour(tmp_path):
    """Les jours vidés par --jours sont du fond pour --retirer ciel|blanc : la lueur blanche qui borde le ciel entre les cordes (fantôme
    volant de Recrutez, 2 611 px enfermés entre les cordes, le dôme et la tête, 2026-11-29) part avec le retrait ; elle ne touchait pas
    le dehors, et restait. La voile couleur nuage, hors de la zone, reste."""
    p = _ciel(); p[60:80, 40:200] = (225, 215, 240)                                                # voile couleur nuage
    for x in (40, 80, 120, 160, 196):
        p[80:150, x:x + 4] = ORANGE                                                                # cordes
        if x < 196: p[86:146, x + 4:x + 7] = (250, 250, 252)                                       # lueur le long de chaque corde
    p[150:200, 40:200] = ORANGE
    args = ['--boite', '20,40,260,240', '--birefnet', '--jours']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[90:140, 84:87] == 255).all(), 'témoin : la lueur enfermée reste'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'blanc:30,83,250,149'))
    assert (al[88:144, 84:87] == 0).all() and (al[88:144, 124:127] == 0).all(), 'lueur au bord d\'un jour gardée'
    assert (al[60:80, 50:190] == 255).all() and (al[150:200, 50:190] == 255).all(), 'voile ou personnage retirés'


def test_retirer_nuage_ote_le_nuage_et_garde_le_lisere_de_l_objet(tmp_path):
    """--retirer nuage:zone : le nuage teinté (lavande, commun.clair_hsv) relié au fond part, et son blanc pur s'il ne touche pas l'objet ;
    le liseré blanc d'un objet (haut du socle d'un portable, exemple de TPO, 2026-11-29), d'un tenant avec le nuage, reste. --retirer
    blanc prenait le liseré avec le nuage et refusait le bord de la zone qu'il traverse (« retrait 1, droite »)."""
    p = _ciel(); p[150:190, 60:300] = (250, 210, 90); p[146:150, 60:300] = (244, 246, 248)         # socle jaune, liseré blanc
    p[112:146, 40:200] = (225, 215, 240); p[124:132, 90:104] = (244, 245, 247)                      # nuage lavande, reflet blanc pur
    args = ['--boite', '20,100,320,220', '--birefnet']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[116:142, 50:190] > 200).all(), 'témoin : le nuage entre'
    r = _detourer(tmp_path / 'b', p, *args, '--retirer', 'blanc:30,106,200,150')
    assert r.returncode == 1 and 'retrait 1, droite' in r.stdout, 'témoin : blanc prend le liseré\n' + r.stdout + r.stderr
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'nuage:30,106,200,150'))
    assert (al[112:144, 40:200] == 0).all(), 'nuage ou reflet gardés'
    assert (al[147:149, 62:298] == 255).all() and (al[152:188, 62:298] == 255).all(), 'liseré ou socle retirés'


def test_retirer_nuage_garde_un_objet_de_sa_couleur_ouvert_par_une_fente(tmp_path):
    """Un objet couleur de nuage qui ne touche le fond que par une fente (écran lavande du portable de TPO : 2 px de contact pour 445 411,
    par une encoche de son cadre, 2026-11-29) n'est pas du nuage : il reste ; le nuage, qui borde le fond, part."""
    p = _ciel(); p[60:200, 120:330] = (250, 210, 90); p[70:190, 130:320] = (232, 226, 248)           # cadre jaune, écran lavande
    p[60:70, 200:202] = (232, 226, 248)                                                            # fente de 2 px vers le dehors
    p[190:230, 40:120] = (225, 215, 240)                                                           # nuage collé au cadre
    args = ['--boite', '20,40,360,260', '--birefnet']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[72:188, 132:318] == 255).all() and (al[192:228, 42:118] == 255).all(), 'témoin : écran et nuage entrent'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'nuage:20,40,360,260'))
    assert (al[72:188, 132:318] == 255).all(), 'écran retiré par sa fente'
    assert (al[192:228, 42:118] == 0).all(), 'nuage gardé'


def test_la_garde_retire_du_controle_ce_que_retirent_devant_et_retirer(tmp_path):
    """Le contrôle de coupe voit l'élément comme l'image le garde : sans la silhouette d'une image posée devant (--devant : le fantôme
    de l'exemple de TPO, qui déborde à gauche de la boîte) ni ce que les retraits ôtent, zone prolongée de commun.ELARGIR px au-delà
    d'un bord de la boîte qu'elle touche (le nuage sous le socle, qui continue sous le bas de la boîte). Un personnage tranché par la
    boîte reste refusé."""
    p = _ciel(); p[120:238, 102:330] = (250, 210, 90)                                              # socle, au ras du bas de la boîte
    p[238:280, 150:300] = (225, 215, 240)                                                          # nuage sous lui, au-delà du bas
    d = np.hypot(xx - 100, yy - 160) <= 30; p[d] = (86, 75, 68)                                     # fantôme posé devant, à cheval
    a = np.zeros((80, 80, 4), np.uint8); a[np.hypot(*np.mgrid[-39.5:40, -39.5:40]) <= 30] = (86, 75, 68, 255)
    Image.fromarray(a).save(tmp_path / 'devant.png'); json.dump(dict(x=60, y=120, l=80, h=80), open(tmp_path / 'devant.json', 'w'))
    args = ['--boite', '100,80,360,240', '--birefnet', '--devant', str(tmp_path / 'devant.png'), '--retirer', 'nuage:100,80,360,240']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[125:235, 140:325] == 255).all() and (al[d] == 0).all()
    p[60:120, 200:240] = ORANGE                                                                    # un personnage que la boîte tranche
    r = _detourer(tmp_path / 'b', p, *args)
    assert r.returncode == 1 and 'coupée : haut' in r.stdout, r.stdout + r.stderr


def test_retirer_verre_ote_le_verre_que_birefnet_joint(tmp_path):
    """--retirer verre:zone[,seuil] (fond verre, aplat ou carte) : ce qui est à moins du seuil (10 : le seuil bas du fond verre) du fond
    estimé et relié au dehors part ; BiRefNet y joint des pans du verre (mission-1 de TPO : colonnes de verre, bloc lavande sous une bulle,
    2026-11-29). Le personnage reste."""
    p = _ciel(); p[20:280, 20:380] = (245, 222, 232); p[(xx - 200) ** 2 + (yy - 150) ** 2 <= 40 ** 2] = ORANGE
    args = ['--fond', 'verre', '--verre', '20,20,380,280', '--boite', '120,80,280,220', '--birefnet']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[90:100, 130:270] > 127).all(), 'témoin : le verre entre'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'verre:120,80,280,220'))
    assert (al[90:100, 130:270] == 0).all() and (al[200:215, 130:270] == 0).all(), 'verre gardé'
    assert (al[(xx - 200) ** 2 + (yy - 150) ** 2 <= 36 ** 2] == 255).all(), 'personnage retiré'
    r = _detourer(tmp_path / 'b', p, '--boite', '120,80,280,220', '--retirer', 'verre:120,80,280,220')
    assert r.returncode == 2 and 'verre' in r.stderr, 'fond ciel : pas de verre estimé\n' + r.stderr


def test_retirer_nuage_ote_aussi_son_bord_pale(tmp_path):
    """Le bord pâle d'un nuage sur un verre (alpha sous 0,5 : il s'écarte peu du verre) part avec le nuage d'un tenant avec lui : mission-1
    de TPO gardait 10 564 px de voile lavande autour du nuage retiré (2026-11-29)."""
    p = _ciel(); p[20:280, 20:380] = (245, 222, 232); p[(xx - 160) ** 2 + (yy - 120) ** 2 <= 36 ** 2] = ORANGE
    p[170:250, 60:340] = (230, 214, 244); p[180:240, 70:330] = (210, 196, 246)                     # nuage lavande, bord pâle
    args = ['--fond', 'verre', '--verre', '20,20,380,280', '--boite', '40,60,360,270']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[172:178, 80:320] > 0).all() and (al[172:178, 80:320] < 128).all(), 'témoin : le bord pâle entre à moitié'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'nuage:40,60,360,270'))
    assert (al[165:255, 55:345] == 0).all(), 'nuage ou bord pâle gardés'
    assert (al[(xx - 160) ** 2 + (yy - 120) ** 2 <= 32 ** 2] == 255).all(), 'personnage retiré'


def test_un_retrait_ne_reprend_pas_ce_que_plein_et_remplir_rendent_opaque(tmp_path):
    """--plein, --plein-ovale et --remplir déclarent une partie de l'objet : aucun retrait ne la reprend. La bulle blanche au cœur de
    mission-1 (TPO), rendue opaque par --plein, partait avec --retirer nuage, de sa couleur et posée sur le nuage (2026-11-29)."""
    p = _ciel(); p[20:280, 20:380] = (245, 222, 232); p[(xx - 120) ** 2 + (yy - 120) ** 2 <= 30 ** 2] = ORANGE
    p[200:260, 40:360] = (210, 196, 246)                                                           # nuage
    p[150:205, 220:320] = (232, 226, 250); p[170:185, 262:278] = (240, 60, 150)                     # bulle lavande posée dessus, cœur
    args = ['--fond', 'verre', '--verre', '20,20,380,280', '--boite', '30,60,370,270', '--plein', '220,150,320,205,8']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--retirer', 'nuage:30,60,370,270'))
    assert (al[154:201, 224:316] == 255).all(), 'bulle reprise par le retrait'
    assert (al[210:255, 45:200] == 0).all(), 'nuage gardé'


def test_jours_sur_une_zone_vide_la_poche_et_garde_la_lentille(tmp_path):
    """--jours x0,y0,x1,y1 : seul le ciel enfermé d'un tenant avec la zone reste transparent. La poche de ciel entre une loupe et un
    panneau (comparatif-fantome du Product Engineer, 2026-11-29) se vide ; la lentille de la loupe, de teinte ciel, reste opaque :
    --jours sans zone la perçait, et sans --jours la poche se remplissait."""
    p = _ciel(); p[40:60, 20:280] = ORANGE; p[220:240, 20:280] = ORANGE; p[40:240, 20:40] = ORANGE; p[40:240, 240:280] = ORANGE   # cadre
    d = np.hypot(xx - 110, yy - 140); p[(d <= 50) & (d > 38)] = (40, 110, 230); p[d <= 38] = (190, 220, 250)   # loupe, lentille
    poche = (xx >= 170) & (xx < 236) & (yy >= 64) & (yy < 216) & (d > 54)
    args = ['--boite', '10,30,290,250']
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args))
    assert (al[poche] == 255).all() and (al[d <= 34] == 255).all(), 'témoin : poche et lentille remplies'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--jours'))
    assert (al[d <= 34] == 0).all(), 'témoin : --jours sans zone perce la lentille'
    al = _alpha(tmp_path, _detourer(tmp_path, p, *args, '--jours', '190,120,220,160'))
    assert (al[poche] == 0).all(), 'poche remplie'
    assert (al[d <= 36] == 255).all(), 'lentille percée'


def test_un_retrait_qui_prend_un_objet_entier_sort_en_code_1(tmp_path):
    """--retirer ciel|blanc : un morceau retiré qui ne touche le fond (dehors ou jour vidé) que sur moins de 10 % de son aire
    (commun.CONTACT_OBJET) est un objet, pas du fond collé : code 1, « retrait 1, objet », planche ; --coupe-permise le garde retiré.
    Une partie blanche d'un personnage au bord d'un jour, dans la zone, partait sans code 1 (relecture de la correction 5)."""
    p = _ciel(); p[60:200, 60:220] = ORANGE; p[100:140, 90:110] = CIEL                              # corps, jour enfermé
    p[90:150, 110:170] = (250, 250, 252)                                                           # partie blanche au bord du jour
    args = ['--boite', '40,40,260,240', '--jours', '--retirer', 'blanc:70,70,210,190']
    r = _detourer(tmp_path, p, *args)
    assert r.returncode == 1 and 'retrait 1, objet' in r.stdout, r.stdout + r.stderr
    assert (tmp_path / 'sortie' / 'scene-coupe-retrait-1-objet.png').exists() and _hors_planches(tmp_path / 'sortie') == []
    al = _alpha(tmp_path / 'b', _detourer(tmp_path / 'b', p, *args, '--coupe-permise', 'scene:retrait 1, objet=essai'))
    assert (al[95:145, 115:165] == 0).all(), 'la permission ne retire pas'
