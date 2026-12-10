"""Raccorde les écrans d'une page plus haute qu'une image de l'API (page de profil : écran 1, écran 2 long, écran 3) en une référence
haute d'un seul tenant, avant d'en isoler les éléments (skill repeindre-le-fond). Chaque raccord se fond sur une bande où les deux images sont du
ciel ou des nuages, jamais sur un élément du décor ni de l'interface (aucune double image) : les deux images se recouvrent, et la
bande suit, colonne par colonne, la couture la plus large (DEMI px de part et d'autre au plus, MARGE px au moins de tout élément et
de toute arête) où elles se ressemblent le plus ; les tons des deux ciels s'y rejoignent par un fondu, sans marche. Une arête (bord
d'un panneau blanc, contour d'un nuage) ne se fond jamais : fondue, elle se dédouble.
Rien n'est redessiné : hors des rangées qui se recouvrent, chaque écran est au pixel. Une colonne dont le fondu n'est pas propre
se marque à repeindre (remplir-trous.py, par tranches ; code 1) : couture dure (élément coupé par le bord de son image : buisson,
scène principale), deux matières différentes fondues (nuage sur ciel : plus de ECART_PROPRE d'écart de couleur), ou fondu plus
raide que le bruit du ciel.
Usage : raccorder-ecrans.py <écran1.png> <écran2.png> [<écran3.png> …] <sortie.png> [--zooms <dossier/>] [--chevauchement N[,N…]]
  → <sortie.png> ; <sortie>.json : y de chaque écran ; pour chaque raccord, chevauchement, rangées de la bande, demi-bande,
  boîtes à repeindre [x0, x1, y0, y1] et px d'éléments disparus sous l'autre image (retraits) ; <sortie>_a-repeindre.png :
  masque au format de trous.png (transparent = à repeindre, opaque partout si rien ne l'est), à joindre aux trous de la
  découpe : dans chaque boîte, le ciel et les nuages (panneaux blancs compris : leur vrai texte les remplace), plus COUPE
  rangées de part et d'autre d'une couture dure, pour qu'un élément coupé s'y referme ; un élément entier n'y est jamais.
  --zooms : raccord-<k>.png, 400 px de haut autour de chaque raccord, à l'échelle 1, à regarder de sa main.
  --chevauchement : le recouvrement imposé de chaque raccord, dans l'ordre (un seul nombre : le même partout) ; un écran neuf
  raccordé aux écrans gardés d'une page ne les déplace pas d'un pixel (2026-12-01) ; la couture reste choisie dans ce recouvrement.
Lancer : uv run -q --with Pillow --with numpy --with scipy python …"""
import json, pathlib, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'decor-en-calques' / 'scripts'))   # commun.py : une seule source, dans decor-en-calques
import commun
DEMI = 32                # demi-bande visée du fondu, en px (64 rangées de fondu)
MARGE = 4                # px gardés entre la bande et tout élément ou arête (bord antialiasé)
ARETE = 4.0              # pente de luminance (par px, image lissée de 1 px) d'une arête ; ciel et intérieur d'un nuage : 0,2 à 1,6
                         # de médiane, contours et bords de panneau : 25 à 70 (mesuré sur les trois pages de profil, 2026-11-27)
ECART_PROPRE = 15.0      # écart de couleur moyen (par canal) au-delà duquel la bande fond deux matières (nuage sur ciel) : pas
                         # propre ; en couleur, pas en luminance : un nuage lavande et le ciel turquoise ont presque la même (197 et
                         # 194) et 100 d'écart sur le rouge (raccord 2 du profil Technical Product Owner, 2026-11-27)
CHEV = range(8, 401, 8)  # chevauchements essayés, en rangées ; puis affiné de 2 en 2 autour du meilleur
P_DUR = 1e4              # couture dure (aucune bande libre dans la colonne) : à repeindre
P_RETRAIT = 1e3          # par px d'élément ou de son bord (MARGE px) qui disparaîtrait sous l'autre image : seul un élément minuscule
                         # se retire ; une couture dure passe au cadre de l'image, jamais dans l'antialiasing d'un élément
K_BANDE = 200.0          # bande plus étroite que DEMI
K_CHEV = 0.2             # par rangée de recouvrement : à bande égale, le plus petit recouvrement (le moins de page qui disparaît)
K_PENTE = 4.0            # par rangée de dénivelé de la couture entre deux colonnes (au plus 2) : une couture droite, sans coulures
REPEINDRE = (24, 48)     # marge du masque à repeindre autour d'une bande qui n'est pas propre : en colonnes, en rangées
COUPE = 16               # rangées d'un élément coupé par une couture dure (il la touche), de part et d'autre, que le masque prend pour
                         # le refermer ; le haut d'un arc-en-ciel 8 px sous la couture, entier, n'y entre pas (2026-11-27)
PROPRE_MIN = 0.8         # un raccord propre sur moins de cette part de la largeur se repeint sur toute la largeur : repeint par
                         # morceaux, la ligne d'un banc de nuages coupé restait visible entre eux (profil Product Engineer, 2026-11-27)


def lum(p):
    return p[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


def lisse(p):
    """(où un fondu peut passer : ciel ou nuage sans arête ; le ciel sans arête, pour son bruit ; les éléments : ni ciel ni nuage)."""
    hsv = np.asarray(Image.fromarray(p[..., :3]).convert('HSV')).astype(np.float32) / 255
    L = nd.gaussian_filter(lum(p), 1.0); plat = np.hypot(nd.sobel(L, 0), nd.sobel(L, 1)) / 8 <= ARETE
    fond, ciel = commun.teinte_ciel(hsv) | commun.nuage(hsv), commun.teinte_ciel(hsv)
    return fond & plat, ciel & plat, ~fond


def pres(m, d):
    """Les pixels à d px au plus d'un pixel vrai de m (distance vraie) ; aucun si m est vide : sans zéro, distance_transform_edt
    mesure depuis le coin (0, 0) et invente un élément."""
    return nd.distance_transform_edt(~m) <= d if m.any() else np.zeros_like(m)


def bords(A, B, n):
    """Les n rangées du bas de A et du haut de B : couleurs, pixels bloqués (élément ou arête, et MARGE px autour), le bruit du
    ciel (écart type de sa luminance autour de sa moyenne locale) et les éléments."""
    pa = min(MARGE, A.shape[0] - n); a, b = A[A.shape[0] - n - pa:], B[:n + MARGE]   # MARGE rangées de plus, pour les éléments voisins
    (fa, ca, ea), (fb, cb, eb) = lisse(a), lisse(b)
    ba, bb = pres(~fa, MARGE), pres(~fb, MARGE)
    fin = [lum(p) - nd.gaussian_filter(lum(p), 4.0) for p in (a, b)]
    bruit = float(np.concatenate([fin[0][ca], fin[1][cb]]).std()) if (ca.any() or cb.any()) else 1.0
    return a[pa:].astype(np.float32), b[:n].astype(np.float32), ba[pa:], bb[:n], bruit, ea[pa:], eb[:n]


def couts(o, ca, cb, ba, bb):
    """Pour un recouvrement de o rangées, le coût de chaque couture t (0 à o : au-dessus de t, A ; à partir de t, B) dans chaque
    colonne, sa demi-bande libre r, et les px d'éléments (et de leur bord) qu'elle retirerait. (o + 1) × W."""
    ca, cb, bl = ca[-o:], cb[:o], ba[-o:] | bb[:o]
    W = ca.shape[1]; haut = np.zeros((o + 1, W), np.int32); bas = np.zeros((o + 1, W), np.int32)
    for t in range(1, o + 1): haut[t] = (haut[t - 1] + 1) * ~bl[t - 1]            # rangées libres d'affilée au-dessus de t
    for t in range(o - 1, -1, -1): bas[t] = (bas[t + 1] + 1) * ~bl[t]              # et à partir de t
    r = np.minimum(np.minimum(haut, bas), DEMI)
    na, nb = (np.vstack([np.zeros((1, W)), np.cumsum(m, 0)]) for m in (ba[-o:], bb[:o]))
    retrait = (na[o] - na) + nb                                                    # A sous la couture, B au-dessus : ils disparaissent
    cd = np.vstack([np.zeros((1, W)), np.cumsum(np.abs(ca - cb).mean(-1), 0)])
    t = np.arange(o + 1)[:, None]; e = np.maximum(r, 2); lo, hi = np.clip(t - e, 0, o), np.clip(t + e, 0, o)   # sur la bande même
    ecart = nd.uniform_filter1d((np.take_along_axis(cd, hi, 0) - np.take_along_axis(cd, lo, 0)) / np.maximum(hi - lo, 1), 9, axis=1)
    cout = ecart + K_BANDE * ((DEMI - r) / DEMI) ** 2 + P_DUR * (r == 0) + P_RETRAIT * retrait + K_CHEV * o
    return cout, r, retrait, ecart


def chemin(cout):
    """La couture de moindre coût, une rangée par colonne, d'au plus 2 rangées d'une colonne à la suivante : (coût, t par colonne)."""
    n, W = cout.shape; total = cout[:, 0].astype(float); dep = np.zeros((W, n), np.int8)
    for x in range(1, W):
        best = total.copy(); arg = np.zeros(n, np.int8)
        for d in (1, 2):
            c = total[:-d] + K_PENTE * d; m = c < best[d:]; best[d:][m] = c[m]; arg[d:][m] = -d       # depuis t − d
            c = total[d:] + K_PENTE * d; m = c < best[:-d]; best[:-d][m] = c[m]; arg[:-d][m] = d      # depuis t + d
        dep[x] = arg; total = best + cout[:, x]
    t = int(np.argmin(total)); s = np.empty(W, int); s[-1] = t
    for x in range(W - 1, 0, -1): t += int(dep[x][t]); s[x - 1] = t
    return float(total.min()), s


def raccord(A, B, o_max, impose=None):
    """Le meilleur raccord de A (au-dessus) et B : (recouvrement o, couture s, demi-bande r, px retirés, propre : par colonne) ;
    impose : le recouvrement, sans en essayer d'autre."""
    n = min(o_max, max(CHEV) if impose is None else impose); ca, cb, ba, bb, bruit, ea, eb = bords(A, B, n)
    essais = {}
    def essai(o):
        if 2 <= o <= n and o not in essais:
            c, r, ret, ec = couts(o, ca, cb, ba, bb); total, s = chemin(c); essais[o] = (total, s, r, ret, ec)
    for o in ([impose] if impose else CHEV): essai(min(o, n))
    meilleur = min(essais, key=lambda o: essais[o][0])
    for o in ([] if impose else range(meilleur - 6, meilleur + 7, 2)): essai(o)
    o = min(essais, key=lambda o: essais[o][0]); _, s, r, ret, ec = essais[o]; x = np.arange(len(s))
    rc = r[s, x].copy()
    for i in range(1, len(rc)): rc[i] = min(rc[i], rc[i - 1] + 1)                  # la demi-bande varie d'au plus 1 px par colonne,
    for i in range(len(rc) - 2, -1, -1): rc[i] = min(rc[i], rc[i + 1] + 1)        # sans jamais dépasser sa place libre
    e = ec[s, x]                                                                   # propre : une bande, une seule matière, un fondu
    raide = nd.uniform_filter1d(e * 1.5 / np.maximum(2 * rc, 1), 9)              # pente du fondu par rangée, sur 9 colonnes comme l'écart
    propre = (rc > 0) & (e <= ECART_PROPRE) & (raide <= bruit)                     # (un coude de 3 colonnes autour d'un objet ne se voit pas)
    ea, eb = ea[-o:], eb[:o]; t = np.arange(o)[:, None]                            # px d'éléments (ni ciel ni nuage) disparus :
    retires = int((ea & (t >= s[None])).sum() + (eb & (t < s[None])).sum())          # A sous la couture, B au-dessus
    return o, s, rc, retires, propre, bruit


def fondre(a, b, s, r):
    """Les rangées qui se recouvrent (a de A, b de B), fondues colonne par colonne sur [s − r, s + r) (lissé, de 0 à 1), A au-dessus,
    B au-dessous ; r = 0 : couture dure."""
    t = np.arange(a.shape[0])[:, None] + 0.5; rr = np.maximum(r, 1e-9)[None]
    u = np.clip((t - (s - r)[None]) / (2 * rr), 0, 1); w = np.where(r[None] > 0, u * u * (3 - 2 * u), (t >= s[None]).astype(float))[..., None]
    return (a.astype(float) * (1 - w) + b.astype(float) * w + .5).astype(np.uint8)


def troncons(m):
    """Les suites de colonnes vraies de m : [(x0, x1)], x1 exclu."""
    d = np.diff(np.r_[0, m.astype(np.int8), 0]); return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def main(argv):
    zooms = None
    if '--zooms' in argv: i = argv.index('--zooms'); zooms = pathlib.Path(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    imposes = None
    if '--chevauchement' in argv:
        i = argv.index('--chevauchement'); imposes = [int(x) for x in argv[i + 1].split(',')]; argv = argv[:i] + argv[i + 2:]
    if len(argv) < 3:
        print(next(l for l in __doc__.splitlines() if l.startswith('Usage')), file=sys.stderr); sys.exit(2)
    *entrees, sortie = argv; sortie = pathlib.Path(sortie)
    ims = [np.asarray(Image.open(f).convert('RGB')) for f in entrees]
    if len({im.shape[1] for im in ims}) > 1: raise SystemExit(f"largeurs différentes : {[im.shape[1] for im in ims]}")
    W = ims[0].shape[1]; morceaux, ys, infos, pris, coutures = [], [0], [], 0, []   # pris : rangées du haut déjà fondues
    for k in range(1, len(ims)):
        A, B = ims[k - 1], ims[k]
        impose = None if imposes is None else imposes[min(k - 1, len(imposes) - 1)]
        o, s, r, ret, propre, bruit = raccord(A, B, min(A.shape[0] - pris, B.shape[0]) - 1, impose)
        morceaux += [A[pris:A.shape[0] - o], fondre(A[-o:], B[:o], s, r)]
        ys.append(ys[-1] + A.shape[0] - o); y = ys[-1]
        infos.append(dict(chevauchement=int(o), bande=[int(y + (s - r).min()), int(y + (s + r).max())], demi_bande_min=int(r.min()),
                          demi_bande_mediane=float(np.median(r)), propre=round(float(propre.mean()), 3), bruit_du_ciel=round(bruit, 2),
                          a_repeindre=[[int(x0), int(x1), int(y + (s - r)[x0:x1].min()), int(y + (s + r)[x0:x1].max())]
                                       for x0, x1 in ([(0, W)] if propre.mean() < PROPRE_MIN else troncons(~propre))],
                          retraits=ret))
        coutures += [(x, y + s[x]) for x in np.flatnonzero(r == 0)]                # coutures dures, en rangées de la page
        pris = o
    morceaux.append(ims[-1][pris:]); page = np.concatenate(morceaux); H = page.shape[0]
    Image.fromarray(page).save(sortie)
    masque = np.full((H, W, 4), 255, np.uint8); dx, dy = REPEINDRE; dans = np.zeros((H, W), bool)
    for rac in infos:
        for z in rac['a_repeindre']:
            x0, x1, y0, y1 = z; z[:] = [max(0, x0 - dx), min(W, x1 + dx), max(0, y0 - dy), min(H, y1 + dy)]
            dans[z[2]:z[3], z[0]:z[1]] = True
    if dans.any():
        ys_ = np.flatnonzero(dans.any(1)); bloc = slice(ys_.min(), ys_.max() + 1)
        hsv = np.asarray(Image.fromarray(page[bloc]).convert('HSV')).astype(np.float32) / 255
        prend = commun.teinte_ciel(hsv) | commun.nuage(hsv)                       # ciel et nuages ; un élément entier reste
        for x, yc in coutures:                                                     # un élément que la couture coupe (il la touche,
            y = yc - bloc.start                                                    # à 2 rangées près) se referme ; un élément entier
            if not prend[y - 2:y + 2, x].all(): prend[max(0, y - COUPE):y + COUPE, x] = True   # tout proche n'y entre pas
        masque[bloc][..., 3][dans[bloc] & prend] = 0
    Image.fromarray(masque).save(sortie.with_name(sortie.stem + '_a-repeindre.png'))
    json.dump(dict(hauteur=H, largeur=W, ecrans=[dict(fichier=str(f), y=int(y), hauteur=int(im.shape[0])) for f, y, im in zip(entrees, ys, ims)],
                   raccords=infos), open(sortie.with_suffix('.json'), 'w'), indent=1, ensure_ascii=False)
    if zooms:
        zooms.mkdir(parents=True, exist_ok=True)
        for k, rac in enumerate(infos, 1):
            yc = sum(rac['bande']) // 2; y0 = int(np.clip(yc - 200, 0, max(0, H - 400)))
            Image.fromarray(page[y0:y0 + 400]).save(zooms / f'raccord-{k}.png')
    for k, rac in enumerate(infos, 1):
        print(f"raccord {k} : chevauchement {rac['chevauchement']}, bande rangées {rac['bande'][0]} à {rac['bande'][1]}, demi-bande "
              f"{rac['demi_bande_min']} à {DEMI} (médiane {rac['demi_bande_mediane']:.0f}), propre sur {rac['propre']:.0%} de la "
              f"largeur (bruit du ciel {rac['bruit_du_ciel']}), retirés {rac['retraits']} px, "
              f"à repeindre {len(rac['a_repeindre'])} : {rac['a_repeindre'][:6]}")
    print(f"{sortie.name} : {W} × {H}")
    sys.exit(1 if any(rac['a_repeindre'] for rac in infos) else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
