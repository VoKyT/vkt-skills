#!/usr/bin/env python3
"""Couper un kit dessiné en trois tranches (embout gauche, boucle, embout droit), mesurer leur raccord et l'ajuster au calcul
(skill etirer-en-tranches).

Usage : trancher.py <kit.png> <sortie/> [--ajuster] ; un kit de neuf morceaux : trancher.py <kit.png> <sortie/> --grille 3x3 [--ajuster]
(coin-hg.png … coin-bd.png et leurs raccords, voir main_kit et la partie « Neuf tranches » plus bas).
Écrit gauche.png, boucle.png et droite.png ; imprime en JSON le raccord (px), l'écart de couleur aux joints (ΔE médian) et le
rapport largeur / hauteur de chaque tranche, à recopier dans le CSS. Code 1 si le raccord dépasse 2 px ou l'écart 3 ; code 2 si
le kit n'a pas trois morceaux.
Lancer : uv run -q --with Pillow --with numpy python trancher.py …

Les trois joints : boucle|boucle (la boucle répétée), gauche|boucle, boucle|droite. Le raccord est le plus grand écart vertical
du contour haut ou bas entre les deux colonnes qui se touchent à un joint ; le contour d'une colonne, ses premier et dernier
pixels opaques (alpha ≥ 128). --ajuster, sans nouvelle génération : choisit ensemble les coupes de la boucle (deux colonnes de
même contour, à 1 px près sur sept colonnes) et des embouts (la forme de leur fin suit celle de la boucle) ; plie chaque embout
près de sa coupe sur le contour de la boucle (niveau et pente) ; fond les couleurs du dedans là où l'ombre ne raccorde pas ; en
dernier recours, fond quelques colonnes entières à un joint qui dépasse encore.
"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

SEUIL = 8                      # alpha sous lequel une colonne sépare deux morceaux du kit
OPAQUE = 128                   # alpha d'un pixel qui compte dans le contour
RACCORD_MAX, ECART_MAX = 2, 3.0
COUTURE_MAX = 1.0              # ΔE de l'ombre à un joint (90e centile du dedans) au-delà duquel ses couleurs se fondent : 1,7 se voyait au zoom ×4
FENETRE = 3                    # colonnes de part et d'autre comparées pour couper la boucle : le contour suit la même pente
FORME = 16                     # colonnes comparées côté embout : la forme du contour, à un décalage près (le pli le rattrape)
PLI = 0.25                     # poids du décalage à plier face à la forme : un pli doux coûte moins qu'une pente contraire (un V)
BORD_MAX = 0.3                 # part de la largeur d'un embout qu'on peut rogner côté coupe pour qu'il raccorde à la boucle


def _rgba(im):
    return np.asarray(im.convert('RGBA'))


def trancher(kit):
    """Les trois morceaux du kit, de gauche à droite, séparés par des colonnes d'alpha < SEUIL, recadrés sur la même bande verticale
    (l'union de leurs boîtes). ValueError si le kit n'a pas exactement trois morceaux."""
    kit = kit.convert('RGBA'); a = _rgba(kit)[..., 3]; plein = a >= SEUIL
    bords = np.flatnonzero(np.diff(np.r_[0, plein.any(0).astype(np.int8), 0]))
    morceaux = list(zip(bords[::2], bords[1::2]))
    if len(morceaux) != 3:
        msg = f'{len(morceaux)} morceau(x) au lieu de 3'
        if ((a > 0) & (a < SEUIL * 2)).mean() > 0.2: msg += " : voile d'alpha sur la toile, passer nettoyer-alpha.py d'abord"
        raise ValueError(msg)
    rangees = np.flatnonzero(plein.any(1)); y0, y1 = int(rangees[0]), int(rangees[-1]) + 1
    return tuple(kit.crop((int(x0), y0, int(x1), y1)) for x0, x1 in morceaux)


def _contours(im):
    """Par colonne : bord haut et bord bas, au sous-pixel (là où l'alpha passe OPAQUE, interpolé entre deux rangées ; NaN sans pixel
    opaque), et la colonne est-elle pleine (opaque d'un seul tenant entre les deux, claire au milieu : ni trou, ni trait vertical de
    contour le long d'une coupe). Le sous-pixel garde lisse un contour antialiasé : arrondi au pixel, le pli le dentelait."""
    p = _rgba(im); a = p[..., 3].astype(float); op = a >= OPAQUE; h, w = op.shape; un = op.any(0)
    t = op.argmax(0); b = h - 1 - op[::-1].argmax(0); x = np.arange(w)
    a_t, a_avant = a[t, x], a[np.maximum(t - 1, 0), x]; a_b, a_apres = a[b, x], a[np.minimum(b + 1, h - 1), x]
    haut = t - np.where(t > 0, (a_t - OPAQUE) / np.maximum(a_t - a_avant, 1), 0.5)
    bas = b + np.where(b < h - 1, (a_b - OPAQUE) / np.maximum(a_b - a_apres, 1), 0.5)
    haut, bas = np.where(un, haut, np.nan), np.where(un, bas, np.nan)
    luma = p[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000; pleine = np.zeros(w, bool)
    for c in np.flatnonzero(un):
        pleine[c] = op[t[c]:b[c] + 1, c].all() and np.median(luma[t[c]:b[c] + 1, c]) > 150
    return haut, bas, pleine


def _bords(im):
    """Première et dernière colonne qui ont un pixel opaque."""
    cols = np.flatnonzero((_rgba(im)[..., 3] >= OPAQUE).any(0)); return int(cols[0]), int(cols[-1])


def _joints(g, b, d):
    """Les trois joints, chacun ((image, colonne), (image, colonne)) : la colonne de gauche touche celle de droite."""
    if not g.height == b.height == d.height: raise ValueError('les trois tranches doivent avoir la même hauteur (même bande)')
    (_, gd), (bg, bd), (dg, _) = _bords(g), _bords(b), _bords(d)
    return [((b, bd), (b, bg)), ((g, gd), (b, bg)), ((b, bd), (d, dg))]


def _profil(im, x):
    op = _rgba(im)[:, x, 3] >= OPAQUE; ys = np.flatnonzero(op); return int(ys[0]), int(ys[-1])


def raccord(gauche, boucle, droite):
    """Plus grand écart vertical (px) du contour haut ou bas aux trois joints."""
    ecarts = []
    for (ia, xa), (ib, xb) in _joints(gauche, boucle, droite):
        (ta, ba), (tb, bb) = _profil(ia, xa), _profil(ib, xb); ecarts.append(max(abs(ta - tb), abs(ba - bb)))
    return max(ecarts)


def _lab(rgb):
    """sRGB (0 à 255) vers Lab (D65)."""
    c = np.asarray(rgb, float) / 255; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883]); f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def _delta(pa, xa, pb, xb):
    """ΔE76 médian entre deux colonnes (tableaux RGBA), sur les rangées opaques dans les deux."""
    m = (pa[:, xa, 3] >= OPAQUE) & (pb[:, xb, 3] >= OPAQUE)
    if not m.any(): return float('inf')
    return float(np.median(np.linalg.norm(_lab(pa[m, xa, :3]) - _lab(pb[m, xb, :3]), axis=-1)))


def ecart_couleur(gauche, boucle, droite):
    """Plus grand des ΔE médians aux trois joints."""
    return round(max(_delta(_rgba(ia), xa, _rgba(ib), xb) for (ia, xa), (ib, xb) in _joints(gauche, boucle, droite)), 2)


def _decale(v, k):
    """v[x + k], NaN hors de v."""
    out = np.full(v.shape, np.nan)
    if k >= 0: out[:len(v) - k] = v[k:]
    else: out[-k:] = v[:k]
    return out


def _ecart(t1, b1, t2, b2):
    """Écart de contour (px) entre deux colonnes, haut et bas ; NaN hors des morceaux."""
    return np.fmax(np.abs(t1 - t2), np.abs(b1 - b2))


def _prend(v, x):
    """v[x] pour des indices qui peuvent sortir de v (NaN dehors)."""
    x = np.asarray(x); ok = (x >= 0) & (x < len(v)); out = np.full(x.shape, np.nan); out[ok] = v[x[ok]]; return out


def _coupes(gauche, boucle, droite, profil=None, fenetre=FENETRE, debord=None):
    """Les quatre coupes (i, j, cg, cd) choisies ensemble : la boucle gardée en [i, j), l'embout gauche jusqu'à cg compris, le droit
    depuis cd. La colonne j (début de la boucle suivante) a le contour de i sur FENETRE colonnes de part et d'autre, à 1 px près (2
    si rien ne tient), sa pente est douce ; la fin de l'embout gauche a la forme de la boucle avant j, le début du droit celle de
    la boucle depuis i (FORME colonnes, à un décalage près, compté PLI fois : le pli le rattrape), rognés de BORD_MAX de leur
    largeur au plus côté coupe. Parmi les coupes dont les embouts raccordent le mieux : écart de couleur entre i et j sous la
    moitié du seuil, puis la boucle la plus large. debord (kit 3 × 3) : une coupe d'embout dont le contour s'écarte de plus de
    `debord` de celui de la boucle (médiane) n'en est pas une (le coin de Nano Banana 3, coupé dans sa barre, s'y pliait de 20 px).
    None sans coupe possible."""
    profil = profil or _contours                                                 # un kit 3 × 3 donne le sien (_profil_kit)
    hb, bb, pb = profil(boucle); hg, bg, pg = profil(gauche); hd, bd, pd = profil(droite); w = boucle.width
    I = np.arange(0, int(w * 0.35)); J = np.arange(int(w * 0.65), w)
    D = np.zeros((I.size, J.size))
    for k in range(-fenetre, fenetre + 1):
        D = np.fmax(D, _ecart(_prend(hb, I + k)[:, None], _prend(bb, I + k)[:, None], _prend(hb, J + k)[None], _prend(bb, J + k)[None]))
    pente = np.fmax(np.abs(hb - _decale(hb, -1)), np.abs(bb - _decale(bb, -1)))   # entre j - 1 et j
    ok = pb[I][:, None] & pb[J][None] & (pente[J][None] <= 1) & ~np.isnan(D)
    CG = [x for x in range(gauche.width - 1, gauche.width - 1 - max(1, int(gauche.width * BORD_MAX)), -1) if pg[x]]
    CD = [x for x in range(0, max(1, int(droite.width * BORD_MAX))) if pd[x]]
    if debord is not None:
        niveau = np.nanmedian(hb); CG = [x for x in CG if abs(hg[x] - niveau) <= debord]; CD = [x for x in CD if abs(hd[x] - niveau) <= debord]
    if not CG or not CD: return None
    # l'embout gauche a la forme de la boucle d'avant j : g(cg - k) - g(cg) ~ boucle(j - 1 - k) - boucle(j - 1), k < FORME ; le droit,
    # celle d'après i : d(cd + k) - d(cd) ~ boucle(i + k) - boucle(i) ; plus PLI fois le décalage à plier
    CG, CD = np.array(CG), np.array(CD)
    Dg = PLI * _ecart(hg[CG][None], bg[CG][None], hb[J - 1][:, None], bb[J - 1][:, None])
    Dd = PLI * _ecart(hd[CD][None], bd[CD][None], hb[I][:, None], bb[I][:, None])
    fg, fd = np.zeros_like(Dg), np.zeros_like(Dd)
    for k in range(FORME):
        fg = np.fmax(fg, _ecart((_prend(hg, CG - k) - hg[CG])[None], (_prend(bg, CG - k) - bg[CG])[None],
                                (_prend(hb, J - 1 - k) - hb[J - 1])[:, None], (_prend(bb, J - 1 - k) - bb[J - 1])[:, None]))
        fd = np.fmax(fd, _ecart((_prend(hd, CD + k) - hd[CD])[None], (_prend(bd, CD + k) - bd[CD])[None],
                                (_prend(hb, I + k) - hb[I])[:, None], (_prend(bb, I + k) - bb[I])[:, None]))
    Dg, Dd = Dg + fg, Dd + fd
    S = np.fmax(Dg.min(1)[None, :], Dd.min(1)[:, None])                          # meilleur raccord des embouts, par paire (i, j)
    for tolerance in (1, RACCORD_MAX):
        u, v = np.nonzero(ok & (D <= tolerance))
        if u.size: break
    else:
        return None
    meilleurs = S[u, v] <= S[u, v].min() + 1; u, v = u[meilleurs], v[meilleurs]; p = _rgba(boucle)
    notes = [(_delta(p, int(I[a]), p, int(J[c])), a, c) for a, c in zip(u, v)]
    nettes = [n for n in notes if n[0] <= ECART_MAX / 2]
    _, a, c = max(nettes, key=lambda n: J[n[2]] - I[n[1]]) if nettes else min(notes)
    # embouts : la coupe la plus proche du bord parmi celles qui raccordent à 0,5 px du mieux
    cg = next(CG[x] for x in range(len(CG)) if Dg[c, x] <= Dg[c].min() + 0.5)
    cd = next(CD[x] for x in range(len(CD)) if Dd[a, x] <= Dd[a].min() + 0.5)
    return int(I[a]), int(J[c]), cg, cd


def _plier(e, cote, haut_cible, bas_cible):
    """L'embout plié en hauteur près de sa coupe (cote 'droit' pour l'embout gauche) : la colonne à k colonnes de la coupe glisse vers
    le contour de la boucle à la même distance du joint (haut_cible[k], bas_cible[k]), de rien au bout de la zone à tout à la coupe
    (rampe douce) ; l'embout prend ainsi le niveau et la pente de la boucle, sans V. Le reste de l'embout ne bouge pas."""
    haut, bas, _ = _contours(e); w, h = e.size; x0 = w - 1 if cote == 'droit' else 0
    dt, db = haut_cible[0] - haut[x0], bas_cible[0] - bas[x0]
    n = int(min(max(6 * max(abs(dt), abs(db)), 32), w // 2)); xs = [x0 - k if cote == 'droit' else x0 + k for k in range(n)]
    if all(haut_cible[k] == haut[x] and bas_cible[k] == bas[x] for k, x in enumerate(xs)): return e
    p = np.asarray(e.convert('RGBa')).astype(float); q = p.copy(); ys = np.arange(h, dtype=float)
    for k, x in enumerate(xs):
        if np.isnan(haut[x]) or np.isnan(haut_cible[k]) or np.isnan(bas_cible[k]): continue
        r = 1 - k / n; r = r * r * (3 - 2 * r)
        t, b = haut[x], bas[x]; t2, b2 = t + (haut_cible[k] - t) * r, b + (bas_cible[k] - b) * r
        src = t + (ys - t2) * (b - t) / max(b2 - t2, 1)                          # rangée source de chaque rangée pliée
        for c in range(4): q[:, x, c] = np.interp(src, ys, p[:, x, c], left=0, right=0)
    return Image.fromarray(q.round().clip(0, 255).astype(np.uint8), 'RGBa').convert('RGBA')


def _meme_bande(images):
    """Les images (même hauteur) recadrées ensemble sur l'union de leurs boîtes."""
    rangees = np.flatnonzero(np.any([(_rgba(t)[..., 3] >= SEUIL).any(1) for t in images], axis=0))
    return [t.crop((0, int(rangees[0]), t.width, int(rangees[-1]) + 1)) for t in images]


def _mauvais(ia, xa, ib, xb):
    (ta, ba), (tb, bb) = _profil(ia, xa), _profil(ib, xb)
    return max(abs(ta - tb), abs(ba - bb)) > RACCORD_MAX or _delta(_rgba(ia), xa, _rgba(ib), xb) > ECART_MAX


def _fondre(g, b, d, boucle, i, j):
    """En dernier recours, à chaque joint qui ne raccorde pas encore (contour ou couleur), fond n colonnes vers les colonnes de la
    boucle qui les suivraient dans la boucle répétée : l'embout gauche vers boucle[j - n, j) (le contour sur lequel il est plié), le
    droit vers boucle[i, i + n), la fin de la boucle vers boucle[i - n, i)."""
    n = max(4, b.height // 8); o = _rgba(boucle).astype(float)
    G, B, D = (_rgba(im).astype(float) for im in (g, b, d))
    def fondu(p, xs, src):
        for k, (x, y) in enumerate(zip(xs, src)): w = (k + 1) / (len(xs) + 1); p[:, x] = (1 - w) * p[:, x] + w * o[:, y]
    m = min(n, i, b.width)                                                       # chaque fondu borné à sa tranche et à la boucle
    if m and _mauvais(b, b.width - 1, b, 0): fondu(B, range(b.width - m, b.width), range(i - m, i))
    m = min(n, g.width, j)
    if _mauvais(g, g.width - 1, b, 0): fondu(G, range(g.width - m, g.width), range(j - m, j))
    m = min(n, d.width, boucle.width - i)
    if _mauvais(b, b.width - 1, d, 0): fondu(D, range(m - 1, -1, -1), range(i + m - 1, i - 1, -1))
    return tuple(Image.fromarray(a.round().astype(np.uint8), 'RGBA') for a in (G, B, D))


def _interieur(p, marge=3):
    """Pixels du dedans d'un tableau RGBA : opaques et clairs, à plus de `marge` rangées de tout autre pixel de leur colonne (ni
    contour noir, ni sa frange antialiasée, grise mais claire)."""
    m = (p[..., 3] >= 250) & (p[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000 > 150); e = m.copy()
    for k in range(1, marge + 1):
        e[k:] &= m[:-k]; e[:-k] &= m[k:]; e[:k] = False; e[-k:] = False
    return e


def _couture(pa, xa, pb, xb):
    """ΔE76 au 90e centile entre deux colonnes, sur les rangées du dedans dans les deux : l'ombre d'un joint, que la médiane (surtout
    du blanc) ne voit pas."""
    m = _interieur(pa)[:, xa] & _interieur(pb)[:, xb]
    if not m.any(): return 0.0
    return float(np.percentile(np.linalg.norm(_lab(pa[m, xa, :3]) - _lab(pb[m, xb, :3]), axis=-1), 90))


def _fondre_couleurs(g, b, d, boucle, i):
    """À chaque joint dont l'ombre ne raccorde pas (COUTURE_MAX), fond les couleurs du dedans sur n colonnes vers celles de la boucle
    d'origine qui les entourent dans le dessin (avant i pour l'embout gauche et la fin de la boucle, depuis i pour l'embout droit) ;
    le contour noir ne bouge pas."""
    n = max(8, b.height // 4); o = _rgba(boucle); oi = _interieur(o); o = o.astype(float)
    avant = [i - 1 - k if i - 1 - k >= 0 else i for k in range(n)][::-1]         # la boucle d'avant i, du plus loin au plus près
    def fondu(im, xs, src, poids):
        p = _rgba(im); pi = _interieur(p); q = p.astype(float)
        for x, y, w in zip(xs, src, poids):
            m = pi[:, x] & oi[:, y]; q[m, x, :3] = (1 - w) * q[m, x, :3] + w * o[m, y, :3]
        return Image.fromarray(q.round().astype(np.uint8), 'RGBA')
    monte = [((k + 1) / n) ** 2 * (3 - 2 * (k + 1) / n) for k in range(n)]        # rampe douce, 1 au joint
    if _couture(_rgba(b), b.width - 1, _rgba(b), 0) > COUTURE_MAX and n < b.width:
        b = fondu(b, range(b.width - n, b.width), avant, monte)
    if _couture(_rgba(g), g.width - 1, _rgba(b), 0) > COUTURE_MAX and n < g.width:
        g = fondu(g, range(g.width - n, g.width), avant, monte)
    if _couture(_rgba(b), b.width - 1, _rgba(d), 0) > COUTURE_MAX and n < d.width:
        d = fondu(d, range(n), [min(i + k, boucle.width - 1) for k in range(n)], monte[::-1])
    return g, b, d


def ajuster(gauche, boucle, droite):
    """Les trois tranches réglées au calcul, sans nouvelle génération : coupes choisies ensemble, embouts pliés sur le contour de la
    boucle près de leur coupe, couleurs du dedans fondues aux joints dont l'ombre ne raccorde pas, colonnes entières fondues en
    dernier recours. Sans coupe possible, les tranches reviennent telles quelles (le raccord le dira)."""
    coupes = _coupes(gauche, boucle, droite)
    if coupes is None: return gauche, boucle, droite
    i, j, cg, cd = coupes; h = boucle.height
    b = boucle.crop((i, 0, j, h))
    hb, bb, _ = _contours(boucle); k = np.arange(max(gauche.width, droite.width))
    g = _plier(gauche.crop((0, 0, cg + 1, h)), 'droit', _prend(hb, j - 1 - k), _prend(bb, j - 1 - k))   # la boucle d'avant j
    d = _plier(droite.crop((cd, 0, droite.width, h)), 'gauche', _prend(hb, i + k), _prend(bb, i + k))  # la boucle depuis i
    g, b, d = _fondre_couleurs(g, b, d, boucle, i)
    g, b, d = _fondre(g, b, d, boucle, i, j)
    return tuple(_meme_bande([g, b, d]))


# ── Neuf tranches (--grille 3x3) : un kit de neuf morceaux séparés en grille 3 × 3 (quatre coins posés une fois, quatre bords
#    répétés, un centre en aplat), posé en neuf couches CSS qui se chevauchent d'un pixel. Chaque bord et ses deux coins forment un
#    kit du nuage-titre, ramené au même sens (le dehors en haut) : rangées du haut et du bas, colonnes par transposition. ──

DEDANS = 8.0                   # ΔE à la couleur du centre au-delà duquel un pixel opaque est du bord dessiné (trait, rebord, liseré)
APLAT = (2, 6)                 # le dedans passe à la couleur du centre à partir de 6 px du bord dessiné, en fondu depuis 2 px
DEHORS = 4                     # px transparents gardés du côté du dehors de chaque morceau : au ras, le contour d'une crête touchait la
                               # rangée 0, son sous-pixel était faux (−0,5) et un pli ne pouvait pas le remonter (une marche de 1 px)
DEBORD = 8                     # px : un morceau dont le contour, près d'un joint, est plus haut que celui d'un voisin de plus que cela
                               # déborde (barre plus large que la carte, face de l'éphéméride : 33 px) ; les écarts de dessin des kits
                               # réels sans débord font 2 px au plus (huit kits, 2026-12-11), le pli les rattrape ; débords : 21 à 33 px
MARGE_COIN = 16               # px gardés après la courbe d'un coin (là où ses traits deviennent droits), côté coupe ; à 8, le reflet
                               # dessiné d'un coin de Nano Banana 3 entrait dans le fondu, 12 tient sur les quatre kits ; 16 en réserve
FILET = 1.0                    # ΔE médian des pixels clairs d'une ligne coupée à la ligne trois pixels plus loin au-delà duquel elle est
                               # un filet (les kits du mois éclaircissent de 1,3 à 3 la colonne de chaque coupe)
FRANGE = 4                     # px rognés au plus sur un côté coupé : frange d'alpha partiel ou filet gris que le dessin y laisse
RAMPE_KIT = (12, 48)           # zone d'un pli de kit : 12 colonnes par px d'écart, 48 au moins (à 6 et 32, un S se voyait au zoom ×4)
FENETRE_KIT = 12               # colonnes de part et d'autre comparées pour couper un bord : à 3 (le nuage) puis 8, deux coupes symétriques
                               # autour d'une bosse raccordaient à 1 px près et raccourcissaient la bosse de 7 puis 3 px (essai à 80 px de période)
TRAIT = 128                    # luma (composée sur blanc) sous laquelle un pixel est d'un trait : contour noir, trait violet du rebord
TRAITS_MAX = 0.5               # px : saut d'un trait à un joint (coin|bord, bord|bord) ; 1,4 px se voyait au zoom ×4 (2026-12-09)
DENTS_MAX = 0.6                # px : zigzag d'un trait près d'une coupe (deux secondes différences voisines de signes contraires, la
                               # plus petite) ; kits réels bruts 0,06 au plus, pliés à la fin du bord 0,8 à 2,1 (dents vues au zoom
                               # ×4, 2026-12-09) ; un panneau synthétique suréchantillonné ×4 en fait 0,4 à 0,55
TACHES_MAX = 1.5               # L* : saut de la clarté médiane d'une bande claire (rebord, dedans) d'une colonne à la suivante ; une
                               # plaque claire du fondu sautait de 3
ZONE_KIT = 64                  # colonnes de chaque côté d'un joint où se lisent dents et taches
NOMS = (('coin-hg', 'haut', 'coin-hd'), ('gauche', 'centre', 'droite'), ('coin-bg', 'bas', 'coin-bd'))
COUPES = {'coin-hg': 'db', 'haut': 'gdb', 'coin-hd': 'gb', 'gauche': 'hbd', 'centre': 'hbgd', 'droite': 'hbg',
          'coin-bg': 'dh', 'bas': 'gdh', 'coin-bd': 'gh'}                     # côtés coupés de chaque morceau (h, b, g, d)
_T, _V = Image.Transpose.TRANSPOSE, Image.Transpose.FLIP_TOP_BOTTOM
TRIOS = ((('coin-hg', 'haut', 'coin-hd'), ()), (('coin-bg', 'bas', 'coin-bd'), (_V,)),
         (('coin-hg', 'gauche', 'coin-bg'), (_T,)), (('coin-hd', 'droite', 'coin-bd'), (_T, _V)))   # le dehors ramené en haut


def _tourner(im, sens):
    for s in sens: im = im.transpose(s)
    return im


def _detourner(im, sens):
    for s in reversed(sens): im = im.transpose(s)
    return im


def _passages(v, mini=6):
    """Passages vrais d'un vecteur booléen, (début, fin exclue), d'au moins `mini` éléments (une poussière ne fait pas un morceau)."""
    d = np.diff(np.r_[0, v.astype(np.int8), 0]); return [(int(a), int(b)) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a >= mini]


def _recadrer(im):
    a = _rgba(im)[..., 3] >= SEUIL; ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    return im.crop((int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1))


def _couleur_centre(centre):
    p = _rgba(centre); return np.median(p[p[..., 3] >= 250][:, :3], 0)


def _rogner_coupes(im, cotes):
    """Rogne chaque côté coupé de sa frange (FRANGE px au plus) : la ligne du bord tant qu'un de ses pixels, là où la ligne trois
    pixels plus loin est opaque (dedans et trait), est transparent en partie ou d'une autre couleur qu'elle (un filet gris), ou que
    ses pixels clairs s'en écartent en bloc (FILET, un filet clair)."""
    for c in cotes:
        for _ in range(FRANGE):
            p = _rgba(im); h, w = p.shape[:2]
            if min(h, w) <= 8: break
            ligne, dedans = {'h': (p[0], p[3]), 'b': (p[-1], p[-4]), 'g': (p[:, 0], p[:, 3]), 'd': (p[:, -1], p[:, -4])}[c]
            ok = dedans[:, 3] >= 250                                                 # le dessin, dedans et trait compris
            de = np.linalg.norm(_lab(ligne[:, :3]) - _lab(dedans[:, :3]), axis=-1)
            clairs = ok & (ligne[:, 3] >= 250) & (dedans[:, :3].astype(int) @ np.array([299, 587, 114]) // 1000 > 150)
            filet = clairs.sum() >= 8 and np.median(de[clairs]) > FILET
            if not (ok & ((ligne[:, 3] < 250) | (de > DEDANS))).any() and not filet: break
            im = im.crop({'h': (0, 1, w, h), 'b': (0, 0, w, h - 1), 'g': (1, 0, w, h), 'd': (0, 0, w - 1, h)}[c])
    return im


def trancher_kit(kit):
    """Les neuf morceaux d'un kit 3 × 3, dans l'ordre de NOMS, chacun recadré sur son dessin, rogné de la frange de ses côtés coupés
    et bordé de DEHORS px transparents de ses côtés du dehors : trois bandes de rangées séparées par des rangées d'alpha < SEUIL, trois
    morceaux par bande. ValueError sinon."""
    kit = kit.convert('RGBA'); a = _rgba(kit)[..., 3] >= SEUIL; rangs = _passages(a.any(1))
    if len(rangs) != 3: raise ValueError(f"{len(rangs)} rangée(s) de morceaux au lieu de 3 : pas un kit 3 × 3")
    m = {}
    for (y0, y1), noms in zip(rangs, NOMS):
        cols = _passages(a[y0:y1].any(0))
        if len(cols) != 3: raise ValueError(f'{len(cols)} morceau(x) dans la rangée de « {noms[1]} » au lieu de 3')
        for (x0, x1), n in zip(cols, noms): m[n] = _recadrer(kit.crop((x0, y0, x1, y1)))
    sortie = {}
    for n in (n for ligne in NOMS for n in ligne):
        im = _rogner_coupes(m[n], COUPES[n]); dehors = [c for c in 'hbgd' if c not in COUPES[n]]
        p = np.pad(_rgba(im), ((DEHORS * ('h' in dehors), DEHORS * ('b' in dehors)), (DEHORS * ('g' in dehors), DEHORS * ('d' in dehors)), (0, 0)))
        sortie[n] = Image.fromarray(p, 'RGBA')
    return sortie


def _fins(bord):
    """Par colonne : la première rangée du dedans sous le bord dessiné (trois rangées du dedans de suite) ; NaN sans dedans."""
    ok = ~bord; haut = ok.copy(); haut[:-1] &= ok[1:]; haut[:-2] &= ok[2:]; haut[-2:] = False
    return np.where(haut.any(0), haut.argmax(0), np.nan)


def _profil_kit(couleur):
    """Le profil d'un morceau ramené le dehors en haut, par colonne : contour extérieur (au sous-pixel), fin du bord dessiné (trait,
    rebord, trait intérieur : la première rangée du dedans), colonne pleine (opaque du contour au bas, de médiane plus claire qu'un
    trait : luma ≥ TRAIT). Au seuil de 150, la barre rose de l'éphéméride (luma 148) n'était pas pleine : son bord ne se coupait pas."""
    lab = _lab(couleur)
    def profil(im):
        p = _rgba(im); haut, _, _ = _contours(im); op = p[..., 3] >= OPAQUE
        fin = _fins((p[..., 3] < 250) | (np.linalg.norm(_lab(p[..., :3]) - lab, axis=-1) > DEDANS))
        luma = p[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000; pleine = np.zeros(im.width, bool)
        for x in np.flatnonzero(~np.isnan(haut)):
            t = int(math.ceil(haut[x])); pleine[x] = op[t:, x].all() and np.median(luma[t:, x]) >= TRAIT
        return haut, fin, pleine
    profil.couleur = couleur                                                    # la couleur du centre, pour _courbe_bande
    return profil


def _combler(t):
    """Chaque trait (rangée de t) comblé à ses colonnes NaN (un autre compte de traits), en ligne entre ses voisines. Les passages
    bruts sont propres (seconde différence 0,2 px au plus) : lissés, ils décalaient le joint d'un tiers de pixel ; c'était la fin du
    bord, entière et bruitée, qui dentait les coins pliés (2026-12-09)."""
    t = t.copy(); x = np.arange(t.shape[1])
    for r in t:
        ok = ~np.isnan(r)
        if ok.any(): r[:] = np.interp(x, x[ok], r[ok])
    return t


def _plier_bord(e, cote, cible):
    """Le morceau plié près de sa coupe (cote 'droit' : la coupe à droite) : chaque trait (bords du contour et du trait du rebord,
    _traits, comblés) de la colonne à k colonnes de la coupe glisse vers la cible (n, k) au même k, de rien au bout de la zone à tout à
    la coupe (rampe douce) ; entre deux bords de trait la colonne s'étire en ligne, au-delà elle suit le plus proche. Pliés sur le
    contour et la fin du bord seuls, le trait violet du mois gardait sa marche (1,4 px). Morceau et cible d'un autre compte de
    traits : le premier et le dernier bord seuls."""
    w, h = e.size; x0 = w - 1 if cote == 'droit' else 0; zone = range(x0 - w // 2 + 1, x0 + 1) if cote == 'droit' else range(0, w // 2)
    p = np.asarray(e.convert('RGBa')).astype(float); t = np.full((0, w), np.nan)
    tz = _traits(_rgba(e)[:, zone.start:zone.stop])
    if tz.shape[0]: t = np.full((tz.shape[0], w), np.nan); t[:, zone.start:zone.stop] = _combler(tz)
    if t.shape[0] != cible.shape[0]:
        if min(t.shape[0], cible.shape[0]) < 2: return e
        t, cible = t[[0, -1]], cible[[0, -1]]
    if np.isnan(t[:, x0]).any() or np.isnan(cible[:, 0]).any(): return e
    n = int(min(max(RAMPE_KIT[0] * np.abs(cible[:, 0] - t[:, x0]).max(), RAMPE_KIT[1]), w // 2, cible.shape[1]))
    q = p.copy(); ys = np.arange(h, dtype=float)
    for k in range(n):
        x = x0 - k if cote == 'droit' else x0 + k; src, c = t[:, x], cible[:, k]
        if np.isnan(src).any() or np.isnan(c).any(): continue
        r = 1 - k / n; r = r * r * (3 - 2 * r); dst = src + (c - src) * r
        dst = np.maximum.accumulate(dst + np.arange(len(dst)) * 1e-3)                     # jamais retournée
        y = np.interp(ys, np.r_[dst[0] - 1e4, dst, dst[-1] + 1e4], np.r_[src[0] - 1e4, src, src[-1] + 1e4])
        for ch in range(4): q[:, x, ch] = np.interp(y, ys, p[:, x, ch], left=0, right=p[-1, x, ch])
    return Image.fromarray(q.round().clip(0, 255).astype(np.uint8), 'RGBa').convert('RGBA')


def _colonnes(t, x):
    """t[:, x] pour des colonnes qui peuvent sortir de t (NaN dehors)."""
    x = np.asarray(x); ok = (x >= 0) & (x < t.shape[1]); out = np.full((t.shape[0], x.size), np.nan); out[:, ok] = t[:, x[ok]]; return out


def _replier_bande(b):
    """Le bord répété replié sur lui-même : sa fin glisse (tous ses traits, en rampe douce) jusqu'au profil de son début, pour que le
    joint d'une tuile à la suivante soit exact ; les coupes, choisies à 1 px près, laissaient une marche de 1 px au zoom ×4."""
    t = _combler(_traits(_rgba(b))); w = b.width
    if not t.shape[0]: return b
    return _plier_bord(b, "droit", _colonnes(t, w - 1 - np.arange(w)) + (t[:, :1] - t[:, -1:]))


def _prolonger(im, cote, n):
    """L'image prolongée de n lignes de son côté `cote` ('h', 'b', 'g', 'd'), la ligne du bord répétée."""
    if n <= 0: return im
    p = _rgba(im)
    q = {'b': lambda: np.concatenate([p, np.repeat(p[-1:], n, 0)], 0), 'h': lambda: np.concatenate([np.repeat(p[:1], n, 0), p], 0),
         'd': lambda: np.concatenate([p, np.repeat(p[:, -1:], n, 1)], 1), 'g': lambda: np.concatenate([np.repeat(p[:, :1], n, 1), p], 1)}[cote]()
    return Image.fromarray(np.ascontiguousarray(q), 'RGBA')


def _hauteur(im, h):
    """Le morceau ramené à h rangées : prolongé de sa dernière rangée (le côté coupé), ou rogné du bas (le dedans)."""
    return _prolonger(im, 'b', h - im.height) if im.height < h else im.crop((0, 0, im.width, h))


def _dedans(p, couleur, cotes):
    """Les pixels du dedans d'un morceau : opaques, à DEDANS de la couleur du centre et reliés (4-connexité) à son côté intérieur,
    celui de ses coupes (`cotes`, comme COUPES) ; un reflet du rebord de cette couleur, enclos par le trait du rebord, n'en est pas."""
    proche = (p[..., 3] >= 250) & (np.linalg.norm(_lab(p[..., :3]) - _lab(couleur), axis=-1) <= DEDANS); h, w = proche.shape
    def bout(a, b, n): return slice(n - 8, n) if a in cotes and b not in cotes else slice(0, 8) if b in cotes and a not in cotes else slice(n // 2 - 4, n // 2 + 4)
    r = np.zeros_like(proche); r[bout('b', 'h', h), bout('d', 'g', w)] = True; r &= proche
    while True:
        e = r.copy(); e[1:] |= r[:-1]; e[:-1] |= r[1:]; e[:, 1:] |= r[:, :-1]; e[:, :-1] |= r[:, 1:]; e &= proche
        if (e == r).all(): return r
        r = e


def _eroder(m):
    """Le masque érodé d'un pixel (4-connexité)."""
    e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]; return e


def _aplat(p, couleur, cotes):
    """Le dedans (_dedans) à la couleur du centre : au-delà de APLAT[1] px du bord dessiné (érosions successives), en fondu depuis
    APLAT[0] px ; seuls les pixels opaques bougent, le trait, sa frange et le rebord (son reflet compris) jamais. Le centre et les
    bords se répètent : l'ombre douce d'un dessin près de son trait y ferait des bandes (une croix au milieu du cadre du mois) ; un
    reflet du rebord aplati y faisait un rectangle clair (coins de Nano Banana 3, 2026-12-09)."""
    m = _dedans(p, couleur, cotes); d = np.zeros(m.shape)                       # 0 sur le bord dessiné
    for k in range(1, APLAT[1] + 1):
        e = _eroder(m); d[m & ~e] = k; m = e
    d[m] = APLAT[1] + 1
    poids = (np.clip((d - APLAT[0]) / (APLAT[1] - APLAT[0]), 0, 1) * (p[..., 3] >= 250))[..., None]
    q = p.astype(float); q[..., :3] += poids * (np.asarray(couleur, float) - q[..., :3])
    return q.round().clip(0, 255).astype(np.uint8)


def _etendue(v, cote, ecart):
    """Colonnes que prend la courbe d'un coin, le dehors en haut, comptées de son côté du dehors (cote : côté de sa coupe), lue sur v
    (une rangée par trait ou ligne suivie, une colonne par colonne du coin) : jusqu'à la dernière colonne dont une ligne s'écarte de
    plus de `ecart` de sa hauteur près de la coupe (médiane de 16 colonnes), ou manque ; None sans lignes lisibles près de la coupe."""
    w = v.shape[1]; z = v[:, w - 16:] if cote == 'droit' else v[:, :16]
    if w < 32 or np.isnan(z).all(): return None
    ref = np.nanmedian(z, 1)
    if np.isnan(ref).any(): return None
    mauvais = np.flatnonzero(~(np.abs(v - ref[:, None]).max(0) <= ecart))
    if not mauvais.size: return 0
    return int(mauvais.max() + 1) if cote == 'droit' else int(w - mauvais.min())


def _courbe(e, cote, n, ecart):
    """La courbe d'un coin (_etendue) lue sur ses n traits, ceux du bord (une colonne d'un autre compte n'en est pas)."""
    return _etendue(_traits(_rgba(e), n), cote, ecart) if n else None


def _courbe_bande(e, cote, couleur, ecart):
    """La courbe d'un coin (_etendue) lue sur la fin de son bord dessiné : la première rangée du dedans relié au côté intérieur
    (_dedans : un reflet enclos par le trait du rebord n'en est pas). Elle voit une bande sans trait sombre dessous, que _courbe ne
    voit pas (la bande rose du calendrier papier, kumo, 2026-12-10). None sans bande : aucun pixel opaque, clair (luma ≥ TRAIT),
    loin de la couleur du centre (DEDANS), sur 5 px d'épaisseur ; la frange d'un contour ondulé n'en est pas (lue comme bande, elle
    recoupait 9 px plus loin le coin du trieur-feuille)."""
    p = _rgba(e); lab = _lab(couleur); q = p.astype(float); a = q[..., 3] / 255
    clair = a * (q[..., :3] @ np.array([.299, .587, .114])) + (1 - a) * 255 >= TRAIT
    bande = (p[..., 3] >= 250) & clair & (np.linalg.norm(_lab(p[..., :3]) - lab, axis=-1) > DEDANS)
    if not _eroder(_eroder(bande)).any(): return None
    m = _dedans(p, couleur, 'db' if cote == 'droit' else 'gb')
    return _etendue(np.where(m.any(0), m.argmax(0), np.nan)[None], cote, ecart)


def _recouper_coins(g, b, d, profil):
    """Les deux coins d'un trio recoupés à leur courbe plus MARGE_COIN, côté du dehors gardé, jamais plus étroits que le bord
    dessiné plus l'aplat (APLAT) plus la marge : l'intérieur retiré est de l'aplat que le centre et les bords répétés couvrent. La
    courbe se lit à l'ondulation du bord près (son plus grand écart à sa médiane) plus 1 px. Coins dessinés de 311 px pour une courbe
    de 120 : une plaque blanche ne descendait pas sous 277 px (2026-12-09). Une bande sans trait dont la fin courbe plus loin que les
    traits (_courbe_bande, à 1 px de plus : la fin du bord est au pixel) garde aussi sa courbe, plus la largeur du fondu : le fondu et
    les taches se lisent sur cette largeur avant un joint, et le bout effilé de la bande rose du calendrier papier y laissait une
    tache de 8,7 ; recoupé sur les traits seuls, son coin coupait la bande (coin|bord 14 px, taches 20,9, 2026-12-10)."""
    tb = _traits(_rgba(b)); n = tb.shape[0]
    if not n: return g, d
    ecart = float(np.nanmax(np.abs(tb - np.nanmedian(tb, 1, keepdims=True)))) + 1
    fin = profil(b)[1]; plancher = (int(np.nanmax(fin)) if not np.isnan(fin).all() else 0) + APLAT[1]
    fondu = max(MARGE_COIN, _largeur_fondu(max(g.height, d.height)) + 2)
    def largeur(e, cote):
        c = _courbe(e, cote, n, ecart)
        if c is None: return None
        k = _courbe_bande(e, cote, profil.couleur, ecart + 1); trait = max(c, plancher) + MARGE_COIN
        return max(trait, k + fondu) if k is not None and k > c else trait
    lg, ld = largeur(g, 'droit'), largeur(d, 'gauche')
    if lg is not None: g = g.crop((0, 0, min(g.width, lg), g.height))
    if ld is not None: d = d.crop((max(0, d.width - ld), 0, d.width, d.height))
    return g, d


def _niveau(e, cote):
    """Hauteur médiane du contour d'un morceau (le dehors en haut) sur 16 colonnes près de son joint (cote 'droit' ou 'gauche'), ou
    sur tout le morceau (None : le bord) ; None sans contour."""
    h = _contours(e)[0]; h = h[-16:] if cote == 'droit' else h[:16] if cote == 'gauche' else h
    return None if np.isnan(h).all() else float(np.nanmedian(h))


def _droit(e, cote, b, profil):
    """Colonnes d'un coin (le dehors en haut), comptées depuis sa coupe (cote 'droit' ou 'gauche'), qui prolongent le bord b : son
    compte de traits, contour et fin du bord dessiné à DEBORD des siens ; au-delà, le dessin propre du coin (le bout d'une barre qui
    déborde, sa courbe)."""
    (h, f, _), (hb, fb, _), tb = profil(e), profil(b), _traits(_rgba(b))
    if np.isnan(hb).all() or np.isnan(fb).all() or not tb.shape[0]: return e.width
    ok = ((np.abs(h - np.nanmedian(hb)) <= DEBORD) & (np.abs(f - np.nanmedian(fb)) <= DEBORD)
          & ~np.isnan(_traits(_rgba(e), tb.shape[0])).any(0))
    ok = ok[::-1] if cote == 'droit' else ok
    return int((~ok).argmax()) if not ok.all() else e.width


def _aligner_debord(pieces):
    """Le trio (le dehors en haut) aligné sur le morceau dont le contour, près des joints, est le plus bas : chaque morceau plus haut
    de plus de DEBORD est descendu d'autant, arrondi au pixel (rangées transparentes du côté du dehors) ; le pli rattrape le reste.
    Sans cela, un coin dont la barre déborde de la carte (face de l'éphéméride, 33 px) se pliait sur le bord et perdait son débord,
    ou se coupait dans la barre (Nano Banana 3, 21 px : la rangée du haut perdait le trait sous la barre)."""
    niveaux = [_niveau(e, c) for e, c in zip(pieces, ('droit', None, 'gauche'))]
    if None in niveaux: return pieces
    bas = max(niveaux)
    return [Image.fromarray(np.pad(_rgba(e), ((round(bas - v), 0), (0, 0), (0, 0))), 'RGBA') if bas - v > DEBORD else e
            for e, v in zip(pieces, niveaux)]


def _ajuster_trio(g, b, d, profil):
    """Un bord et ses deux coins, le dehors en haut, réglés comme le kit du nuage-titre : coins recoupés à leur courbe
    (_recouper_coins) ; même hauteur (celle du plus haut coin : le
    plus court prolongé de sa coupe, le bord rogné de son dedans), le bord coupé sur deux colonnes de même profil (contour et fin du
    bord) puis replié sur son début (_replier_bande), les coins rognés côté coupe et pliés sur lui (le gauche sur sa fin, le droit sur
    son début), tous leurs traits suivis (_plier_bord), le rebord fondu à ses joints par écart (_fondre_kit)."""
    g, d = _recouper_coins(g, b, d, profil); g, b, d = _aligner_debord([g, b, d])
    h = max(g.height, d.height); g, b, d = _hauteur(g, h), _hauteur(b, h), _hauteur(d, h)
    coupes = _coupes(g, b, d, profil, FENETRE_KIT, DEBORD)
    if coupes is None: return g, b, d
    i, j, cg, cd = coupes
    b = _replier_bande(b.crop((i, 0, j, h))); tb = _combler(_traits(_rgba(b))); w = b.width; k = np.arange(max(g.width, d.width))
    g = _plier_bord(g.crop((0, 0, cg + 1, h)), 'droit', _colonnes(tb, w - 1 - k))   # sur la fin du bord
    d = _plier_bord(d.crop((cd, 0, d.width, h)), 'gauche', _colonnes(tb, k))        # sur son début
    return _fondre_kit(g, b, d)


def _largeur_fondu(h):
    """Colonnes d'un fondu de couleurs, de chaque côté d'un joint, pour un bord de h rangées."""
    return max(8, h // 4)


def _fondre_kit(g, b, d):
    """Les couleurs fondues aux trois joints d'un bord, le dehors en haut : par rangée, l'écart de couleur d'un côté du joint à l'autre
    (trois colonnes de chaque côté, pixels clairs et opaques des deux, lissé le long des rangées) s'ajoute en rampe douce aux pixels
    clairs des n colonnes qui y mènent : la fin du bord vers son début, le coin gauche vers la fin du bord, le droit vers son début.
    Un écart et non une recopie : la boucle recopiée rangée par rangée posait le rebord d'une autre profondeur, une plaque claire."""
    n = _largeur_fondu(b.height); monte = np.array([((k + 1) / n) ** 2 * (3 - 2 * (k + 1) / n) for k in range(n)])   # 1 au joint
    def clairs(p):
        op = p[..., 3] >= 250; luma = p[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000; trait = op & (luma < TRAIT); pres = trait.copy()
        for k in (1, 2): pres[k:] |= trait[:-k]; pres[:-k] |= trait[k:]
        return op & ((luma > 150) | ((luma >= TRAIT) & ~pres))     # une bande d'un ton moyen (la barre rose, luma 148), pas la frange d'un trait
    def ecart(pa, xa, pb, xb):
        ok = clairs(pa)[:, xa].all(1) & clairs(pb)[:, xb].all(1)
        o = np.where(ok[:, None], pb[:, xb, :3].astype(float).mean(1) - pa[:, xa, :3].astype(float).mean(1), 0.0).clip(-24, 24)
        return o
    def fondre(p, xs, o, poids):
        q = p.astype(float); c = clairs(p)
        for x, wt in zip(xs, poids): q[c[:, x], x, :3] += wt * o[c[:, x]]
        return q.round().clip(0, 255).astype(np.uint8)
    G, B, D = _rgba(g), _rgba(b), _rgba(d); wg, wb = G.shape[1], B.shape[1]
    if n < wb: B = fondre(B, range(wb - n, wb), ecart(B, [wb - 3, wb - 2, wb - 1], B, [0, 1, 2]), monte)
    if n < wg: G = fondre(G, range(wg - n, wg), ecart(G, [wg - 3, wg - 2, wg - 1], B, [wb - 3, wb - 2, wb - 1]), monte)
    if n < D.shape[1]: D = fondre(D, range(n), ecart(D, [0, 1, 2], B, [0, 1, 2]), monte[::-1])
    return tuple(Image.fromarray(np.ascontiguousarray(x), 'RGBA') for x in (G, B, D))


def ajuster_kit(m):
    """Les neuf morceaux réglés au calcul, sans nouvelle génération : le dedans de chacun à la couleur du centre (_aplat), puis chaque
    bord et ses deux coins (_ajuster_trio), rangées avant colonnes ; enfin les coins égaux par rangée (hauteur) et par colonne (largeur),
    le plus petit prolongé de son côté coupé."""
    couleur = _couleur_centre(m['centre']); profil = _profil_kit(couleur)
    m = {n: Image.fromarray(_aplat(_rgba(im).copy(), couleur, COUPES[n]), 'RGBA') for n, im in m.items()}
    for trio, sens in TRIOS:
        pieces = _ajuster_trio(*(_tourner(m[n], sens) for n in trio), profil)
        m.update({n: _detourner(im, sens) for n, im in zip(trio, pieces)})
    return _egaliser_coins(m)


def _egaliser_coins(m):
    """Coins égaux par rangée (hauteur) et par colonne (largeur), le plus petit prolongé de son côté coupé ; puis chaque bord à
    l'épaisseur de ses coins (prolongé ou rogné de son côté du dedans) : la pose CSS est une grille 3 × 3 franche. Les colonnes de
    gauche et de droite rognent les coins chacune de son côté : leurs hauteurs divergent."""
    m = dict(m)
    for a, b, cote, dim in (('coin-hg', 'coin-hd', 'b', 1), ('coin-bg', 'coin-bd', 'h', 1), ('coin-hg', 'coin-bg', 'd', 0),
                            ('coin-hd', 'coin-bd', 'g', 0)):
        t = max(m[a].size[dim], m[b].size[dim])
        m[a], m[b] = _prolonger(m[a], cote, t - m[a].size[dim]), _prolonger(m[b], cote, t - m[b].size[dim])
    for bord, coin, cote, dim in (('haut', 'coin-hg', 'b', 1), ('bas', 'coin-bg', 'h', 1), ('gauche', 'coin-hg', 'd', 0),
                                  ('droite', 'coin-hd', 'g', 0)):
        if bord not in m: continue
        e, t = m[bord], m[coin].size[dim]; w, h = e.size
        m[bord] = _prolonger(e, cote, t - e.size[dim]) if e.size[dim] <= t else e.crop(
            {'b': (0, 0, w, t), 'h': (0, h - t, w, h), 'd': (0, 0, t, h), 'g': (w - t, 0, w, h)}[cote])
    return m


def _traits(p, n=None):
    """Par colonne d'un tableau RGBA (le dehors en haut) : les bords de ses traits au sous-pixel, du dehors au dedans, là où la luma
    composée sur blanc passe TRAIT (contour, puis trait du rebord s'il y en a un) ; tableau (n, w), n le compte le plus fréquent
    (ou celui donné), NaN aux colonnes d'un autre compte."""
    p = p.astype(float); a = p[..., 3] / 255; L = a * (p[..., :3] @ np.array([.299, .587, .114])) + (1 - a) * 255
    s = L < TRAIT; ch = s[1:] != s[:-1]; comptes = ch.sum(0)
    if n is None: n = int(np.bincount(comptes[comptes > 0]).argmax()) if (comptes > 0).any() else 0
    t = np.full((n, p.shape[1]), np.nan)
    for x in np.flatnonzero(comptes == n):
        i = np.flatnonzero(ch[:, x]); c = L[:, x]; t[:, x] = i + (c[i] - TRAIT) / (c[i] - c[i + 1])
    return t


def defauts_kit(m):
    """Ce qu'un œil voit au zoom ×4 et que les raccords (contour, fin du bord) ne lisent pas, le dehors en haut, chaque bord entre ses
    coins et répété deux fois : traits (px, plus grand saut d'un bord de trait à un joint), dents (px, plus grand zigzag d'un trait,
    DENTS_MAX, sur ZONE_KIT colonnes de chaque côté d'un joint, la moitié d'un morceau au plus ; une colonne d'un autre compte de
    traits vaut 99 ; une courbe, de seconde différence d'un seul signe, n'en a pas), taches (L*, plus grand saut de la clarté
    médiane d'une bande claire entre deux traits, ou du dedans, d'une colonne à la suivante, là où le fondu peint : _largeur_fondu
    colonnes de chaque côté ; plus loin, un reflet dessiné, comme ceux des coins de Nano Banana 3, n'est pas un défaut de l'outil).
    Côté coin, la zone s'arrête où le coin cesse de prolonger le bord (_droit) : au-delà, c'est son dessin (le bout d'une barre qui
    déborde y valait dents 99, taches 40) ; les taches s'arrêtent APLAT[1] px plus tôt, l'aplat y suit encore ce dessin (l'ombre du
    trait sous la barre, au coin intérieur qu'il fait avec la carte, sautait de 2 à 2,5)."""
    tr, de, ta = [0.0], [0.0], [0.0]; profil = _profil_kit(_couleur_centre(m['centre']))
    for trio, sens in TRIOS:
        g, b, d = (_tourner(m[n], sens) for n in trio); h = max(x.height for x in (g, b, d)); nf = _largeur_fondu(b.height)
        A = np.concatenate([np.pad(_rgba(x), ((0, h - x.height), (0, 0), (0, 0))) for x in (g, b, b, d)], 1)
        t = _traits(A); n, w = t.shape; Lab = _lab(A[..., :3])[..., 0]
        bandes = [(k, k + 1) for k in range(1, n - 1, 2)] + [(n - 1, None)]
        for j, (la, lb) in zip((g.width, g.width + b.width, g.width + 2 * b.width), ((g, b), (b, b), (b, d))):
            za, zb = min(ZONE_KIT, la.width // 2), min(ZONE_KIT, lb.width // 2); ta_, tb_ = za, zb
            if la is g:
                r = _droit(g, 'droit', b, profil); za = min(za, r); ta_ = min(za, r - APLAT[1]) if r < g.width else za
            if lb is d:
                r = _droit(d, 'gauche', b, profil); zb = min(zb, r); tb_ = min(zb, r - APLAT[1]) if r < d.width else zb
            tr.append(float(np.abs(t[:, j - 1] - t[:, j]).max()) if n and not np.isnan(t[:, j - 1:j + 1]).any() else 99.0)
            for lo, hi in ((j - za, j), (j, j + zb)):
                z = t[:, lo:hi]
                if np.isnan(z).any(): de.append(99.0); continue
                d2 = z[:, 2:] - 2 * z[:, 1:-1] + z[:, :-2]; zig = np.sign(d2[:, 1:]) != np.sign(d2[:, :-1])
                if zig.size: de.append(float(np.where(zig, np.minimum(np.abs(d2[:, 1:]), np.abs(d2[:, :-1])), 0).max()))
            for a, c in bandes:
                cl = []
                for x in range(j - min(ta_, nf), j + min(tb_, nf)):
                    if np.isnan(t[:, x]).any(): cl.append(np.nan); continue
                    y0 = int(np.ceil(t[a, x])) + 1; y1 = int(np.floor(t[c, x])) - 1 if c is not None else y0 + 8
                    cl.append(float(np.median(Lab[y0:y1 + 1, x])) if y1 >= y0 else np.nan)
                v = np.abs(np.diff(np.array(cl))); v = v[~np.isnan(v)]
                if v.size: ta.append(float(v.max()))
    return {'traits': round(max(tr), 2), 'dents': round(max(de), 2), 'taches': round(max(ta), 2)}


def raccords_kit(m):
    """Les raccords du kit, le dehors ramené en haut pour chaque bord : coin|bord et bord|bord (px, plus grand écart du contour ou de la
    fin du bord dessiné entre les deux colonnes d'un joint), ecart (ΔE médian aux joints), bord|centre (ΔE entre le dedans des bords et
    des coins, loin du trait, et la couleur du centre), puis traits, dents et taches (defauts_kit)."""
    couleur = _couleur_centre(m['centre']); profil = _profil_kit(couleur); cb, bb, ec, dc = [], [], [], []
    def ecart(pa, xa, pb, xb):
        (ta, fa, _), (tb, fb, _) = pa, pb
        v = [abs(round(ta[xa]) - round(tb[xb])), abs(fa[xa] - fb[xb])]
        return float('inf') if any(np.isnan(v)) else max(v)
    for trio, sens in TRIOS:
        g, b, d = (_tourner(m[n], sens) for n in trio); h = max(g.height, b.height, d.height)
        G, B, D = (np.pad(_rgba(x), ((0, h - x.height), (0, 0), (0, 0))) for x in (g, b, d)); P = [profil(x) for x in (g, b, d)]
        cb += [ecart(P[0], g.width - 1, P[1], 0), ecart(P[1], b.width - 1, P[2], 0)]; bb.append(ecart(P[1], b.width - 1, P[1], 0))
        ec += [_delta(G, g.width - 1, B, 0), _delta(B, b.width - 1, B, 0), _delta(B, b.width - 1, D, 0)]
        for x, (t, f, _) in ((b, P[1]), (g, P[0])):
            q = _rgba(x)
            if x is g: k = x.width - _droit(g, 'droit', b, profil); q, f = q[:, k:], f[k:]   # la part du coin qui prolonge le bord, pas sa barre
            y0 = int(np.nanmax(f)) + APLAT[1] if not np.all(np.isnan(f)) else q.shape[0]
            z = q[y0:][q[y0:, :, 3] >= 250][:, :3]
            if z.size: dc.append(float(np.linalg.norm(np.median(_lab(z), 0) - _lab(couleur))))
    return {'coin|bord': max(cb), 'bord|bord': max(bb), 'ecart': round(max(ec), 2), 'bord|centre': round(max(dc) if dc else 0.0, 2),
            **defauts_kit(m)}


def main_kit(a):
    """--grille 3x3 : les neuf morceaux (ajustés avec --ajuster), leurs tailles et leurs raccords."""
    try:
        m = trancher_kit(Image.open(a.kit))
    except ValueError as e:
        print(json.dumps({'erreur': str(e)}, ensure_ascii=False)); return 2
    if a.ajuster: m = ajuster_kit(m)
    sortie = Path(a.sortie); sortie.mkdir(parents=True, exist_ok=True)
    for n, im in m.items(): im.save(sortie / f'{n}.png')
    r = raccords_kit(m); c = _couleur_centre(m['centre']).round().astype(int)
    print(json.dumps({'raccords': r, 'morceaux': {n: list(im.size) for n, im in m.items()}, 'centre': '#%02x%02x%02x' % tuple(c),
                      'ajuste': a.ajuster}, ensure_ascii=False))
    return 1 if (max(r['coin|bord'], r['bord|bord']) > RACCORD_MAX or max(r['ecart'], r['bord|centre']) > ECART_MAX
                 or r['traits'] > TRAITS_MAX or r['dents'] > DENTS_MAX or r['taches'] > TACHES_MAX) else 0


def main(argv):
    # registre des pics de mémoire (creneau/inscrire.py) : réserve sa mémoire, se mesure ; 1 est un résultat normal (raccord trop grand)
    sys.path.append(str(Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire((0, 1))
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0]); ap.add_argument('kit'); ap.add_argument('sortie')
    ap.add_argument('--ajuster', action='store_true')
    ap.add_argument('--grille', choices=['3x3'], help='un kit de neuf morceaux en grille 3 × 3 (coins, bords, centre)')
    a = ap.parse_args(argv)
    if a.grille: return main_kit(a)
    try:
        tranches = trancher(Image.open(a.kit))
    except ValueError as e:
        print(json.dumps({'erreur': str(e)}, ensure_ascii=False)); return 2
    if a.ajuster: tranches = ajuster(*tranches)
    sortie = Path(a.sortie); sortie.mkdir(parents=True, exist_ok=True); infos = {}
    for nom, im in zip(('gauche', 'boucle', 'droite'), tranches):
        im.save(sortie / f'{nom}.png'); infos[nom] = {'largeur': im.width, 'hauteur': im.height, 'rapport': round(im.width / im.height, 4)}
    r, e = raccord(*tranches), ecart_couleur(*tranches)
    print(json.dumps({'raccord': r, 'ecart_couleur': e, 'ajuste': a.ajuster, 'tranches': infos}, ensure_ascii=False))
    return 1 if r > RACCORD_MAX or e > ECART_MAX else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
