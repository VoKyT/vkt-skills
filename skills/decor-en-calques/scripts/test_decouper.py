"""Tests de decouper.py qui ne demandent pas le détoureur (rembg n'est chargé que s'il y a une zone à détourer).
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_decouper.py"""
import json, os, subprocess, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'decouper.py')


def test_aucune_zone_fait_zero_calque_et_les_trous_de_l_interface(tmp_path):
    """Tous les éléments de l'inventaire ignorés (ou grands) : zéro calque, pas une erreur. trous.png porte l'interface élargie de la
    marge, calques.json est vide, fixes.json garde les éléments laissés au fond (Product Engineer et accueil s'arrêtaient en code 2,
    « aucune zone », avant trous.png, 2026-11-27)."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[150:200, 200:260] = (230, 90, 40)   # un élément, ignoré
    Image.fromarray(p).save(tmp_path / 'page.png')
    et = np.zeros((H, W), np.int16); et[150:200, 200:260] = 1
    np.savez(tmp_path / 'inventaire.npz', etiquettes=et, noms=np.array(['e01']))
    json.dump([dict(nom='e01', taille='petit', x=200, y=150, l=60, h=50, zone='160,110,300,240')], open(tmp_path / 'inventaire.json', 'w'))
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / 'sortie'), '--inventaire',
                        str(tmp_path / 'inventaire.json'), '--ignorer', 'e01', '--ui', '20,20,120,60'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    s = tmp_path / 'sortie'
    assert json.load(open(s / 'calques.json')) == {}
    assert json.load(open(s / 'fixes.json')) == {'e01': dict(x=200, y=150, l=60, h=50, ignore=True)}
    trous = np.asarray(Image.open(s / 'trous.png'))[..., 3] < 128
    ui = np.zeros((H, W), bool); ui[20:61, 20:121] = True
    assert (trous == nd.binary_dilation(ui, iterations=12)).all()


FAUX_REMBG = '''"""Faux rembg pour les tests : le masque d'un objet est ce qui n'a pas la couleur du ciel (#a2e0f5, ou FAUX_CIEL « r,g,b » en plus) ;
il rate le rose vif et le blanc."""
import os, numpy as np
from PIL import Image
def new_session(nom, **k): return nom
def remove(image, session=None, only_mask=True):
    a = np.asarray(image.convert('RGB')).astype(int)
    fond = (np.abs(a - (162, 224, 245)).sum(-1) < 30) | (np.abs(a - (255, 105, 180)).sum(-1) < 30) | (a.min(-1) >= 245)   # il rate le
    # rose vif et le blanc, comme BiRefNet
    if os.environ.get('FAUX_CIEL'): fond |= np.abs(a - tuple(int(v) for v in os.environ['FAUX_CIEL'].split(','))).sum(-1) < 30
    return Image.fromarray(np.where(fond, 0, 255).astype(np.uint8))
'''


def _decouper(tmp_path, page, *args, ciel=None):
    """decouper.py lancé avec un faux détoureur (FAUX_REMBG) : la suite n'a pas BiRefNet. ciel : (r, g, b) d'un ciel autre que #a2e0f5."""
    faux = tmp_path / 'faux'; (faux / 'rembg').mkdir(parents=True, exist_ok=True); (faux / 'rembg' / '__init__.py').write_text(FAUX_REMBG)
    Image.fromarray(page).save(tmp_path / 'page.png')
    env = dict(os.environ, PYTHONPATH=str(faux) + os.pathsep + os.environ.get('PYTHONPATH', ''))
    if ciel: env['FAUX_CIEL'] = ','.join(map(str, ciel))
    return subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / 'sortie'), *args], capture_output=True, text=True, env=env)


def test_une_image_a_part_plus_large_que_75_pour_cent_se_decoupe(tmp_path):
    """Une zone nommée par --zone est une image à part : découpée quelle que soit sa largeur. La règle des grands groupes (plus de 75 %
    de la largeur : au fond, fixe) vaut pour les calques de l'inventaire (Projets, scène de 79 % de la largeur, 2026-11-27)."""
    H, W = 240, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[80:160, 30:370] = (230, 90, 40)       # 85 % de la largeur
    r = _decouper(tmp_path, p, '--zone', 'scene=20,70,380,170')
    assert r.returncode == 0, r.stdout + r.stderr
    info = json.load(open(tmp_path / 'sortie' / 'calques.json'))
    assert 'scene' in info and info['scene']['l'] >= 330, info
    assert (tmp_path / 'sortie' / 'calque-scene.png').exists()


def test_effacer_repeint_l_element_et_ignorer_le_garde(tmp_path):
    """Deux listes : --ignorer garde l'élément au fond, tel quel, hors des trous ; --effacer l'élimine (hors sujet, sans personnage,
    château) : il entre dans les trous avec la marge, pour se repeindre (« Votre logiciel » posait des boîtes de repeint à la main dans
    interface.json, 2026-11-27). L'analyseur ne compte ni l'un ni l'autre comme un oubli (fixes.json, marqués ignore ou efface)."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[150:200, 200:260] = (230, 90, 40); p[40:80, 40:90] = (60, 160, 60)
    et = np.zeros((H, W), np.int16); et[150:200, 200:260] = 1; et[40:80, 40:90] = 2
    np.savez(tmp_path / 'inventaire.npz', etiquettes=et, noms=np.array(['e01', 'e02']))
    json.dump([dict(nom='e01', taille='petit', x=200, y=150, l=60, h=50, zone='160,110,300,240'),
               dict(nom='e02', taille='petit', x=40, y=40, l=50, h=40, zone='0,0,130,120')], open(tmp_path / 'inventaire.json', 'w'))
    r = _decouper(tmp_path, p, '--inventaire', str(tmp_path / 'inventaire.json'), '--ignorer', 'e02', '--effacer', 'e01')
    assert r.returncode == 0, r.stdout + r.stderr
    s = tmp_path / 'sortie'
    assert json.load(open(s / 'calques.json')) == {}
    assert json.load(open(s / 'fixes.json')) == {'e01': dict(x=200, y=150, l=60, h=50, efface=True), 'e02': dict(x=40, y=40, l=50, h=40, ignore=True)}
    trous = np.asarray(Image.open(s / 'trous.png'))[..., 3] < 128
    assert (trous == nd.binary_dilation(et == 1, iterations=12)).all()      # e01 repeint avec sa marge, e02 gardé au pixel


def test_un_trou_du_corps_de_moins_de_20_px_le_complete(tmp_path):
    """Un trou rose de 16 px dans une joue, que le détoureur rate, était écarté comme bruit du contour (moins de 20 px) : le calque
    sortait percé (e04 de Projets, 2026-11-27). Enfermé dans le calque, il le complète quelle que soit sa taille."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[80:160, 100:200] = (230, 90, 40); p[118:122, 148:152] = (255, 105, 180)
    r = _decouper(tmp_path, p, '--zone', 'perso=60,40,240,200')
    assert r.returncode == 0, r.stdout + r.stderr
    b = json.load(open(tmp_path / 'sortie' / 'calques.json'))['perso']
    al = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-perso.png'))[..., 3]
    assert (al[118 - b['y']:122 - b['y'], 148 - b['x']:152 - b['x']] > 128).all()


def test_une_image_a_part_garde_son_papier_blanc_et_laisse_voir_le_ciel(tmp_path):
    """Image à part (--zone) : le papier blanc d'un porte-bloc, enfermé dans le cadre, que le détoureur rate, revient au calque
    (« Votre logiciel sur mesure » : papier à l'alpha 0, rebouché à la main, 2026-11-27) ; la fenêtre du même objet, où l'on voit le
    ciel, reste transparente (le fond vu à travers a la couleur du fond autour)."""
    H, W = 240, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)
    p[60:180, 60:200] = (150, 100, 60); p[80:160, 80:180] = (252, 252, 250)          # porte-bloc et son papier
    p[60:180, 230:370] = (150, 100, 60); p[80:160, 250:350] = (162, 224, 245)        # cadre et le ciel vu à travers
    r = _decouper(tmp_path, p, '--zone', 'bloc=40,40,220,200', '--zone', 'cadre=210,40,390,200')
    assert r.returncode == 0, r.stdout + r.stderr
    info = json.load(open(tmp_path / 'sortie' / 'calques.json'))
    a = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-bloc.png'))[..., 3]; b = info['bloc']
    assert (a[85 - b['y']:155 - b['y'], 85 - b['x']:175 - b['x']] > 128).all()
    a = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-cadre.png'))[..., 3]; b = info['cadre']
    assert (a[85 - b['y']:155 - b['y'], 255 - b['x']:345 - b['x']] == 0).all()


def test_effacer_emporte_les_parties_non_saturees_reliees(tmp_path):
    """Un élément effacé part entier : l'inventaire ne prend que son saturé, le détoureur prend aussi la roche grise et le pied clair
    qui lui sont reliés (châteaux du Product Engineer : roche grise et pied de cascade restaient, 2026-11-27)."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[60:120, 120:200] = (220, 60, 120); p[120:170, 110:210] = (150, 150, 155)
    et = np.zeros((H, W), np.int16); et[60:120, 120:200] = 1                      # l'inventaire : le saturé seul
    Image.fromarray(p).save(tmp_path / 'p0.png')
    np.savez(tmp_path / 'inventaire.npz', etiquettes=et, noms=np.array(['e01']))
    json.dump([dict(nom='e01', taille='petit', x=120, y=60, l=80, h=60, zone='60,20,260,220')], open(tmp_path / 'inventaire.json', 'w'))
    r = _decouper(tmp_path, p, '--inventaire', str(tmp_path / 'inventaire.json'), '--effacer', 'e01')
    assert r.returncode == 0, r.stdout + r.stderr
    trous = np.asarray(Image.open(tmp_path / 'sortie' / 'trous.png'))[..., 3] < 128
    assert trous[125:165, 115:205].all()                                             # la roche grise part avec le château
    assert json.load(open(tmp_path / 'sortie' / 'calques.json')) == {}


def test_un_symbole_blanc_sur_l_element_reste_quand_un_nuage_relie_touche_le_bouton(tmp_path):
    """Un nuage du calque qui touche l'interface retourne au fond, mais pas ce que la teinte du ciel relie à lui sans en être : le bas
    cyan clair d'une pièce de puzzle (teinte du ciel, plus saturé que le ciel vu) reliait le symbole blanc de la calculatrice au banc de
    nuages posé sur le bouton ; symbole et bas de la pièce repartaient au fond avec le banc (scène de Projets, 2026-11-27)."""
    H, W = 240, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)                     # ciel
    p[40:120, 100:300] = (10, 210, 240); p[120:170, 100:300] = (70, 230, 248)       # pièce : haut saturé, bas cyan clair
    p[80:140, 170:230] = (244, 250, 252); p[95:125, 185:215] = (10, 210, 240)       # symbole blanc, posé sur les deux
    p[170:190, 80:320] = (240, 238, 250)                                            # banc de nuages sous la pièce
    p[190:230, 60:340] = (40, 90, 220)                                              # bouton
    r = _decouper(tmp_path, p, '--zone', 'scene=60,20,340,200', '--ui', '60,190,340,230')
    assert r.returncode == 0, r.stdout + r.stderr
    b = json.load(open(tmp_path / 'sortie' / 'calques.json'))['scene']
    al = np.zeros((H, W)); a = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-scene.png'))[..., 3]
    al[b['y']:b['y'] + a.shape[0], b['x']:b['x'] + a.shape[1]] = a
    assert (al[82:93, 172:228] > 128).all()                                         # le symbole blanc reste au calque
    assert (al[130:165, 110:290] > 128).all()                                       # le bas cyan de la pièce aussi
    assert (al[175:186, 90:310] == 0).all()                                         # le banc de nuages repart au fond


def test_une_lueur_plus_pale_que_le_ciel_sous_le_bouton_repart_au_fond(tmp_path):
    """La lueur sous une barre ou un bouton (teinte du ciel, plus pâle que lui) n'est pas un objet : prise par le détoureur et collée au
    bouton, elle retourne au fond, même si elle tranche sur le ciel bleu soutenu d'un haut de page (#48b2fd, Recrutez ; 78 d'écart ici).
    Seule une plage plus saturée que le ciel vu reste à l'élément."""
    H, W = 240, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (72, 178, 253)                        # ciel soutenu
    p[60:150, 140:260] = (230, 90, 40); p[150:190, 100:300] = (150, 210, 250)      # élément, puis lueur pâle (S 0,40) jusqu'au bouton
    p[190:230, 60:340] = (40, 90, 220)
    r = _decouper(tmp_path, p, '--zone', 'perso=60,20,340,200', '--ui', '60,190,340,230', ciel=(72, 178, 253))
    assert r.returncode == 0, r.stdout + r.stderr
    b = json.load(open(tmp_path / 'sortie' / 'calques.json'))['perso']
    al = np.zeros((H, W)); a = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-perso.png'))[..., 3]
    al[b['y']:b['y'] + a.shape[0], b['x']:b['x'] + a.shape[1]] = a
    assert (al[70:140, 150:250] > 128).all() and (al[160:186, 110:290] == 0).all()


def test_un_nuage_qui_passe_devant_un_calque_garde_ses_pixels_dans_la_marge(tmp_path):
    """La marge de 12 px des trous repeignait aussi le nuage posé devant un calque : une plaque de ciel sous le fantôme assis dans son
    nuage (e04 de Projets, contourné par raccorder-fond.py --garder-clair, 2026-11-27). Le nuage qui continue hors des trous garde ses
    pixels dans la marge ; seuls le bord mêlé du calque et 2 px se repeignent. Le liseré blanc de l'élément, qui ne rejoint aucun nuage
    hors des trous, se repeint (il resterait en arc blanc dans le ciel quand le calque bouge), comme le ciel de la marge."""
    H, W = 240, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)
    p[60:140, 150:250] = (230, 90, 40); p[56:60, 146:254] = (252, 252, 252)        # élément et son liseré blanc
    p[140:240, 120:400] = (238, 232, 250)                                           # nuage devant son bas, jusqu'aux bords de la page
    r = _decouper(tmp_path, p, '--zone', 'perso=110,20,290,180')
    assert r.returncode == 0, r.stdout + r.stderr
    trous = np.asarray(Image.open(tmp_path / 'sortie' / 'trous.png'))[..., 3] < 128
    assert not trous[142:150, 160:240].any()                                        # le nuage de la marge reste celui de la page
    assert trous[56:60, 160:240].all() and trous[50, 160:240].all() and trous[80:120, 140:148].all()   # liseré et ciel repeints


INVENTAIRE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inventaire.py')
VERIFIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verifier.py')


def test_l_analyseur_ne_compte_pas_comme_oubli_le_fond_que_l_inventaire_a_retire(tmp_path):
    """L'inventaire et l'analyseur comptent les mêmes morceaux. Sous le buisson e04 du Product Engineer, une poche de ciel turquoise
    collée au bord de la page, bordée par le buisson, le panneau et un nuage : l'inventaire la rend au fond (commun.poche_au_bord) et
    coupe le buisson à y 2108 ; verifier.py la comptait en « oubli » (x 3-66, y 2116-2192, 3 464 px), sans nom pour l'ignorer
    (2026-11-27). Ici, la même poche (assez petite pour n'être pas une grande plage de ciel) : l'élément s'arrête au buisson, et
    l'analyseur, buisson ignoré, ne trouve aucun oubli."""
    H, W = 1600, 1920
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)
    p[400:460, 0:80] = (90, 170, 60)                                                # buisson, au bord gauche de la page
    p[460:540, 0:64] = (133, 237, 253)                                              # poche de ciel turquoise sous lui
    p[540:760, 0:400] = (238, 232, 250)                                             # nuage
    p[380:760, 64:400] = (250, 240, 245)                                            # panneau de l'interface
    faux = tmp_path / 'faux'; (faux / 'rembg').mkdir(parents=True); (faux / 'rembg' / '__init__.py').write_text(FAUX_REMBG)
    env = dict(os.environ, PYTHONPATH=str(faux) + os.pathsep + os.environ.get('PYTHONPATH', ''))
    Image.fromarray(p).save(tmp_path / 'page.png'); s = tmp_path / 'sortie'; ui = ['--ui', '64,380,400,760']
    lance = lambda *c: subprocess.run([sys.executable, *map(str, c)], capture_output=True, text=True, env=env)
    r = lance(INVENTAIRE, tmp_path / 'page.png', s, *ui); assert r.returncode == 0, r.stdout + r.stderr
    inv = json.load(open(s / 'inventaire.json'))
    assert [(e['nom'], e['y'] + e['h']) for e in inv] == [('e01', 460)]                 # le buisson seul : la poche est au fond
    r = lance(SCRIPT, tmp_path / 'page.png', s, '--inventaire', s / 'inventaire.json', '--ignorer', 'e01', *ui)
    assert r.returncode == 0, r.stdout + r.stderr
    r = lance(VERIFIER, tmp_path / 'page.png', tmp_path / 'page.png', s)
    assert 'oubli' not in r.stdout, r.stdout
    assert r.returncode == 0, r.stdout + r.stderr


def test_bords_coupes_un_disque_qui_deborde_en_haut():
    """commun.bords_coupes : les côtés d'une zone où son élément a des pixels des deux côtés du bord. La mascotte du Product Engineer
    (arrivée) sortait tranchée 32 px sous le haut de sa tête (2026-11-28). Un disque centré sur le bord haut de la zone est coupé en haut ;
    dedans, rien ; coupé par le bord de la page, rien ; coupé par le bas d'une exclusion qui couvre le haut de la zone : ce bas seul."""
    import commun
    H, W = 300, 400
    yy, xx = np.mgrid[:H, :W]
    disque = lambda cx, cy, r: (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    assert commun.bords_coupes(disque(200, 100, 40), (100, 100, 300, 250), []) == ['haut']
    assert commun.bords_coupes(disque(200, 170, 40), (100, 100, 300, 250), []) == []
    assert commun.bords_coupes(disque(200, 10, 40), (100, 0, 300, 250), []) == []         # le bord de la page n'est pas un bord de zone
    assert commun.bords_coupes(disque(100, 250, 40), (100, 100, 300, 250), []) == ['bas', 'gauche']
    assert commun.bords_coupes(disque(200, 150, 50), (100, 40, 300, 260), [(50, 0, 350, 130)]) == ['exclusion 1, bas']
    # une exclusion qui longe la boîte sans la recouper ne double pas son bord (revue de Task 1.8 : « gauche » et « exclusion 1, droite »)
    assert commun.bords_coupes(disque(100, 150, 40), (100, 40, 300, 260), [(0, 0, 100, 300)]) == ['gauche']
    assert commun.bords_coupes(disque(200, 40, 40), (100, 40, 300, 260), [(0, 0, 400, 40)]) == ['haut']


def test_une_image_a_part_qui_coupe_son_element_sort_en_code_1(tmp_path):
    """decouper.py --zone : une image à part dont la zone coupe son élément (l'élément continue au-delà du bord, vu par le détoureur sur
    la zone élargie de 60 px) est refusée : « zone <nom> coupe son élément : <côtés> », code 1. La zone s'élargit, jamais se garde."""
    H, W = 300, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[60:200, 140:260] = (230, 90, 40)
    r = _decouper(tmp_path, p, '--zone', 'perso=100,100,300,260')
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'zone perso coupe son élément : haut' in r.stdout, r.stdout
    r = _decouper(tmp_path, p, '--zone', 'perso=100,30,300,260')
    assert r.returncode == 0, r.stdout + r.stderr


def test_plein_poly_rend_le_halo_sous_un_bouton_jusque_dans_son_contour(tmp_path):
    """--plein-poly nom:x1,y1,… : la partie claire ouverte d'une image à part (halo blanc entre le bas des fantômes et un bouton peint,
    que le détoureur laisse) devient opaque en pixels de la page dans le polygone, dans la zone, hors de l'interface : le bas de l'image
    passe sous le vrai bouton au lieu de s'arrêter droit au-dessus (scène de l'accueil, 2026-11-29)."""
    H, W = 300, 400
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)
    p[60:160, 100:300] = (90, 70, 60)            # le corps
    p[160:180, 100:300] = (250, 250, 252)        # le halo blanc, raté par le détoureur
    p[180:230, 80:320] = (40, 100, 230)          # le bouton peint
    args = ('--zone', 'scene=60,40,340,260', '--ui', '80,176,320,230')
    r = _decouper(tmp_path, p, *args)
    assert r.returncode == 0, r.stdout + r.stderr
    info = json.load(open(tmp_path / 'sortie' / 'calques.json'))['scene']
    al = lambda: np.asarray(Image.open(tmp_path / 'sortie' / 'calque-scene.png'))[..., 3]
    assert info['y'] + info['h'] <= 165                                    # sans le geste : le halo reste dehors, coupe droite à y 160
    r = _decouper(tmp_path, p, *args, '--plein-poly', 'scene:100,150,300,150,300,190,100,190')
    assert r.returncode == 0, r.stdout + r.stderr
    info = json.load(open(tmp_path / 'sortie' / 'calques.json'))['scene']; a = al()
    assert a[165 - info['y'], 200 - info['x']] == 255 and a[174 - info['y'], 200 - info['x']] == 255   # halo rendu jusqu'au bouton
    assert info['y'] + info['h'] <= 176 + 2 + 2                           # rien sous le bord de l'interface (marge du fichier)
    assert 'scene : ' in r.stdout and 'px rendus par --plein-poly' in r.stdout, r.stdout
    r = _decouper(tmp_path, p, *args, '--plein-poly', 'autre:100,150,300,150,300,190')
    assert r.returncode == 2 and 'autre' in r.stderr, r.stderr                 # un nom qui n'est pas une zone : refus


def test_retirer_poly_ote_une_ombre_de_nuage_collee_au_calque(tmp_path):
    """--retirer-poly nom:x1,y1,… : une ombre lavande de nuage que le détoureur colle au bout d'un calque (queue du fantôme e04 de
    Projets, 2026-11-29 : elle bougeait avec lui dans son GIF) devient transparente dans le polygone ; le reste du calque ne change pas."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245)
    p[80:160, 100:200] = (90, 70, 60)            # le fantôme
    p[150:165, 200:214] = (150, 130, 220)        # l'ombre lavande collée à son bout
    args = ('--zone', 'e04=60,40,260,200')
    r = _decouper(tmp_path, p, *args); assert r.returncode == 0, r.stdout + r.stderr
    info = json.load(open(tmp_path / 'sortie' / 'calques.json'))['e04']
    a0 = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-e04.png'))[..., 3]
    assert a0[156 - info['y'], 206 - info['x']] == 255                   # sans le geste : l'ombre est dans le calque
    r = _decouper(tmp_path, p, *args, '--retirer-poly', 'e04:199,148,220,148,220,170,199,170')
    assert r.returncode == 0, r.stdout + r.stderr
    info1 = json.load(open(tmp_path / 'sortie' / 'calques.json'))['e04']
    a1 = np.asarray(Image.open(tmp_path / 'sortie' / 'calque-e04.png'))[..., 3]
    assert info1['x'] + info1['l'] <= 200 + 2 + 2                          # l'ombre partie, le calque s'arrête au fantôme
    assert (a1[100 - info1['y'], 110 - info1['x']], a1[150 - info1['y'], 190 - info1['x']]) == (255, 255)   # le fantôme reste entier
    assert 'e04 : ' in r.stdout and 'px retirés par --retirer-poly' in r.stdout, r.stdout


def test_marge_ui_regle_la_marge_des_boites_d_interface(tmp_path):
    """--marge-ui N : la marge des boîtes d'interface dans trous.png (12 px par défaut, celle des calques) ; dans une rangée de 48 px,
    12 px mangeaient les liserés (FAQ, 2026-11-30)."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); Image.fromarray(p).save(tmp_path / 'page.png')
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / 'sortie'), '--zone', 'z=0,0,1,1', '--ui', '20,20,120,60',
                        '--marge-ui', '4'], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=_faux(tmp_path)))
    assert r.returncode == 0, r.stdout + r.stderr
    trous = np.asarray(Image.open(tmp_path / 'sortie' / 'trous.png'))[..., 3] < 128
    ui = np.zeros((H, W), bool); ui[20:61, 20:121] = True
    assert (trous == nd.binary_dilation(ui, iterations=4)).all()


def _faux(tmp_path):
    faux = tmp_path / 'faux'; (faux / 'rembg').mkdir(parents=True, exist_ok=True); (faux / 'rembg' / '__init__.py').write_text(FAUX_REMBG)
    return str(faux) + os.pathsep + os.environ.get('PYTHONPATH', '')


def test_une_surface_est_un_trou_exact_ecrit_dans_surfaces_png(tmp_path):
    """--surface x0,y0,x1,y1 : une boîte d'interface posée sur une surface lisse (carte, champ, pilule), repeinte par calcul
    (remplir-trous.py --surfaces) : un trou exact, sans marge (la marge mordait le bord de la carte, son ombre et sa lueur), écrit
    aussi dans surfaces.png ; les boîtes --ui gardent leur marge. Sans --surface, surfaces.png est opaque partout."""
    H, W = 240, 320
    p = np.zeros((H, W, 3), np.uint8); p[:] = (162, 224, 245); p[100:200, 40:300] = (236, 232, 252); p[130:150, 80:200] = (60, 70, 120)
    Image.fromarray(p).save(tmp_path / 'page.png')
    lance = lambda sortie, *args: subprocess.run([sys.executable, SCRIPT, str(tmp_path / 'page.png'), str(tmp_path / sortie), '--zone', 'z=0,0,1,1',
                                                  '--ui', '20,20,120,60', *args], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=_faux(tmp_path)))
    r = lance('sortie', '--surface', '76,126,204,154'); assert r.returncode == 0, r.stdout + r.stderr
    trous = np.asarray(Image.open(tmp_path / 'sortie' / 'trous.png'))[..., 3] < 128
    surf = np.asarray(Image.open(tmp_path / 'sortie' / 'surfaces.png'))[..., 3] < 128
    s = np.zeros((H, W), bool); s[126:154, 76:204] = True; ui = np.zeros((H, W), bool); ui[20:61, 20:121] = True
    assert (surf == s).all() and (trous == (s | nd.binary_dilation(ui, iterations=12))).all()
    r = lance('sans'); assert r.returncode == 0, r.stdout + r.stderr
    assert (np.asarray(Image.open(tmp_path / 'sans' / 'surfaces.png'))[..., 3] == 255).all()
