"""Plafonne le ciel d'un fond repeint : aucune plage du ciel plus foncée que la limite de Voky (#a2e0f5, « le bleu turquoise le plus
foncé à ne pas dépasser »). Là où le ton du ciel est plus foncé, le ciel seul s'éclaircit vers le blanc en gardant son grain et prend
la teinte de la limite ; ailleurs rien ne bouge. Nuages, décor et calques ne changent pas (Voky, « 4b », 2026-11-20 : un élément
repris par plusieurs générations ou retouches se dégrade) ; contrepartie mesurée : dans un ciel éclairci, un nuage paraît plus gris, et
le clair lisse qui continue le ciel (bas bleuté d'un nuage, halo d'un personnage) s'éclaircit en fondu sur FONDU px (sans lui : marche,
2026-11-27), qui s'éteint dans le bord d'un objet sans le toucher (dessous d'un îlot) et ne descend jamais de plus de PENTE L* par
pixel ; contre un bord de teinte seul, lisse en clarté (bas lavande d'un nuage), le ciel le prolonge de même, en clarté seule
(ourlet). Un grand décor bleu lisse d'une autre teinte que le ciel de la page ne bouge pas (2026-11-21), ni un grand décor ridé de sa
teinte, l'eau à reflets d'un labyrinthe (2026-11-30) : le ciel est commun.ciel_de_page.
Un ciel bien plus foncé que la limite se refait à la génération (écran 1 recommencé).
Le ciel : lisse (0,1 L* par pixel au milieu), le décor a des bords nets ; le ciel se coupe là où L* change de 1,5 par pixel ou plus.
Ses grandes régions (0,2 % de l'image) sont le ciel, une petite région de la couleur du ciel voisin aussi ; une autre est du décor de
la couleur du ciel (bande bleue d'un arc-en-ciel). Les nuages et leur ombre lavande (teinte au-delà de 225°) n'en sont jamais.
Essais du 2026-11-20 sur Recrutez, à ne pas refaire : remplacer tout le ciel de commun.ciel par la couleur limite aplatissait la bande
bleue de l'arc-en-ciel et effaçait un petit nuage bleuté ; un ton local par médiane était tiré par la bande elle-même ; éclaircir le ciel
seul grise un peu les nuages (règle gardée par Voky) ; éclaircir les nuages sans leurs ombres lavande les laissait en plaque ; éclaircir
tout ce qui est clair pâlissait une pièce de puzzle lavande ; rejouer le plafonnement rongeait le bord du décor.
Usage : plafonner-ciel.py <fond.png> <sortie.png> [--limite #a2e0f5] ; plafonner-ciel.py <image.png> --mesurer [--ecart 2] [--carte <png>]
[--brute <png>]
Affiche la part du ciel en plages (1 024 px et plus) à plus de --ecart L* sous la limite (0,5 par défaut : l'arrondi sur 8 bits) ;
code 1 s'il en reste.
Une page générée se refait au-delà de 2 L* (--ecart 2) ; en deçà, son ciel se plafonne au calcul après la découpe (Voky, « 2a »).
--carte : le ciel compté en vert, ses plages trop foncées en rouge, le reste en gris, sous une clé ; à regarder avant de refaire, car
un grand décor lisse de la couleur du ciel (façade bleu clair) compte comme ciel (2026-11-20).
--ouvert N : seul compte le ciel à plus de N px de tout ce qui n'est pas du ciel. Pour une page générée depuis la capture de son
interface (--ouvert 40) : l'outil y peint l'ombre de chaque panneau et de chaque bouton, plus foncée que la limite, que l'interface
recouvre au montage ; sans l'option, les six propositions de l'accueil sortaient en code 1 (2026-11-20). Une bande foncée en
plein ciel compte toujours ; la carte se regarde quand même.
--brute <png> (avec --mesurer) : le ciel se cherche sur la brute, comme le plafonnement le cherche, et la mesure compte aussi les
marches de l'éclaircissement entre la brute et l'image (un assombrissement n'en fait pas) ; le plafonnement les compte toujours. Une marche : l'éclaircissement saute de plus de MARCHE L* d'un pixel au voisin là où la brute est lisse (pas un bord),
sur MARCHE_PX px d'un tenant au moins ; code 1 s'il y en a. Seule, l'image ne la montre pas : la mesure du ciel sortait code 0 sur
une marche de 16 à 22 niveaux en bas de l'écran 1 de Recrutez (2026-11-27).
Lancer : uv run -q --with Pillow --with numpy --with scipy python plafonner-ciel.py …"""
import argparse, pathlib, sys, warnings, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'decor-en-calques' / 'scripts'))   # commun.py : une seule source, dans decor-en-calques
import commun
ap = argparse.ArgumentParser(); ap.add_argument('image'); ap.add_argument('sortie', nargs='?')
ap.add_argument('--limite', default='#a2e0f5'); ap.add_argument('--mesurer', action='store_true')
ap.add_argument('--ecart', type=float, default=0.5, help='L* sous la limite au-delà desquels une plage compte (défaut 0,5)')
ap.add_argument('--carte', help='carte de la mesure (png)')
ap.add_argument('--brute', help='--mesurer : la page avant plafonnement, pour compter les marches de l\'éclaircissement')
ap.add_argument('--ouvert', type=float, default=0, help='--mesurer : seul compte le ciel à plus de N px de tout ce qui n\'est pas du ciel')
a = ap.parse_args()
if not a.mesurer and not a.sortie: ap.error('sortie manquante (ou --mesurer)')
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]); BLANC = np.array([0.95047, 1.0, 1.08883])
def lab(rgb):
    c = rgb / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92); xyz = c @ M.T / BLANC
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def rgb(lab_):
    fy = (lab_[..., 0] + 16) / 116; f = np.stack([fy + lab_[..., 1] / 500, fy, fy - lab_[..., 2] / 200], -1)
    c = (np.where(f > 0.2069, f ** 3, (f - 16 / 116) / 7.787) * BLANC) @ np.linalg.inv(M).T
    c = np.where(c > 0.0031308, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055, 12.92 * c)
    return np.clip(c * 255, 0, 255).round()
limite = np.array([int(a.limite[i:i + 2], 16) for i in (1, 3, 5)], float); LIM = lab(limite)
BUT = LIM[0] + 1                                                       # 1 L* de marge : le bleu saturé revient dans le gamut sRGB


def ciel_de_fond(p):
    """Le ciel à plafonner, son Lab, son HSV : commun.ciel_de_page (une seule définition, partagée avec remplir-trous.py, etendre)."""
    return commun.ciel_de_page(p)


PLAGE_MESURE = 1024   # --mesurer : une plage de moins de 32 × 32 px ne se voit pas sur une page de 1920 ; c'est un bout de décor bleuté
                      # pris pour du ciel (16 × 23 px dans un écran holographique, 14 × 8 px d'ombre de nuage : deux pages refusées à tort,
                      # 2026-11-20). Les dix pages refusées pour de vrai à ce jour le restent. Seule source du seuil : mesure et carte.
PLAGE = PLAGE_MESURE if a.mesurer else 50


def plages(m, L, plage=PLAGE):
    """Les plages du ciel à plus de --ecart L* sous la limite (PLAGE px et plus, à 1 px des bords). Le dernier pixel contre un nuage, un
    élément ou l'interface mélange leurs couleurs : grains de 4 à 10 px, pas un ton."""
    f = nd.binary_erosion(m) & (L[..., 0] < LIM[0] - a.ecart); lab_, n = nd.label(f)
    if not n: return f
    aires = nd.sum(f, lab_, range(1, n + 1)); garde = np.zeros(n + 1, bool); garde[1:] = aires >= plage; return garde[lab_]


def fonce(m, L):
    """Part du ciel en plages à plus de --ecart L* sous la limite."""
    return plages(m, L).sum() / max(1, m.sum())


VERT, ROUGE, CLE = np.array([40, 190, 70.]), np.array([230, 30, 30.]), 64   # teintes de la carte, hauteur de sa clé (px)
gris = lambda p: np.repeat((127.5 + 0.5 * (np.asarray(p, float) @ [0.299, 0.587, 0.114]))[..., None], 3, -1)   # le reste, éclairci
vert = lambda g: 0.5 * g + 0.5 * VERT                                   # ciel compté
rouge = lambda g: 0.25 * g + 0.75 * ROUGE                               # plage trop foncée


def carte(p, m, L, chemin):
    """La mesure à regarder : le reste en gris éclairci, le ciel compté en vert, ses plages trop foncées en rouge ; au-dessus, la clé
    montre chaque teinte telle qu'elle sort sur un ciel à la limite et sur un ciel trop foncé (mêmes fonctions)."""
    c = gris(p); compte = nd.binary_erosion(m); trop = plages(m, L)
    c[compte] = vert(c[compte]); c[trop] = rouge(c[trop])
    out = Image.new('RGB', (p.shape[1], p.shape[0] + CLE), 'white'); out.paste(Image.fromarray(c.round().astype(np.uint8)), (0, CLE))
    d = ImageDraw.Draw(out)
    try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)
    except OSError: F = ImageFont.load_default()
    sombre = rgb(LIM - [a.ecart + 3, 0, 0]); fr = lambda v: f'{v:g}'.replace('.', ',')
    x = 16
    for t, texte in ((vert(gris(limite)), 'ciel compté'), (rouge(gris(sombre)), f'plage à plus de {fr(a.ecart)} L* sous {a.limite}'),
                     (gris(np.array([200., 120, 60])), 'le reste : décor, nuages, interface')):
        d.rectangle((x, 14, x + 36, 50), fill=tuple(int(v) for v in np.round(t)), outline=(90, 90, 90)); x += 48
        d.text((x, 16), texte, fill=(30, 30, 30), font=F); x += int(d.textlength(texte, font=F)) + 40
    out.save(chemin)


def champ(v, poids, r=32, sigma=2):
    """Un champ lisse (~64 px) tiré de valeurs pondérées par bloc de r px ; un bloc sans poids se comble par ses voisins."""
    H, W = v.shape; h, w = -(-H // r), -(-W // r)
    vb = np.pad(v, ((0, h * r - H), (0, w * r - W))).reshape(h, r, w, r); pb = np.pad(poids, ((0, h * r - H), (0, w * r - W))).reshape(h, r, w, r)
    s = nd.gaussian_filter((vb * pb).sum((1, 3)), sigma); d = nd.gaussian_filter(pb.sum((1, 3)).astype(float), sigma)
    return nd.zoom(np.where(d > 1e-6, s / np.maximum(d, 1e-6), np.nan), r, order=1)[:H, :W]


FONDU = 24   # px : l'éclaircissement du ciel se prolonge dans le clair lisse qui le continue, en exp(−(d/FONDU)²), d compté dans ce
             # clair ; à 12, la rampe d'un éclaircissement de 22 niveaux descendait de 1,6 par rangée (test du nuage)


OBJET_L, OBJET_AB, LOIN, SATURE = (2, 10), (10, 30), 30, 0.45
# Ce qui ne continue pas le ciel, en rampes (une clarté, une teinte, une saturation varient sans marche ; un seuil net en fait une) :
# - le bord d'un objet : écart de ton sous le ciel voisin de OBJET_L[0] à OBJET_L[1] L*, multiplié par un écart de teinte a*b* de
#   OBJET_AB[0] à OBJET_AB[1] ; à 10 L* et 30 de teinte, c'est l'objet (dessous d'un îlot, part nulle) ;
# - une autre couleur, quelle que soit sa clarté : teinte à plus de LOIN de celle du ciel (rampe de 10), ou saturation HSV au-delà de
#   SATURE (rampe de 0,1).
# Mesuré le 2026-11-27 sur le clair où le fondu agit : ombres de nuage de Recrutez à 3,8 L* au plus sous le ton (1 % des pixels),
# teinte à 32 au plus (99 %), saturation à 0,28 ; halos turquoise et orangés du repeint de l'accueil, teinte 12 à 14 (médiane), 33
# (95 %), saturation 0,35 au plus ; dessous des îlots du QA Engineer, 10 à 22 L* sous le ton, teinte 28 à 62 ; lueur jaune d'un
# soleil et lampe verte (QA), teinte 89 à 98. Des rampes étroites (12 L* et 20 à 25 de teinte) faisaient tomber la part de 1 à 0 en
# trois pixels dans le dégradé d'un îlot vers le ciel : marche de 901 px au test de l'îlot.
ACCROCHE = 12   # px : au bord du ciel, le fondu part du poids du ciel (1) et rejoint la part de ciel du clair sur ACCROCHE px. Sans
# elle, le bas bleuté d'un nuage dont la teinte passe 225° à clarté égale (moitié ciel, moitié fondu, part 0,5) tombait de moitié d'un
# pixel au suivant : marche de 72 px au Product Engineer (x 1763-1824, y 1468-1477, 2026-11-27), 751 px au test du nuage bleuté.
PENTE, LISSE = 1.5, 3   # le fondu ne descend jamais de plus de PENTE L* par pixel (sous MARCHE) : lissé sur LISSE px, sans jamais
# baisser, puis borné par PENTE fois la distance à son bout (objet, bord net, portée). Le bord du ciel, ramené à la limite, s'éclaircit
# plus que le ciel lui-même ; le dégradé d'un îlot qui le suit tombait de 13 L* en huit pixels, par sauts de 2,5 (test de l'îlot).


def suite_du_ciel(L, hsv, S, Sa, Sb):
    """La part (0 à 1) dont un clair lisse continue le ciel voisin (S, Sa, Sb : son ton et sa teinte, en champs lisses) : voir OBJET_L."""
    dab = np.hypot(L[..., 1] - Sa, L[..., 2] - Sb)
    objet = np.clip((S - L[..., 0] - OBJET_L[0]) / (OBJET_L[1] - OBJET_L[0]), 0, 1) * np.clip((dab - OBJET_AB[0]) / (OBJET_AB[1] - OBJET_AB[0]), 0, 1)
    loin = np.clip((dab - LOIN) / 10, 0, 1); sature = np.clip((hsv[..., 1] - SATURE) / 0.1, 0, 1)
    return (1 - objet) * (1 - loin) * (1 - sature)


def fondu(ciel, L, hsv, S, Sa, Sb):
    """Le poids de l'éclaircissement : 1 dans le ciel ; dans le clair lisse qui le continue (ombre lavande du bas d'un nuage, halo du
    repeint), il s'éteint avec la distance au ciel, comptée en chemin dans ce clair (il ne franchit pas un bord net) ; 0 ailleurs. Sans
    lui, l'éclaircissement s'arrêtait net là où le ciel cesse d'être reconnu dans un dégradé vers l'ombre d'un nuage : bord déchiqueté
    et marche de 16 à 22 niveaux en bas de l'écran 1 de Recrutez (2026-11-27). Le corps du nuage, plus loin, ne bouge pas.
    Ce clair se reconnaît en rampes (suite_du_ciel), pas par des seuils de couleur : le dessous lisse d'un îlot, lavande-rose, prenait le
    rappel vers la limite en taches blanches nettes (QA Engineer) ; le halo vert ou orangé que le repeint met autour d'une feuille ou
    d'une carte, hors des teintes du « clair », restait foncé sous un bord net (accueil, 18 marches, la plus longue de 800 px), 2026-11-27."""
    g = np.hypot(nd.sobel(L[..., 0], 0), nd.sobel(L[..., 0], 1)) / 8; part = suite_du_ciel(L, hsv, S, Sa, Sb)
    suite = ~ciel & (g < 1.5) & (part > 0); w = ciel.astype(float); atteint = ciel.copy()
    for d in range(1, 3 * FONDU + 1):
        front = nd.binary_dilation(atteint) & suite & ~atteint
        if not front.any(): break
        w[front] = np.exp(-(d / FONDU) ** 2) * (part[front] + (1 - part[front]) * np.exp(-(d / ACCROCHE) ** 2)); atteint |= front
    return w


def adoucir(D, ciel, zone):
    """L'éclaircissement D (Lab) du fondu, sans pente de plus de PENTE L* par pixel : voir PENTE. Le ciel ne change pas."""
    M = (zone | ciel).astype(float); n = np.maximum(nd.gaussian_filter(M, LISSE), 1e-6)
    Ds = np.stack([nd.gaussian_filter(D[..., c] * M, LISSE) / n for c in range(3)], -1)
    D = np.where((zone & ~ciel & (Ds[..., 0] > D[..., 0]))[..., None], Ds, D)
    fin = np.where(ciel, np.inf, nd.distance_transform_edt(zone | ciel))
    return np.clip(PENTE * fin / np.maximum(D[..., 0], 1e-6), 0, 1)[..., None] * D


def ourlet(D, peut, ciel):
    """L'éclaircissement D (L*) du ciel prolongé dans les pixels peut (hors du ciel, lisses en clarté dans la brute, d'un nuage à moins
    de OBJET_L[1] L* sous le ton du ciel), en descendant de PENTE L* par pixel au plus et éteint avant le bout de peut
    (comme adoucir) : il ne s'arrête plus net sur un bord de teinte seul. Le bas lavande d'un nuage, aussi clair que le ciel voisin
    mais d'une autre teinte (part 0 : hors du fondu, ou fondu d'un pixel borné à PENTE par adoucir), le coupait d'un coup : marche de
    56 px au Product Engineer (x 61-106, y 2560-2571, 2026-11-27). Seul le ciel le prolonge (le fondu s'éteint déjà lui-même avant
    un objet ; prolongé, il entrait dans le dessous d'un îlot), seule la clarté bouge (la teinte du nuage reste), et un bord net en
    clarté (g de 1,5 et plus) l'arrête : ce n'est pas une marche."""
    E = D.copy()
    for _ in range(int(np.ceil(D.max() / PENTE)) if D.size else 0):
        F = np.where(peut, np.maximum(E, nd.grey_dilation(E, size=3) - PENTE), E)
        if (F <= E).all(): break
        E = F
    return np.where(peut, np.minimum(E, PENTE * nd.distance_transform_edt(peut | ciel)), E)   # éteint avant son bout, comme adoucir


def plafonne(p, ciel, L, hsv, marge=10, r=32):
    """1. Le ton du ciel (ses 20 % les plus foncés par bloc de 32 px, en champ lisse S) est ramené à la limite : le ciel s'éclaircit,
    L' = 100 − (100 − L)·f, qui garde son grain, et prend la teinte de la limite d'autant plus qu'il était foncé ; au-delà de son bord,
    le même éclaircissement s'éteint en douceur dans le clair qui le continue (fondu, adoucir).
    2. Le grain du ciel resté plus foncé se rapproche de la limite éclaircie de 10 L* juste assez pour l'atteindre."""
    H, W = ciel.shape; h, w = -(-H // r), -(-W // r)
    Lb = np.pad(np.where(ciel, L[..., 0], np.nan), ((0, h * r - H), (0, w * r - W)), constant_values=np.nan).reshape(h, r, w, r)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning); bas = np.nanpercentile(Lb.transpose(0, 2, 1, 3).reshape(h, w, -1), 20, axis=-1)
    plein = lambda x: np.repeat(np.repeat(x, r, 0), r, 1)[:H, :W]
    S = np.nan_to_num(champ(plein(np.nan_to_num(bas, nan=0.0)), plein(np.isfinite(bas)) & ciel), nan=BUT)
    Sa, Sb = np.nan_to_num(champ(L[..., 1], ciel), nan=LIM[1]), np.nan_to_num(champ(L[..., 2], ciel), nan=LIM[2])
    poids = fondu(ciel, L, hsv, S, Sa, Sb); zone = poids > 0
    f = np.where(zone, np.clip((100 - BUT) / np.maximum(100 - S, 1e-6), 0, 1), 1); Ln = L.copy()
    Ln[..., 0] = 100 - (100 - L[..., 0]) * f
    teinte = np.where(ciel, 1, np.clip((LOIN - np.hypot(L[..., 1] - Sa, L[..., 2] - Sb)) / (LOIN - 10), 0, 1))   # le fondu ne prend la
    # teinte de la limite qu'autant qu'il a celle du ciel : une lueur jaune pâle tirée vers #a2e0f5 sortait en stries cyan (QA, 2026-11-27) ;
    # le ciel la prend toujours : un bleu saturé éclairci sans elle sort du gamut sRGB et retombe sous la limite (0,01 % au Product Engineer)
    u = np.clip((BUT - S) / 5, 0, 1) * np.clip((Ln[..., 0] - L[..., 0]) / np.maximum(BUT - S, 1e-6), 0, 1) * zone * teinte
    Ln[..., 1] += u * (LIM[1] - Sa); Ln[..., 2] += u * (LIM[2] - Sb)
    cible = LIM + [marge, 0, 0]; k = np.where(zone, np.clip((BUT - Ln[..., 0]) / (cible[0] - Ln[..., 0]), 0, 1), 0)   # dans le fondu aussi : sinon, marche
    Ln = Ln + (k[..., None] * np.stack([np.ones_like(k), teinte, teinte], -1)) * (cible - Ln)
    Ln = L + adoucir(poids[..., None] * (Ln - L), ciel, zone); bouge = zone & ((f < 1) | (k > 0))
    g = np.hypot(nd.sobel(L[..., 0], 0), nd.sobel(L[..., 0], 1)) / 8; D = np.where(bouge, np.maximum(Ln[..., 0] - L[..., 0], 0), 0)
    nuage = commun.nuage(hsv) & (L[..., 0] > S - OBJET_L[1])   # un nuage, pas un objet : ni la bande bleue d'un arc-en-ciel collée au
    # ciel (Recrutez : coin éclairci de 7,8 L*), ni le dessous d'un îlot
    E = ourlet(np.where(ciel, D, 0), ~ciel & (g < 1.5) & nuage, ciel); bord = E > D + 1e-6
    Ln[bord, 0] = L[bord, 0] + E[bord]; bouge |= bord
    q = rgb(Ln); q[~bouge] = p[~bouge]; return q


MARCHE, MARCHE_PX = 2, 50   # L* par pixel, px d'un tenant. Recrutez sans fondu : 21 marches à ce seuil (602 px la plus longue) ;
                            # avec : aucune (14 px), Projets aussi ; le dégradé fort du ciel sous la barre en fait 1 L* par pixel.


def marches(Lb, Li):
    """Les marches de l'éclaircissement (Li − Lb en L*, l'assombrissement compté 0) : saut de plus de MARCHE L* vers un voisin, là où
    la brute est lisse. Un assombrissement n'est pas le plafonnement : le fonçage des fantômes (fantomes.py --foncer) sortait deux
    « marches » de 70 et 57 px au bord de leur corps sur Projets (2026-11-27)."""
    g = np.hypot(nd.sobel(Lb[..., 0], 0), nd.sobel(Lb[..., 0], 1)) / 8; lisse = nd.binary_erosion(g < 1.5, iterations=2)
    D = np.maximum(Li[..., 0] - Lb[..., 0], 0); saut = np.maximum(np.abs(np.diff(D, axis=0, append=D[-1:])), np.abs(np.diff(D, axis=1, append=D[:, -1:])))
    lab_, n = nd.label(lisse & (saut > MARCHE), np.ones((3, 3)))
    if not n: return 0, 0
    aires = nd.sum(np.ones_like(D), lab_, range(1, n + 1)); return int((aires >= MARCHE_PX).sum()), int(aires.max())


def dire_marches(nb, plus):
    print(f'marches de l\'éclaircissement : {nb} de {MARCHE_PX} px ou plus (plus longue : {plus} px)'); return nb > 0


I = Image.open(a.image); alpha = I.getchannel('A') if I.mode == 'RGBA' else None; p = np.asarray(I.convert('RGB')).astype(float)
ciel, L, hsv = ciel_de_fond(p)
brute = lab(np.asarray(Image.open(a.brute).convert('RGB')).astype(float)) if a.mesurer and a.brute else None
if brute is not None: ciel = ciel_de_fond(np.asarray(Image.open(a.brute).convert('RGB')).astype(float))[0]   # le ciel que le plafonnement
# a plafonné, cherché sur la brute comme lui : sur l'image plafonnée, une cascade bleu saturé épargnée prenait la teinte de son entour
# éclairci et comptait comme ciel trop foncé (Technical Product Owner, 2026-11-27)
if a.mesurer and a.ouvert: ciel &= nd.distance_transform_edt(ciel) > a.ouvert   # le ciel ouvert seul (voir l'en-tête)
avant = fonce(ciel, L); seuil = f'à plus de {a.ecart:g} L* sous {a.limite}'.replace('.', ',')
print(f'{a.image} : {100 * avant:.2f} % du ciel {seuil} (ciel : {100 * ciel.mean():.1f} % de l\'image)')
if a.mesurer:
    if a.carte: carte(p, ciel, L, a.carte); print(f'carte : {a.carte}')
    marche = brute is not None and dire_marches(*marches(brute, L))
    sys.exit(1 if avant > 0 or marche else 0)
q = plafonne(p, ciel, L, hsv); L2 = lab(q); apres = fonce(ciel, L2)   # jugé sur le ciel plafonné : le chercher à neuf dans la sortie
# y comptait un décor gardé (filets d'une cascade bleue) que son entour éclairci rendait « de la couleur du ciel » (Projets, 2026-11-21)
if a.carte: carte(q, ciel, L2, a.carte); print(f'carte : {a.carte}')
out = Image.fromarray(q.astype(np.uint8))
if alpha is not None: out.putalpha(alpha)
out.save(a.sortie)
print(f'{a.sortie} : {100 * apres:.2f} % du ciel {seuil} ; {100 * (np.abs(q - p).max(-1) > 0).mean():.1f} % de l\'image touchée')
marche = dire_marches(*marches(L, L2)); sys.exit(1 if apres > 0 or marche else 0)
