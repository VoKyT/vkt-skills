"""Définitions partagées par les scripts de decor-en-calques, repeindre-le-fond et animer-en-gif (ces deux-là l'importent par chemin) :
une seule source pour « ciel », « nuage », « élément du décor », « signe », « miette », « territoire d'un élément » et l'appel à l'API
d'images."""
# Registre des pics de mémoire (creneau/inscrire.py), avant numpy : le script qui importe commun.py, d'un des trois skills ou de paillasse,
# se relance à travers `creneau.py lance` (même PID), qui réserve sa mémoire, la plafonne et note son pic.
import sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parents[3]))
from creneau.inscrire import inscrire, nom_outil
RESULTAT_EN_1 = {'decor-en-calques/verifier', 'repeindre-le-fond/plafonner-ciel', 'repeindre-le-fond/raccorder-ecrans'}   # leur code 1
inscrire((0, 1) if nom_outil(sys.argv[0]) in RESULTAT_EN_1 else (0,))                         # est un résultat normal : il compte comme mesure
import json, os, re
import numpy as np
from scipy import ndimage as nd
TEINTE_CIEL = (180, 235)   # degrés : la teinte du ciel, cyan à bleu ; la seule (teinte_ciel, ciel_clair, --retirer ciel)
def teinte_ciel(hsv):
    """Couleur du ciel : cyan à bleu, turquoise compris ou bleu plus soutenu d'un haut de page."""
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    return (h >= TEINTE_CIEL[0]) & (h <= TEINTE_CIEL[1]) & (s >= 0.15) & (s <= 0.92) & (v >= 0.55)
def ciel_clair(hsv):
    """Le ciel clair d'un fond de scène (detourer-scene.py, fond ciel) : teinte du ciel, peu saturé (sous 0,55), clair (au-dessus de 0,8) ;
    un bleu plus soutenu est un objet pour le calcul (--retirer ciel l'ôte où il est collé)."""
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    return (h >= TEINTE_CIEL[0]) & (h <= TEINTE_CIEL[1]) & (s < 0.55) & (v > 0.8)
def ciel(p, hsv):
    """Grandes plages de la couleur du ciel (pas un ballon ni une enseigne). Une poche de ciel qu'un élément enferme (entre les cordes
    d'une nacelle) n'en est pas : trop petite ; decouper.py et verifier.py la reconnaissent à son pourtour (enferme)."""
    m = teinte_ciel(hsv); o = nd.binary_opening(m, iterations=3); lab, n = nd.label(o)
    if not n: return m & False
    aires = nd.sum(o, lab, range(1, n + 1)); return nd.binary_dilation(np.isin(lab, 1 + np.flatnonzero(aires > 0.002 * m.size)), iterations=2) & m
def nuage(hsv):
    """Nuages : blanc froid (lavande à bleuté) ou blanc pur ; Voky : « nuages violetés », #ebdff9 à #d0b8fa. Un blanc chaud (crème,
    rosé) est le corps d'un personnage : le chat blanc couché sur son îlot repartait au fond avec l'îlot (2026-11-20)."""
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    return (v > 0.78) & (s < 0.28) & (((h >= 180) & (h <= 320)) | (s < 0.03))
def clair_hsv(hsv):
    """Clair : blanc, ou bleuté à lavande peu saturé (nuages et leurs ombres lavande, îlots de nuage). Plus large que nuage() :
    plafonner-ciel.py éclaircit le clair relié au ciel, aligner.py retire l'îlot clair d'un groupe régénéré (2026-11-20)."""
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    return ((v > 0.75) & (s < 0.45) & (h >= 180) & (h <= 320)) | ((s < 0.06) & (v > 0.75))
def elements(p, hsv, ui):
    """Pixels du décor : saturés ou sombres, hors ciel, hors nuage, hors interface."""
    return ((hsv[..., 1] > 0.30) | (hsv[..., 2] < 0.55)) & ~ciel(p, hsv) & ~nuage(hsv) & ~ui
def proche(L, d=60):
    """À moins de d px (distance vraie) d'un calque : la portée d'un signe, la même pour decouper.py et verifier.py."""
    return nd.distance_transform_edt(~L) <= d
def _tour(morceau):
    """Le morceau et son pourtour (3 px), sur sa boîte élargie."""
    ys, xs = np.nonzero(morceau); sl = (slice(max(0, ys.min() - 4), ys.max() + 5), slice(max(0, xs.min() - 4), xs.max() + 5))
    m = morceau[sl]; return sl, m, nd.binary_dilation(m, iterations=3) & ~m
def libre_autour(elem, calque):
    """Le fond où flotte un signe : tout ce qui n'est ni un élément du décor ni un calque. Ciel et nuage, mais aussi la lueur chaude
    d'une étincelle (blanc jaune, ni ciel ni nuage) : la traînée pâle sous l'étincelle d'un panneau y restait au fond, et elle
    dépassait de l'étincelle quand le panneau descendait (Recrutez, 2026-11-20)."""
    return ~elem & ~calque
def signe(morceau, libre, p):
    """Un signe (traits, étincelles, gouttes, cœurs) flotte dans le fond libre (ciel ou nuage hors calque, la moitié au moins de son
    pourtour) et tranche sur lui (35 d'écart de couleur au moins ; traits jaunes : 177 à 199 mesurés). Une ombre lavande d'un nuage
    flotte aussi mais se fond dans lui (23 et 27) : c'est le nuage. Remplace « un morceau bleu n'est jamais un signe », fausse sur
    un élément bleu (nacelle d'une montgolfière bleue, 2026-11-20)."""
    sl, m, t = _tour(morceau); f = libre[sl] & t
    return bool(f.sum() >= 0.5 * t.sum() and np.abs(p[sl][m].mean(0) - p[sl][f].mean(0)).max() >= 35)
def fondu(morceau, libre, p, part=0.5):
    """Un morceau qui flotte dans le fond libre (part de son pourtour au moins) sans trancher sur lui : un bout de ce fond (ombre
    lavande d'un nuage, bout de ciel)."""
    sl, m, t = _tour(morceau); f = libre[sl] & t
    return bool(f.any() and f.sum() >= part * t.sum() and np.abs(p[sl][m].mean(0) - p[sl][f].mean(0)).max() < 35)
def plage(morceau):
    """Une plage pleine : épaisse (la moitié au moins résiste à 4 px d'érosion) et sans détail dedans (trous sous 5 %) ; un liseré
    est mince, un écran clair a ses icônes."""
    ys, xs = np.nonzero(morceau); m = morceau[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return bool(nd.binary_erosion(m, iterations=4).sum() >= 0.5 * m.sum() and (nd.binary_fill_holes(m) & ~m).sum() < 0.05 * m.sum())
def bouts_de_fond(L, p, hsv, min_px=40):
    """Plages du fond qu'un calque (masque L) emporte collées à lui sans trancher sur le fond libre qui les borde : du ciel pris
    par le détoureur au bord des buissons d'un panneau (Recrutez, 2026-11-20) ; il bougerait avec le calque, plus foncé que le ciel
    plafonné. Un bout qui flotte à moitié dans le fond, ou une plage pleine (plage()) qui le touche sur un quart de son pourtour.
    Fond : toute couleur de ciel ou de nuage, une petite poche de ciel entre des nuages comprise (pas une grande plage de ciel()).
    Restent : le fond vu à travers le calque (vitres, ciel entre des cordes), bordé par lui ; un liseré clair, mince ; un écran
    clair et ses icônes ; un plateau ou une façade qui tranchent sur le fond (mesurés : 31 d'écart pour le ciel pris, 74 pour
    une façade lavande sur le ciel)."""
    fond = teinte_ciel(hsv) | nuage(hsv); libre = fond & ~L; lab, n = nd.label(L & fond)
    if not n: return []
    aires = nd.sum(L & fond, lab, range(1, n + 1)); out = []
    for j, sl in enumerate(nd.find_objects(lab), 1):
        if aires[j - 1] < min_px: continue
        m = np.zeros_like(L); m[sl] = lab[sl] == j
        if poche_au_bord(m, libre, hsv):   # une poche de ciel entre le calque et le bord de la page, bordée de nuage : un bout de fond
            m &= teinte_ciel(hsv)
            if m.sum() >= min_px: out.append(m)
        elif fondu(m, libre, p) or (fondu(m, libre, p, 0.25) and plage(m)):
            ts, tm, t = _tour(m); ref = p[ts][libre[ts] & t].mean(0)   # seuls partent les pixels de la couleur du fond qui borde le bout
            m[ts] &= np.abs(p[ts].astype(float) - ref).max(-1) < 20     # (moins de 20) : le liseré plus clair d'un panneau reste à lui ;
            if m.sum() >= min_px: out.append(m)                          # son coin partait avec la poche de ciel qu'il touchait
    return out
BORD_PAGE = 3   # px : le détoureur laisse la dernière colonne de la page sous 0,3 d'alpha (e16 de Recrutez s'arrêtait à x 1918)
def poche_au_bord(morceau, libre, hsv):
    """Un morceau de la teinte du ciel (la moitié au moins), collé au bord de la page, que le fond libre borde aussi (un dixième de son
    pourtour au moins) : une poche de ciel que le calque emporte entre lui et la page (pancarte e16 de Recrutez, 795 px, 2026-11-27 :
    bordée de nuage, elle ne se fondait pas dans lui). Bordé seulement par le calque et la page, c'est le fond vu à travers lui."""
    if not (morceau[:BORD_PAGE].any() or morceau[-BORD_PAGE:].any() or morceau[:, :BORD_PAGE].any() or morceau[:, -BORD_PAGE:].any()): return False
    sl, m, t = _tour(morceau); H, W = morceau.shape; dedans = np.zeros((H, W), bool); dedans[BORD_PAGE:-BORD_PAGE, BORD_PAGE:-BORD_PAGE] = True
    return bool(teinte_ciel(hsv)[morceau].mean() >= 0.5 and (libre[sl] & t & dedans[sl]).sum() >= 0.1 * t.sum())   # fond libre hors
    # de la bande du bord : celle-ci, sous 0,3 d'alpha dans tout calque coupé par la page, n'est pas un fond qui borde la poche
def plages_d_objet(plages, vu, p, hsv, zone, ecart=35):
    """Les plages (masque) de la teinte du ciel qui sont un objet, pas du ciel : chacune tranche sur le ciel vu le plus proche (vu : le
    ciel de la page hors du calque, cherché dans sa zone (x0, y0, x1, y1) ; 35 d'écart, comme un signe) et elle est plus saturée que lui.
    Le bas cyan clair d'une pièce de puzzle (S 0,72 contre 0,18 ; 137 d'écart ; scène de Projets, 2026-11-27) en est une : grande, elle
    passait pour du ciel et reliait le symbole blanc de la pièce au banc de nuages posé sur le bouton. Une lueur, plus pâle que le ciel,
    n'en est pas. Sans ciel vu dans la zone, aucune."""
    out = np.zeros_like(plages, dtype=bool); H, W = plages.shape
    x0, y0, x1, y1 = max(0, zone[0]), max(0, zone[1]), min(W, zone[2]), min(H, zone[3]); z = (slice(y0, y1), slice(x0, x1))
    if not plages[z].any() or not vu[z].any(): return out
    iy, ix = nd.distance_transform_edt(~vu[z], return_distances=False, return_indices=True); pz, sz = p[z].astype(float), hsv[z][..., 1]
    lab, n = nd.label(plages[z])
    for j, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == j; ry, rx = iy[sl][m], ix[sl][m]
        if np.abs(pz[sl][m].mean(0) - pz[ry, rx].mean(0)).max() >= ecart and sz[sl][m].mean() > sz[ry, rx].mean(): out[z][sl] |= m
    return out
def enferme(morceau, calque):
    """Un morceau bordé surtout par le calque : s'il a la couleur du ciel, c'est le fond vu à travers (le ciel entre les cordes d'une
    nacelle, entre un bras et un poteau), pas l'élément ; sinon c'est un détail de l'élément que le détoureur a laissé."""
    sl, m, t = _tour(morceau); return bool(calque[sl][t].mean() >= 0.5)
REFLET_MAX = 600   # px : aire d'un reflet percé au-dessous de laquelle il revient au calque (reflets mesurés : 20 à 487 px, l'œil droit
                   # de la page introuvable, 2026-11-30 ; un nuage vu à travers un téléphone : 1 072 px)
HALO_MAX = 0.8     # part colorée (saturée) du pourtour d'un trou blanc bordé de couleur, au-delà de laquelle c'est un jour à bord net, pas un
                   # reflet : un reflet sur une couleur vive s'en détache par un halo pâle (pourtour coloré à 0,55-0,69 : point
                   # d'interrogation de la page introuvable, traits de Nous contacter, feuilles de la pancarte de Recrutez) ; le nuage vu
                   # dans l'anse d'une tasse, entre le pied et le cadre d'une chaise, sous un combiné : 0,89 à 0,97 (2026-11-30)
def reflets(L, p, hsv, ui=None, aire_max=REFLET_MAX):
    """Reflets percés (masque) : trous enfermés dans un calque (masque L), petits (moins de aire_max px), blancs dans la page (la
    moitié au moins : S < 0,12 et V > 0,85), bordés par l'objet (la moitié au moins de leur pourtour de 3 px sombre, V < 0,35, ou
    saturé, S > 0,3) : le reflet d'un œil, que BiRefNet prend pour du fond (e04 de Projets, 225 px ; cartes MyApp et OtherApp,
    2026-11-27), celui d'un point d'interrogation jaune (page introuvable, 2026-11-30). Bordé de couleur sans être bordé de sombre, il
    faut de plus un halo (pourtour coloré sous HALO_MAX) et un blanc qui ne soit pas froid (bleu au plus 2 niveaux au-dessus du rouge et
    du vert) : un reflet sur du jaune est un blanc chaud (254, 253, 248) cerné d'un halo pâle ; un nuage vu à travers un objet est
    lavande ou bleuté (245, 241, 249 sous un combiné rouge), ou teinté par lui mais coupé net (anse d'une tasse rose, 252, 239, 244).
    Mesuré sur les trous de 12 découpes (2026-11-27) : reflets blancs à 89-100 %, pourtour sombre à 71-99 % ; ciel, nuage ou sol vus
    à travers un objet (entre une plante et un écran, sous un chevalet, 22 à 1 478 px) : pourtour sombre à 21 % au plus ; sur celles
    du 2026-11-30 : reflets bordés de jaune à 60-69 %, blancs chauds ou neutres ; nuages vus à travers (Recrutez, Nous contacter),
    froids. Ceux-là restent transparents. Jamais une boîte d'interface (ui) qu'un calque enferme. decouper.py les rend au calque,
    verifier.py les compte."""
    lab, n = nd.label(nd.binary_fill_holes(L) & ~L); out = np.zeros_like(L, dtype=bool)
    if not n: return out
    blanc = (hsv[..., 1] < 0.12) & (hsv[..., 2] > 0.85); sombre = hsv[..., 2] < 0.35; sature = (hsv[..., 1] > 0.3) & ~sombre
    for j, sl in enumerate(nd.find_objects(lab), 1):
        s = (slice(max(0, sl[0].start - 4), sl[0].stop + 4), slice(max(0, sl[1].start - 4), sl[1].stop + 4))
        m = lab[s] == j; t = nd.binary_dilation(m, iterations=3) & ~m
        if m.sum() >= aire_max or blanc[s][m].mean() < 0.5: continue
        if sombre[s][t].mean() < 0.5:                                   # bordé de couleur : un blanc qui n'est pas froid
            q = np.asarray(p)[s][m].astype(float).mean(0)
            objet = (sombre[s][t] | sature[s][t]).mean()
            if objet < 0.5 or objet >= HALO_MAX or q[2] > max(q[0], q[1]) + 2: continue
        if ui is not None and ui[s][nd.binary_dilation(m, iterations=2)].any(): continue
        out[s] |= m
    return out
ECART_FOND = 15   # ΔE (Lab) au-delà duquel un trou enfermé n'a pas la couleur du fond qui entoure l'objet


def parties_claires(L, p, ui=None, ecart=ECART_FOND):
    """Trous enfermés dans un calque (masque L) qui n'ont pas la couleur du fond autour de l'objet (anneau de 3 à 10 px hors de sa
    silhouette pleine, médiane Lab ; plus de ecart en ΔE moyen) : les parties claires d'une image à part que BiRefNet prend pour du fond,
    papier d'un porte-bloc, écran, bulle (« Votre logiciel sur mesure », papier à l'alpha 0, 2026-11-27). Le ciel ou le nuage vus à
    travers l'objet ont la couleur du fond autour : ils restent transparents. Jamais une boîte d'interface (ui) qu'un calque enferme."""
    plein = nd.binary_fill_holes(L); lab, n = nd.label(plein & ~L); out = np.zeros_like(L, dtype=bool)
    if not n: return out
    Lab = _lab(p); anneau = nd.binary_dilation(plein, iterations=10) & ~nd.binary_dilation(plein, iterations=3)
    if not anneau.any(): return out
    fond = np.median(Lab[anneau], 0)
    for j, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == j
        if ui is not None and ui[sl][m].any(): continue
        if np.sqrt(((Lab[sl][m] - fond) ** 2).sum(-1)).mean() > ecart: out[sl] |= m
    return out


PROCHE = 8   # ΔE sous lequel une région a la couleur du ciel (grande : sa teinte a*b* moyenne ; petite : Lab du ciel le plus proche)
RUGUEUX = 0.5   # L* par pixel : 90e centile du gradient au cœur d'une grande région (érodée de 3 px) au-delà duquel elle n'est pas du ciel.
                # Mesuré le 2026-11-30 sur les douze fonds : ciel 0,13 à 0,23 ; bande de ciel lumineuse entre deux nuages festonnés (FAQ),
                # porte du coffre (Confidentialité) 0,42 ; eau à reflets du labyrinthe de la page introuvable 0,62 à 0,75


def ciel_de_page(p):
    """Le ciel de la page (régions lisses de la couleur du ciel de la page, plus leur bord de 2 px), son Lab, son HSV : celui que
    plafonner-ciel.py éclaircit, et le seul ciel où etendre (remplir-trous.py) prolonge une retouche.
    Le ciel de la page est la plus grande région lisse. Une autre grande région (0,2 % de l'image) n'est du ciel que si sa teinte a*b*
    moyenne est à moins de PROCHE d'une teinte que prend ce ciel : la clarté ne compte pas, un ciel trop foncé reste du ciel. Sans ce
    contrôle, la pièce bleue du puzzle de Projets (H 215°, S 0,8 ; ciel H 189 à 195°, S 0,34 à 0,58) passait de (37, 115, 248) à
    (169, 225, 255) et l'intérieur d'une carte bleu moyen pâlissait (2026-11-21). Une petite région est du ciel si la grande région la
    plus proche en est et qu'elle en a la couleur : comparée au seul ciel, le reflet clair d'une carte et la traîne d'une étoile filante
    dans cette carte pâlissaient en plaques (Projets).
    Une autre grande région ridée (RUGUEUX) n'en est pas non plus : l'eau à reflets du labyrinthe de la page introuvable, de la teinte
    du bas du ciel, s'éclaircissait par plaques (3 marches, la plus longue de 122 px, 2026-11-30).
    Le bord (pixels lisses manqués, à 2 px au plus) va à la région la plus proche : un décor bleu ne perd pas son pourtour."""
    from PIL import Image
    p = np.asarray(p, float); hsv = np.asarray(Image.fromarray(p.astype(np.uint8)).convert('HSV')).astype(float) / 255; L = _lab(p)
    m = ciel(p, hsv) & ~nuage(hsv) & (hsv[..., 0] * 360 <= 225)
    g = np.hypot(nd.sobel(L[..., 0], 0), nd.sobel(L[..., 0], 1)) / 8
    reg, n = nd.label(m & (g < 1.5)); idx = range(1, n + 1)
    if not n: return m & False, L, hsv
    aires = nd.sum(np.ones_like(m), reg, idx); grand = np.zeros(n + 1, bool); grand[1:] = aires >= 0.002 * m.size
    if not grand.any(): return m & False, L, hsv
    page = reg == 1 + int(np.argmax(aires))                                    # le ciel de la page
    teintes = np.unique(np.round(L[page][:, 1:]), axis=0)                      # les teintes a*b* qu'il prend, au ΔE près
    ab = np.stack([nd.mean(L[..., k], reg, idx) for k in (1, 2)], -1)          # teinte moyenne de chaque région
    loin = np.full(n, np.inf)                                                  # écart de chaque région à la teinte du ciel la plus proche
    for bloc in np.array_split(teintes, -(-len(teintes) // 512)):
        loin = np.minimum(loin, np.hypot(ab[:, None, 0] - bloc[None, :, 0], ab[:, None, 1] - bloc[None, :, 1]).min(1))
    sien = np.zeros(n + 1, bool); sien[1:] = grand[1:] & (loin < PROCHE)
    for j, sl in enumerate(nd.find_objects(reg), 1):                       # une grande région ridée n'est pas le ciel (RUGUEUX)
        if sien[j] and j != 1 + int(np.argmax(aires)):
            coeur = nd.binary_erosion(reg[sl] == j, iterations=3)
            if coeur.any() and np.percentile(g[sl][coeur], 90) > RUGUEUX: sien[j] = False
    iy, ix = nd.distance_transform_edt(~grand[reg], return_distances=False, return_indices=True)   # la grande région la plus proche
    ecart = np.sqrt(((L - L[iy, ix]) ** 2).sum(-1)); moyen = nd.mean(ecart, reg, idx)
    au_ciel = nd.mean(sien[reg[iy, ix]].astype(float), reg, idx) > 0.5   # un reflet clair dans une carte bleue est à la carte
    ciel_r = sien.copy(); ciel_r[1:] |= ~grand[1:] & au_ciel & (moyen < PROCHE)
    d, (iy, ix) = nd.distance_transform_edt(reg == 0, return_indices=True)    # chaque pixel à sa région lisse la plus proche
    return m & (d <= 2) & ciel_r[reg[iy, ix]], L, hsv


def _lab(p):
    """L*a*b* (D65) d'une image sRGB 8 bits."""
    c = p.astype(float) / 255; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / [0.95047, 1.0, 1.08883]
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def territoires(etiquettes):
    """Le territoire de chaque élément de l'inventaire : tout pixel va à l'élément le plus proche, bord antialiasé et ombre compris.
    Un calque n'en sort jamais (pointe du trait d'un puzzle voisin, bas du sac d'une montgolfière voisine, 2026-11-20). 0 sans inventaire."""
    if not etiquettes.any(): return etiquettes
    i = nd.distance_transform_edt(etiquettes == 0, return_distances=False, return_indices=True)
    return etiquettes[i[0], i[1]]
def rive(zone, H, W, ep=3):
    """Le pourtour (ep px) d'une zone (x0, y0, x1, y1), sans les côtés posés sur le bord de la page : un élément coupé par la page
    (bâtiment contre le bord gauche) n'est pas coupé par sa zone ; sa façade blanche repartait au fond comme un nuage qui touche la
    zone (2026-11-20). verifier.py excepte déjà le bord de la page de ses coupes nettes."""
    x0, y0, x1, y1 = max(0, zone[0]), max(0, zone[1]), min(W, zone[2]), min(H, zone[3]); r = np.zeros((H, W), bool)
    if x0 > 0: r[y0:y1, x0:x0 + ep] = True
    if x1 < W: r[y0:y1, x1 - ep:x1] = True
    if y0 > 0: r[y0:y0 + ep, x0:x1] = True
    if y1 < H: r[y1 - ep:y1, x0:x1] = True
    return r
MARGE_FICHIER = 2   # px transparents à chaque bord de tout fichier détouré ou animé (calque, image à part, GIF) : un bord opaque au ras
                    # du fichier se lit comme une coupe, l'élément entier (contrôle 4 de verifier_montage ; GIF 2026-11-28, signes-1 de la
                    # page Technical Product Owner 2026-11-29) ; elle s'arrête au bord de la page, qui n'est pas une coupe
def cadre_marge(x0, y0, x1, y1, W, H, m=MARGE_FICHIER):
    """Le cadre d'un fichier détouré : son contour (x0, y0, x1, y1) élargi de m px, borné à la page (W × H)."""
    return max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
ELARGIR = 60   # px autour de la boîte d'une image à part où le détoureur regarde si son élément continue (bords_coupes)
def bords_coupes(element, boite, exclusions, marge=6, verre=None):
    """Les bords où une image à part coupe son élément (masque booléen pleine page) : ceux de sa boîte ('haut', 'bas', 'gauche',
    'droite') et de chaque exclusion ('exclusion 2, bas', numérotées dans l'ordre donné), là où l'élément a des pixels des deux côtés,
    à marge px de part et d'autre. Côté gardé : la boîte moins les exclusions ; côté retiré : hors de la boîte, ou dans l'exclusion.
    Le bord de la page n'est pas un bord de coupe. La mascotte du Product Engineer sortait tranchée 32 px sous le haut de sa tête,
    par le bas de l'exclusion du panneau des étapes (2026-11-28) ; decouper.py --zone (sans exclusion) et detourer-scene.py la refusent."""
    H, W = element.shape; x0, y0, x1, y1 = max(0, boite[0]), max(0, boite[1]), min(W, boite[2]), min(H, boite[3])
    nom = {'haut': 'haut', 'bas': 'bas', 'gauche': 'gauche', 'droite': 'droite'}
    if verre is not None:                  # verre : le panneau (x0, y0, x1, y1) hors duquel l'image ne garde rien ; un côté du panneau plus
        v = verre                          # serré que la boîte est un bord de coupe, « verre, bas » (nuage de la carte Product Manager arrêté
        if v[1] > y0: y0, nom['haut'] = v[1], 'verre, haut'          # au bas du panneau, 2026-11-29)
        if v[3] < y1: y1, nom['bas'] = v[3], 'verre, bas'
        if v[0] > x0: x0, nom['gauche'] = v[0], 'verre, gauche'
        if v[2] < x1: x1, nom['droite'] = v[2], 'verre, droite'
    garde = np.zeros((H, W), bool); garde[y0:y1, x0:x1] = True
    for e in exclusions: garde[max(0, e[1]):e[3], max(0, e[0]):e[2]] = False
    k, cotes = element & garde, []
    rangs = lambda m, a, b, c0, c1: m[max(0, a):b, c0:c1].any(0)      # par colonne : l'élément a-t-il un pixel entre les rangées a et b
    cols = lambda m, a, b, r0, r1: m[r0:r1, max(0, a):b].any(1)       # par rangée : entre les colonnes a et b
    def coupe(cote, garde_ici, retire_ici):
        if (garde_ici & retire_ici).any(): cotes.append(cote)
    if y0 > 0: coupe(nom['haut'], rangs(k, y0, y0 + marge, x0, x1), rangs(element, y0 - marge, y0, x0, x1))
    if y1 < H: coupe(nom['bas'], rangs(k, y1 - marge, y1, x0, x1), rangs(element, y1, y1 + marge, x0, x1))
    if x0 > 0: coupe(nom['gauche'], cols(k, x0, x0 + marge, y0, y1), cols(element, x0 - marge, x0, y0, y1))
    if x1 < W: coupe(nom['droite'], cols(k, x1 - marge, x1, y0, y1), cols(element, x1, x1 + marge, y0, y1))
    for i, e in enumerate(exclusions, 1):
        ex0, ey0, ex1, ey1 = max(0, e[0]), max(0, e[1]), min(W, e[2]), min(H, e[3])
        cx0, cx1, cy0, cy1 = max(x0, ex0), min(x1, ex1), max(y0, ey0), min(y1, ey1)   # le bord de l'exclusion qui longe la boîte
        if not (cx0 < cx1 and cy0 < cy1): continue   # hors de la boîte, ou la longeant : son bord est celui de la boîte, déjà compté
        if y0 < ey1 < y1: coupe(f'exclusion {i}, bas', rangs(k, ey1, ey1 + marge, cx0, cx1), rangs(element, ey1 - marge, ey1, cx0, cx1))
        if y0 < ey0 < y1: coupe(f'exclusion {i}, haut', rangs(k, ey0 - marge, ey0, cx0, cx1), rangs(element, ey0, ey0 + marge, cx0, cx1))
        if x0 < ex0 < x1: coupe(f'exclusion {i}, gauche', cols(k, ex0 - marge, ex0, cy0, cy1), cols(element, ex0, ex0 + marge, cy0, cy1))
        if x0 < ex1 < x1: coupe(f'exclusion {i}, droite', cols(k, ex1, ex1 + marge, cy0, cy1), cols(element, ex1 - marge, ex1, cy0, cy1))
    return cotes
def element_vu(calque, vu, garde, lisse):
    """L'élément d'une image à part, pour bords_coupes : dans garde (sa boîte moins ses exclusions) le calque seul, et ailleurs ce que le
    détoureur voit d'un tenant avec lui (vu : son masque sur la boîte élargie de ELARGIR px, rien de peint), hors du fond lisse que la
    découpe connaît (lisse : l'interface de decouper.py, le verre estimé de detourer-scene.py, que BiRefNet prend pour une carte). Le
    calque seul ne dit pas qu'il continue ; le détoureur seul compterait un nuage que la découpe a rendu au fond (Task 1.1, 2026-11-28).
    Un blanc, un nuage ou le ciel ne s'y retirent pas : un fantôme blanc derrière une exclusion passait (revue de Task 1.8)."""
    lab, _ = nd.label(vu & ~lisse); siens = np.unique(lab[calque & (lab > 0)])
    el = np.isin(lab, siens[siens > 0]); el[garde] = calque[garde]; return el
CONTACT_OBJET = 0.10   # part de son aire sous laquelle un morceau d'un retrait ciel ou blanc touche le fond en objet (code 1) : le fond
                       # collé réel, 25 à 100 % (lueur de Recrutez, carte d'etape-2, ciel et blanc de TPO), le cadre du portable 7 %
def fond_du_retrait(alpha, jours=None):
    """Le fond d'un retrait, élargi de 2 px : le dehors de la silhouette (alpha >= 0,5) et les jours vidés par --jours."""
    fond = ~nd.binary_fill_holes(alpha >= 0.5)
    if jours is not None: fond = fond | jours
    return nd.binary_dilation(fond, iterations=2)
def objets_du_retrait(retire, alpha, jours=None, part=CONTACT_OBJET):
    """Les morceaux (8-connexes) d'un retrait qui touchent le fond (fond_du_retrait, sur l'alpha d'avant lui) sur moins de part de
    leur aire : un objet, pas du fond collé. Une partie blanche d'un personnage au bord d'un jour, dans la zone, partait sans code 1
    (relecture de la correction 5) ; detourer-scene.py le refuse (« retrait N, objet »), --coupe-permise le garde retiré."""
    lab, n = nd.label(retire, structure=np.ones((3, 3)))
    if not n: return retire & False
    contact = nd.sum(fond_du_retrait(alpha, jours), lab, range(1, n + 1)); aire = nd.sum(retire, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.flatnonzero(contact < part * aire)) & (lab > 0)
CONTACT_NUAGE = 0.02   # part de son aire par laquelle un morceau du retrait nuage touche le fond (bande de 2 px) : nuages de TPO 3 à
                       # 100 %, l'écran lavande du portable, ouvert par une encoche de son cadre, 0,001 % (4 px pour 445 411)
SORTES = {'ciel': (0.5, 190), 'blanc': (0.2, 0.8), 'nuage': (0.03,), 'verre': (10,), 'fil': (160,), 'miettes': (600,), 'morceau': ()}   # seuils
                                                                                   # par défaut
def retrait(spec):
    """--retirer <sorte>:x0,y0,x1,y1[,seuil…] (morceau:x,y) en (sorte, zone, seuils) ; ValueError si la sorte ou les nombres manquent.
    ciel : saturation min, teinte min (bleu soutenu que le calcul garde) ; blanc : saturation max, clarté min (nuage pastel que BiRefNet
    joint) ; nuage : saturation sous laquelle un blanc est pur (nuage_teinte()) ; verre : écart max au fond estimé (fond verre, aplat ou
    carte ; 10, le seuil bas du fond verre) ; fil : alpha max sur 255 (contour pâle d'un nuage) ;
    miettes : taille max en px (morceaux détachés) ; morceau : un point."""
    sorte, _, reste = spec.partition(':')
    if sorte not in SORTES: raise ValueError(f'--retirer {spec!r} : sorte parmi {", ".join(SORTES)}')
    try: v = [float(x) for x in reste.split(',')]
    except ValueError: raise ValueError(f'--retirer {spec!r} : nombres séparés par des virgules')
    n = 2 if sorte == 'morceau' else 4
    if len(v) < n or len(v) > n + len(SORTES[sorte]): raise ValueError(f'--retirer {spec!r} : {"x,y" if n == 2 else "x0,y0,x1,y1[,seuil…]"}')
    return sorte, tuple(int(x) for x in v[:n]), tuple(v[n:]) + SORTES[sorte][len(v) - n:]
def a_retirer(r, p, hsv, alpha, jours=None, ecart=None):
    """Le masque pleine page d'un retrait (retrait()) sur l'alpha courant (0 à 1) d'une image détourée ; p la page, hsv sa teinte (0 à 1).
    jours : le fond vu à travers l'objet que --jours a vidé (detourer-scene.py) ; ciel et blanc le comptent comme fond : la lueur qui
    borde le ciel entre les cordes d'un parachute part avec le dehors (fantôme volant de Recrutez, 2026-11-29). ecart : l'écart de chaque
    pixel au fond estimé (detourer-scene.py, fond verre, aplat ou carte), requis par verre."""
    sorte, z, seuils = r; H, W = alpha.shape
    if sorte == 'morceau':
        lab, _ = nd.label(nd.binary_dilation(alpha > 0, iterations=2)); k = lab[z[1], z[0]]
        if not k: raise SystemExit(f'--retirer morceau:{z[0]},{z[1]} : le point n\'est sur aucun morceau')
        if (lab == k).sum() >= 0.2 * (lab > 0).sum(): raise SystemExit(f'--retirer morceau:{z[0]},{z[1]} : ce morceau est le corps de l\'image')
        return (lab == k) & (alpha > 0)
    Z = np.zeros((H, W), bool); Z[max(0, z[1]):z[3], max(0, z[0]):z[2]] = True
    fond = fond_du_retrait(alpha, jours)
    if sorte == 'nuage':                   # le nuage teinté relié au fond ; son blanc pur s'il ne touche pas l'objet (liseré d'un socle)
        teinte = Z & couleur_retrait(r, hsv)   # les morceaux se jugent sur le cœur (alpha >= 0,5) : le bord pâle d'un objet, de la
        lab, n = nd.label(teinte & (alpha >= 0.5), structure=np.ones((3, 3)))   # couleur du ciel, les reliait tous
        contact = nd.sum(fond, lab, range(1, n + 1)); aire = nd.sum(lab > 0, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.flatnonzero(contact >= CONTACT_NUAGE * aire)) & (lab > 0)   # le nuage borde le fond ; un objet de sa
        pale = teinte & (alpha > 0) & (alpha < 0.5)                                         # (son bord pâle, d'un tenant, part avec lui :
        lp, _ = nd.label(pale & ~m, structure=np.ones((3, 3)))                               # le voile lavande de mission-1, TPO)
        m |= np.isin(lp, np.unique(lp[nd.binary_dilation(m, iterations=1) & (lp > 0)])) & (lp > 0)
        pur = Z & (hsv[..., 1] < seuils[0]) & (hsv[..., 2] > 0.78) & (alpha > 0) & ~m
        lp, n = nd.label(pur, structure=np.ones((3, 3)))
        if n:
            objet = (alpha >= 0.5) & ~m & ~pur
            pres = lambda q: set(np.unique(lp[nd.binary_dilation(q, iterations=2) & (lp > 0)]).tolist())
            m |= np.isin(lp, sorted(pres(m | fond) - pres(objet))) & (lp > 0)
        return m
    if sorte == 'verre':                   # le verre lisse que BiRefNet joint (mission-1 de TPO) : à moins du seuil du fond estimé, relié
        lab, _ = nd.label(Z & couleur_retrait(r, hsv, ecart) & (alpha > 0), structure=np.ones((3, 3)))   # au fond
        return np.isin(lab, np.unique(lab[fond & (lab > 0)])) & (lab > 0)
    if sorte in ('ciel', 'blanc'):         # la couleur reliée au fond (hors de la silhouette) seulement : le ventre blanc d'un personnage,
        m = Z & couleur_retrait(r, hsv) & (alpha > 0)   # enfermé, reste (revue du 2026-11-29) ; une coupe par le bord de la zone se voit
        lab, n = nd.label(m, structure=np.ones((3, 3)))  # par coupes_de_retrait
        if not n: return m
        m = np.isin(lab, np.unique(lab[fond & (lab > 0)])) & (lab > 0)
        if sorte == 'ciel':                # son bord, de même teinte
            h, sat = hsv[..., 0] * 360, hsv[..., 1]
            m |= nd.binary_dilation(m, iterations=1) & Z & (h >= seuils[1] - 10) & (h <= TEINTE_CIEL[1]) & (sat > 0.3)
        return m
    if sorte == 'fil': return Z & (alpha * 255 < seuils[0]) & ~nd.binary_dilation(alpha * 255 > 200, iterations=3)
    lab, n = nd.label(alpha * 255 > 10, structure=np.ones((3, 3))); out = np.zeros((H, W), bool)   # miettes
    for k, sl in enumerate(nd.find_objects(lab), 1):
        if Z[sl].all() and (lab[sl] == k).sum() < seuils[0]: out[sl] |= lab[sl] == k
    return out
def zone_prolongee(r, boite, e=ELARGIR):
    """Le retrait r (retrait()) dont la zone est prolongée de e px au-delà de chaque bord de la boîte qu'elle atteint : le contrôle de
    coupe de detourer-scene.py, qui regarde e px autour de la boîte, y ôte ce que le retrait ôterait d'une boîte plus grande."""
    sorte, z, seuils = r; x0, y0, x1, y1 = z
    x0, y0 = (boite[0] - e if x0 <= boite[0] else x0), (boite[1] - e if y0 <= boite[1] else y0)
    x1, y1 = (boite[2] + e if x1 >= boite[2] else x1), (boite[3] + e if y1 >= boite[3] else y1)
    return sorte, (x0, y0, x1, y1), seuils
def couleur_retrait(r, hsv, ecart=None):
    """La couleur d'un retrait ciel (teinte du ciel à partir du seuil de teinte, saturation au-dessus du seuil, clarté au-dessus de 0,6),
    blanc (saturation sous le seuil, clarté au-dessus du seuil), nuage (nuage_teinte) ou verre (écart au fond estimé sous le seuil),
    pleine page."""
    sorte, _, seuils = r; h, sat, val = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    if sorte == 'ciel': return (h >= seuils[1]) & (h <= TEINTE_CIEL[1]) & (sat > seuils[0]) & (val > 0.6)
    if sorte == 'nuage': return nuage_teinte(hsv, seuils[0])
    if sorte == 'verre':
        if ecart is None: raise ValueError('--retirer verre : le fond estimé manque (fond verre, aplat ou carte)')
        return ecart < seuils[0]
    return (sat < seuils[0]) & (val > seuils[1])
def nuage_teinte(hsv, pur=SORTES['nuage'][0]):
    """Le nuage teinté d'un retrait nuage : clair (clair_hsv, ombres lavande comprises), bleuté à lavande, saturé d'au moins pur. Le blanc
    pur (sous pur) en est exclu : c'est aussi le liseré d'un objet (haut du socle d'un portable, exemple de TPO, 2026-11-29)."""
    h, sat = hsv[..., 0] * 360, hsv[..., 1]
    return clair_hsv(hsv) & (h >= 180) & (h <= 320) & (sat >= pur)
def coupes_de_retrait(r, retire, hsv, alpha, marge=6, ecart=None):
    """Les côtés de la zone d'un retrait ciel, blanc, nuage ou verre où il coupe : des pixels retirés au bord intérieur de la zone, et au-delà du bord
    des pixels gardés (alpha >= 0,5) de la même couleur, d'un tenant (8-connexes, dans la couleur, à travers un écart de 1 à 2 px :
    l'anticrénelage de BiRefNet) avec eux. Un personnage gris clair
    qu'une zone --retirer blanc coupait en deux sortait en code 0, tranché net (revue du 2026-11-29) ; un autre objet de la couleur dans
    les mêmes colonnes (voile au-dessus de la lueur d'un parachute, écran au-delà du cadre d'un portable) n'est pas une coupe (TPO et
    Recrutez, correction 5)."""
    sorte, z, _ = r
    if sorte not in ('ciel', 'blanc', 'nuage', 'verre') or not retire.any(): return []
    H, W = alpha.shape; reste = (alpha >= 0.5) & couleur_retrait(r, hsv, ecart) & ~retire
    m = retire | reste; pont = m | (nd.binary_dilation(m) & (alpha < 0.5) & ~retire)            # à travers 1 à 2 px pâles seulement :
    lab = nd.label(pont, structure=np.ones((3, 3)))[0] * m                                          # le bord jaune d'un trait sépare encore
    x0, y0, x1, y1 = max(0, z[0]), max(0, z[1]), min(W, z[2]), min(H, z[3])
    def ids(m, ys, xs): v = lab[ys, xs][m[ys, xs]]; return set(np.unique(v).tolist())
    bords = (('haut', y0 > 0, (slice(y0, y0 + marge), slice(x0, x1)), (slice(max(0, y0 - marge), y0), slice(x0, x1))),
             ('bas', y1 < H, (slice(max(0, y1 - marge), y1), slice(x0, x1)), (slice(y1, y1 + marge), slice(x0, x1))),
             ('gauche', x0 > 0, (slice(y0, y1), slice(x0, x0 + marge)), (slice(y0, y1), slice(max(0, x0 - marge), x0))),
             ('droite', x1 < W, (slice(y0, y1), slice(max(0, x1 - marge), x1)), (slice(y0, y1), slice(x1, x1 + marge))))
    return [c for c, ok, dedans, dehors in bords if ok and ids(retire, *dedans) & ids(reste, *dehors)]
def remplissage(spec, p, garde, ecart=12):
    """--remplir x,y[,r] : le clair d'un tenant avec le point (couleur à moins de ecart ΔE de la sienne), après fermeture de r px (3) de
    ce qui l'entoure (un contour ouvert de moins de 2 r px) ; dans garde. Une bulle de pensée a des lobes, pas une ellipse (comparatif-
    fantome de QA, 2026-11-29). ValueError s'il fuit jusqu'au bord de garde (r trop petit, ou pas une partie enfermée)."""
    v = [int(x) for x in spec.split(',')]
    if len(v) not in (2, 3): raise ValueError(f'--remplir {spec!r} : x,y[,r]')
    x, y, r = v[0], v[1], v[2] if len(v) == 3 else 3
    Lab = _lab(p); proche = np.sqrt(((Lab - Lab[y, x]) ** 2).sum(-1)) < ecart
    d = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r
    mur = nd.binary_closing(np.pad(~proche, r), structure=d)[r:-r, r:-r] if r else ~proche
    lab, _ = nd.label(~mur & garde); k = lab[y, x]
    if not k and not garde[y, x]:
        raise ValueError(f'--remplir {spec!r} : le point est hors de la zone permise (hors de la boîte, dans une exclusion ou déjà opaque)')
    if not k: raise ValueError(f'--remplir {spec!r} : le point est pris dans un mur (la fermeture de r = {r} px a bouché son clair) ; r plus petit')
    m = lab == k
    if (m & ~nd.binary_erosion(garde, border_value=0)).any():
        raise ValueError(f'--remplir {spec!r} : le clair fuit jusqu\'au bord de la boîte ; fermer plus large (r) ou exclure la fuite')
    return nd.binary_dilation(m, iterations=r + 1, mask=proche & garde) | m   # les coins que la fermeture a pris au clair lui reviennent
def silhouette_posee(fichier, H, W, marge=2):
    """La silhouette (alpha > 2, élargie de marge px) d'une image à part posée par-dessus au montage, à sa place (<image>.json : la ligne
    {x, y, l, h} de detourer-scene.py) : l'image de dessous la retire, sinon elle en garde une copie fixe que le GIF du dessus laisse voir."""
    from PIL import Image
    a = np.asarray(Image.open(fichier).convert('RGBA'))[..., 3] > 2; q = json.load(open(pathlib.Path(fichier).with_suffix('.json')))
    m = np.zeros((H + 2 * a.shape[0], W + 2 * a.shape[1]), bool); oy, ox = a.shape
    m[oy + q['y']:oy + q['y'] + a.shape[0], ox + q['x']:ox + q['x'] + a.shape[1]] = a
    return nd.binary_dilation(m[oy:oy + H, ox:ox + W], iterations=marge)
def disque_de_pastille(p, alpha, marge=3):
    """Le disque d'une icône ronde : la boîte de ses pixels saturés (écart RGB > 60, alpha > 0,8), plus marge px pour l'ombre douce du
    bord ; le panneau peint qui entre sous l'icône en sort (questions de QA, 2026-11-29)."""
    sat = (p.max(-1) - p.min(-1) > 60) & (alpha > 0.8)
    if not sat.any(): raise SystemExit('--disque : aucun pixel saturé, pas de pastille')
    ys, xs = np.nonzero(sat); cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    R = max(ys.max() - ys.min(), xs.max() - xs.min()) / 2 + marge; yy, xx = np.mgrid[:p.shape[0], :p.shape[1]]
    return np.hypot(yy - cy, xx - cx) <= R
def segments_coupes(m, rect, cote, marge=6, ecart=4, garde=None):
    """Les segments (début, fin) le long d'un bord de rect où, à marge px, l'image garde l'élément d'un côté (m & garde) et l'élément m
    continue de l'autre, comme bords_coupes ; garde None : m des deux côtés. Deux segments à moins de ecart px n'en font qu'un, sans
    rogner un segment collé au bout du bord. Une permission vaut pour un côté entier : chaque segment se regarde."""
    H, W = m.shape; x0, y0, x1, y1 = max(0, rect[0]), max(0, rect[1]), min(W, rect[2]), min(H, rect[3])
    k = m if garde is None else m & garde
    if cote in ('haut', 'bas'):
        y = y0 if cote == 'haut' else y1; a, b, o = (slice(max(0, y - marge), y), slice(x0, x1)), (slice(y, y + marge), slice(x0, x1)), x0
        l = (k[a].any(0) & m[b].any(0)) | (m[a].any(0) & k[b].any(0))
    else:
        x = x0 if cote == 'gauche' else x1; a, b, o = (slice(y0, y1), slice(max(0, x - marge), x)), (slice(y0, y1), slice(x, x + marge)), y0
        l = (k[a].any(1) & m[b].any(1)) | (m[a].any(1) & k[b].any(1))
    if l.size: l = nd.binary_closing(np.pad(l, ecart), iterations=ecart // 2)[ecart:-ecart]
    lab, n = nd.label(l)
    return [(o + sl[0].start, o + sl[0].stop) for sl in nd.find_objects(lab)] if n else []
def planche_coupe(p, alpha, element, rect, cote, chemin, large=80, retire=None):
    """La planche d'un côté coupé (bords_coupes, coupes_de_retrait), pour juger vite : voisin qui touche (--coupe-permise avec raison) ou
    vraie coupe (boîte ou exclusion à reprendre). À gauche la page autour du bord (large px de part et d'autre, le long du bord) ; à
    droite, sur orange, ce que l'image garde (alpha), en rouge ce que l'élément vu continue au-delà, en violet ce qu'un retrait a ôté
    (retire) ; le bord tracé en bleu sur les deux, chaque segment coupé numéroté. rect : (x0, y0, x1, y1) de la boîte, de l'exclusion,
    du panneau ou de la zone du retrait ; cote : haut, bas, gauche, droite, ou objet (la zone entière, l'objet retiré en violet). Rend
    les segments coupés (segments_coupes), ou un intervalle en x par objet."""
    from PIL import Image, ImageDraw
    H, W = alpha.shape; x0, y0, x1, y1 = max(0, rect[0]), max(0, rect[1]), min(W, rect[2]), min(H, rect[3])
    if cote == 'objet':                  # un retrait qui prend un objet (objets_du_retrait, dans retire) : la zone entière, l'objet en violet
        c = (max(0, x0 - large), max(0, y0 - large), min(W, x1 + large), min(H, y1 + large)); ligne = None
    elif cote in ('haut', 'bas'):
        y = y0 if cote == 'haut' else y1; c = (max(0, x0 - large), max(0, y - large), min(W, x1 + large), min(H, y + large))
        ligne = (x0 - c[0], y - c[1], x1 - c[0], y - c[1])
    else:
        x = x0 if cote == 'gauche' else x1; c = (max(0, x - large), max(0, y0 - large), min(W, x + large), min(H, y1 + large))
        ligne = (x - c[0], y0 - c[1], x - c[0], y1 - c[1])
    sl = (slice(c[1], c[3]), slice(c[0], c[2])); a = alpha[sl][..., None]
    vue = np.array([255, 140, 40]) * (1 - a) + p[sl] * a
    vue[element[sl] & (alpha[sl] < 0.5)] = (230, 20, 20)
    if retire is not None: vue[retire[sl]] = (200, 0, 200)
    page = Image.fromarray(np.asarray(p[sl]).round().clip(0, 255).astype(np.uint8)); vue = Image.fromarray(vue.round().clip(0, 255).astype(np.uint8))
    if cote == 'objet':
        lab, n = nd.label(retire, structure=np.ones((3, 3))); segs = [(s_[1].start, s_[1].stop) for s_ in nd.find_objects(lab)] if n else []
        for im in (page, vue): ImageDraw.Draw(im).rectangle((x0 - c[0], y0 - c[1], x1 - 1 - c[0], y1 - 1 - c[1]), outline=(20, 60, 255), width=2)
        P = Image.new('RGB', (page.width * 2 + 8, page.height), 'white'); P.paste(page, (0, 0)); P.paste(vue, (page.width + 8, 0))
        pathlib.Path(chemin).parent.mkdir(parents=True, exist_ok=True); P.save(chemin); return segs
    segs = segments_coupes(element | retire if retire is not None else element, rect, cote, garde=alpha >= 0.5)   # ce que l'image garde
    for im in (page, vue): ImageDraw.Draw(im).line(ligne, fill=(20, 60, 255), width=2)
    for k, (d0, d1) in enumerate(segs, 1):                 # le numéro de chaque segment, au milieu, du côté de la page
        m_ = (d0 + d1) // 2; xy = (m_ - c[0], ligne[1] + 4) if cote in ('haut', 'bas') else (ligne[0] + 4, m_ - c[1])
        for im in (page, vue): ImageDraw.Draw(im).text(xy, str(k), fill=(20, 60, 255))
    P = Image.new('RGB', (page.width * 2 + 8, page.height), 'white'); P.paste(page, (0, 0)); P.paste(vue, (page.width + 8, 0))
    pathlib.Path(chemin).parent.mkdir(parents=True, exist_ok=True); P.save(chemin)
    return segs
def coupes_permises(valeurs, noms):
    """--coupe-permise nom:côté=raison (répété) en {nom: {côté: raison}} : une coupe gardée (cadre droit par dessin, deux voisins qui se
    touchent, chacun image à part) passe avec sa raison, jamais en silence. Un nom hors de noms ou une raison vide : ValueError."""
    permises = {}
    for v in valeurs:
        nom, _, reste = v.partition(':'); cote, _, raison = reste.partition('=')
        if nom not in noms: raise ValueError(f'--coupe-permise {v!r} : {nom!r} n\'est pas une image de cette découpe ({", ".join(noms)})')
        if not cote.strip() or not raison.strip(): raise ValueError(f'--coupe-permise {v!r} : nom:côté=raison, la raison écrite')
        permises.setdefault(nom, {})[cote.strip()] = raison.strip()
    return permises
def trier_coupes(cotes, permises):
    """Les côtés coupés (bords_coupes) d'une image en (refusés, [(côté, raison)] permis, [côté] permis sans coupe) : une permission se
    relit à chaque passage, celle qui ne sert plus (l'image a changé) se dit."""
    return [c for c in cotes if c not in permises], [(c, permises[c]) for c in cotes if c in permises], [c for c in permises if c not in cotes]
def dans_silhouette(morceau, silhouette, part=0.5):
    """Un morceau dont la moitié des pixels au moins est dans la silhouette détourée d'un autre élément en fait partie : l'enseigne
    sur la façade blanche d'un bâtiment, l'écran clair au-dessus d'une table (2026-11-20). La couleur seule prend ce blanc ou ce bleu
    clair pour un nuage ou du ciel, et coupe l'objet en morceaux ; le détoureur le voit d'un seul tenant."""
    return bool(morceau.any() and silhouette[morceau].mean() >= part)
def clair(occupe, silhouette, fond, rive, pres_ui=None):
    """Le clair d'un objet : ce que le détoureur voit dans l'objet (silhouette) sans qu'aucun élément ne le porte (occupe : pixels
    colorés de tous les éléments), moins les plages de fond (ciel ou nuage) qui touchent le pourtour de sa zone ou l'interface :
    celles-là sont un îlot ou un nuage voisin, la règle même de decouper.py. La façade blanche entre les fenêtres et l'enseigne d'un
    bâtiment, le plateau lavande entre les fantômes, l'écran bleu clair autour de ses icônes (2026-11-20) : sans lui, ce clair allait
    au voisin le plus proche (territoire), et le recadrage du détoureur, calé sur les seuls pixels colorés, lâchait le plateau."""
    k = silhouette & ~occupe; lab, n = nd.label(k & fond)
    if n:
        bord = rive if pres_ui is None else rive | pres_ui
        touche = np.unique(lab[bord & (lab > 0)]); k &= ~np.isin(lab, touche[touche > 0])
    return k
def miettes(L, ciel_libre, libre, p, loin=60, sien=None):
    """Morceaux détachés du corps d'un calque (masque L) qui ne sont pas l'élément : surtout du ciel des grandes plages (un bout pris au
    bord), fondus dans le fond libre autour d'eux (ombre de nuage collée comme un signe, 2026-11-20), ou à 60 px et plus du corps.
    Un morceau proche qui tranche est un signe ou une partie de l'élément : il reste (une nacelle bleue n'appartient pas aux grandes
    plages ; une étincelle blanche tranche sur le ciel). libre : ciel et nuage hors du calque.
    Se cherchent sur le calque FINAL, après l'attribution des pixels disputés : elle peut en détacher un bout. Jamais un morceau de
    l'élément lui-même (sien : ses pixels d'inventaire.npz, la moitié au moins) : la colline du bord de page d'un panneau, reliée à
    lui par du ciel que bouts_de_fond() retire, partait en miette (2026-11-20).
    Le corps grandit de proche en proche : un morceau gardé (à moins de `loin` du corps, ou de l'élément) en fait partie, et un morceau
    proche de lui reste aussi ; deux personnages séparés (Yier et Bubu) gardent chacun leurs signes (kumo, 2026-12-07 : les traits
    d'effort de Yier, à 38 px d'elle et à plus de 260 px de Bubu, le plus grand, partaient en miettes)."""
    lab, n = nd.label(nd.binary_closing(L, iterations=3))
    if n < 2: return []
    aires = nd.sum(L, lab, range(1, n + 1)); corps = lab == 1 + int(np.argmax(aires)); out = []; reste = {}
    for j in range(1, n + 1):
        mj = (lab == j) & L
        if (lab == j)[corps].any() or not mj.any(): continue
        if sien is not None and sien[mj].mean() >= 0.5: corps |= lab == j
        elif ciel_libre[mj].mean() >= 0.5 or fondu(mj, libre, p): out.append(mj)
        else: reste[j] = mj
    while reste:
        dc = nd.distance_transform_edt(~corps); proches = [j for j, mj in reste.items() if dc[mj].min() < loin]
        if not proches: break
        for j in proches: corps |= lab == j; del reste[j]
    return out + list(reste.values())
HORS = 0.05   # alpha (0 à 1) sous lequel un pixel est hors du calque : sa couleur reste celle de la page (demeler n'y touche pas) ;
              # animer-gif.py ne l'envoie pas à l'API
def demeler(p, al):
    """Couleur du bord d'un calque démêlée de son fond : le bord antialiasé (HORS < a < 0,95) mélange l'élément et le ciel d'origine,
    qui reste en fil foncé autour du calque une fois le ciel du fond plafonné (#48b2fd du haut de Recrutez sous #a2e0f5).
    F = (P − (1 − a)·B) / a, bornée à [0, 255], B étant le pixel hors du calque (a < HORS) le plus proche. Opaque et vide : inchangés."""
    bord = (al > HORS) & (al < 0.95)
    if not bord.any() or not (al < HORS).any(): return p.copy()
    iy, ix = nd.distance_transform_edt(al >= HORS, return_distances=False, return_indices=True)
    a = al[bord][:, None]; B = p[iy[bord], ix[bord]].astype(float)
    out = p.copy(); out[bord] = np.clip((p[bord].astype(float) - (1 - a) * B) / a, 0, 255).round().astype(p.dtype); return out
def cle_openai():
    """La clé de l'API d'OpenAI : OPENAI_API_KEY du fichier MAQUETTE_CLE_ENV (le .env de MyApp par défaut), jamais affichée."""
    env = os.environ.get('MAQUETTE_CLE_ENV', os.path.expanduser('~/projects/my-app/.env'))
    cle = next((m.group(1) for l in open(env, errors='replace') if (m := re.match(r"\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*[\"']?(sk-[A-Za-z0-9_\-]+)", l))), None)
    if not cle: raise SystemExit(f"aucune clé OPENAI_API_KEY lisible dans {env} : s'arrêter, appeler Voky")
    return cle
def corps_images(champs, fichiers):
    """Le corps multipart d'un appel à l'API d'images : champs {nom: valeur}, fichiers [(nom du champ, chemin)]. Rend (corps, borne)."""
    import uuid
    borne = 'calques-' + uuid.uuid4().hex; c = []
    for k, v in champs.items(): c.append(f'--{borne}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for nom, f in fichiers:
        c += [f'--{borne}\r\nContent-Disposition: form-data; name="{nom}"; filename="{os.path.basename(f)}"\r\nContent-Type: image/png\r\n\r\n'.encode(), open(f, 'rb').read(), b'\r\n']
    c.append(f'--{borne}--\r\n'.encode()); return b''.join(c), borne
# Effort et complexité de toute image de l'API (Voky : xhigh essayé le 2026-11-20, retour à high ; 2026-11-21 : « désormais on va
# utiliser l'effort Medium » ; complexité basse depuis le 2026-12-09 : « désormais, on sera en effort médium […] et complexité basse », medium
# du 2026-12-07 au 2026-12-08, high avant ; effort bas interdit, un essai raté monte à high, xhigh, max). Seule source Python, lue par
# remplir-trous.py et animer-gif.py ; maquette-par-reference/scripts/generer-image-api.sh en porte la copie (deux langages, à changer ensemble).
EFFORT = 'medium'
COMPLEXITE = 'low'
# Relance d'un refus 429 de cadence (rafales d'appels lancés ensemble). Mêmes variables et mêmes défauts dans
# maquette-par-reference/scripts/generer-image-api.sh : copie imposée par deux langages, à changer ensemble.
RELANCES_429 = int(os.environ.get('MAQUETTE_RELANCES_429', 6))
ATTENTE_429 = float(os.environ.get('MAQUETTE_ATTENTE_429', 20))
def attente_429(essai, retry_after, base=ATTENTE_429, plafond=300.0, alea=None):
    """Secondes à attendre avant la relance n° essai + 1 (essai part de 0) : Retry-After s'il se lit en secondes ; sinon
    min(base · 2^essai, plafond), plus un aléa de 0 à 50 % (des appels refusés ensemble ne repartent pas ensemble)."""
    try: return float(retry_after)
    except (TypeError, ValueError): pass
    import random
    return min(base * 2 ** essai, plafond) * (1 + 0.5 * (random.random() if alea is None else alea))
def verifier_appel(champs, verification):
    """Le vérificateur neutre (maquette-par-reference/scripts/verifier-appel.py) sur un appel d'OpenAI : verification = dict(genre,
    destination=(l, h) px CSS de la zone d'affichage, essai_rate=None, prompt=None). Refusé : SystemExit, aucun appel ; la décision
    va au journal du projet (Voky, 2026-12-11 : « avant chaque appel de API payante, il faut qu'il y ait un vérificateur »)."""
    import subprocess, sys
    if not verification:
        raise SystemExit("appel payant sans vérification : verification=dict(genre=…, destination=(l, h)) exigé (verifier-appel.py)")
    if str(champs.get('n', '1')) != '1' or champs.get('model') != 'gpt-image-2.6-sunburst' or 'quality' not in champs:
        raise SystemExit(f"appel refusé : une image (n=1), modèle gpt-image-2.6-sunburst, effort explicite ; reçu n={champs.get('n')}, "
                         f"model={champs.get('model')}, quality={champs.get('quality')} (réfutateur, 2026-12-11)")
    script = pathlib.Path(__file__).resolve().parents[2] / 'maquette-par-reference/scripts/verifier-appel.py'
    assert script.exists(), script
    l, h = verification['destination']
    cmd = [sys.executable, str(script), '--outil', 'openai', '--genre', verification['genre'], '--destination', f'{l}x{h}',
           '--effort', str(champs.get('quality', EFFORT)), '--taille', str(champs['size'])]
    if verification.get('prompt'): cmd += ['--prompt', str(verification['prompt'])]
    if verification.get('essai_rate'): cmd += ['--essai-rate', str(verification['essai_rate'])]
    if subprocess.run(cmd).returncode != 0:
        raise SystemExit('appel refusé par le vérificateur (raisons ci-dessus)')


def appel_images(point, champs, fichiers, relances=RELANCES_429, verification=None):
    """Un appel à l'API d'images d'OpenAI (point : 'edits' ou 'generations') ; rend la réponse JSON. Le vérificateur passe d'abord
    (verifier_appel, verification exigée). Un 429 de cadence attend (attente_429) et se relance, relances fois au plus ; tout autre
    refus, quota compris (insufficient_quota), s'arrête aussitôt."""
    import json, sys, time, urllib.request, urllib.error
    verifier_appel(champs, verification)
    corps, borne = corps_images(champs, fichiers)
    for essai in range(relances + 1):
        req = urllib.request.Request(f'https://api.openai.com/v1/images/{point}', data=corps, method='POST',
                                     headers={'Authorization': 'Bearer ' + cle_openai(), 'Content-Type': 'multipart/form-data; boundary=' + borne})
        try: return json.load(urllib.request.urlopen(req, timeout=900))
        except urllib.error.HTTPError as e:
            texte = e.read().decode(errors='replace')
            if e.code != 429 or 'insufficient_quota' in texte or essai == relances: raise SystemExit(f"refus de l'API {e.code} : {texte[:600]}")
            s = attente_429(essai, e.headers.get('Retry-After') if e.headers else None)
            print(f"429 : relance {essai + 1}/{relances} dans {s:.0f} s", file=sys.stderr); time.sleep(s)
# Limites d'une image de l'API (gpt-image-2.6-sunburst), mesurées les 2026-11-18 et 19 (skill maquette-par-reference, « Une page plus
# haute qu'un écran ») : côtés multiples de 16, bord de BORD_API px au plus, forme de FORME_API pour 1 au plus, entre PIXELS_API pixels.
# Seule source : remplir-trous.py (tranches) et taille_gif (planche d'un GIF).
BORD_API, FORME_API, PIXELS_API = 3840, 3, (655_360, 8_294_400)
BUDGET_GIF = PIXELS_API[1]   # pixels d'une requête d'image, toutes les images d'un GIF ensemble (960 × 960 × 9 passe, mesuré le 2026-11-20)
PLANCHE_GIF = BORD_API       # px : plus grand côté de la planche où l'API pose les images d'un GIF (celui d'une image de l'API)
def taille_gif(l, h, images, facteur=1.5, mini=512, budget=BUDGET_GIF):
    """La taille de chaque image du GIF d'un élément de l*h px dans la page : ses proportions, facteur fois sa taille (net une fois
    réduit), 512 px au moins sur son grand côté, en multiples de 16, toutes les images ensemble dans le budget de pixels d'une requête
    et dans la planche de l'API, grille la plus carrée de PLANCHE_GIF px de côté au plus : 1 280 px de côté par image pour 9 (3 × 3).
    Essai du 2026-11-20 : scène affichée sur 633 px, générée en 960 × 960, 9 images. Planche : calque e01 de Recrutez (1067 × 487),
    1408 × 640 refusé (400 « No supported sheet fits 9 GIF frames »), 1264 × 576 passé ; mesurée pour 9 images, supposée ailleurs."""
    colonnes = int(np.ceil(images ** 0.5)); rangees = -(-images // colonnes)
    s = facteur * max(1.0, mini / (facteur * max(l, h)))
    s = min(s, (budget / images / (l * h)) ** 0.5, PLANCHE_GIF / colonnes / l, PLANCHE_GIF / rangees / h)
    L, H = max(16, int(l * s + 1e-6) // 16 * 16), max(16, int(h * s + 1e-6) // 16 * 16)   # 300 × 1,7067 = 511,999…
    # la planche dans la forme de l'API : l'arrondi à 16 px portait celle d'un élément de 1762 × 592 (2,98 pour 1) à 3840 × 1248
    # (3,08), refusée en 400 (faq-bas, 2026-11-30) ; le petit côté grandit de 16 px tant que la planche et le budget le permettent,
    # sinon le grand rapetisse (un élément de plus de 3 pour 1 ne garde pas ses proportions : la planche ne le peut pas)
    for _ in range(PLANCHE_GIF // 16):
        pl, ph = colonnes * L, rangees * H
        if max(pl, ph) <= FORME_API * min(pl, ph): break
        if pl > ph:
            if rangees * (H + 16) <= PLANCHE_GIF and images * L * (H + 16) <= budget: H += 16
            else: L -= 16
        elif colonnes * (L + 16) <= PLANCHE_GIF and images * (L + 16) * H <= budget: L += 16
        else: H -= 16
    return L, H
def contour_gif(fichier):
    """Le contour utile d'un GIF, union de toutes ses images (un bras levé dans une seule image en fait partie) : (x0, x1, y0, y1) en
    fractions, comme contour-alpha.sh, pour le poser sur la boîte de son élément. Six décimales : contour × taille retombe sur le pixel
    (à trois, la marge de 2 px d'un GIF de 1 269 px valait 2,54 px, 2026-11-29)."""
    from PIL import Image, ImageSequence
    g = Image.open(fichier); m = None
    for f in ImageSequence.Iterator(g):
        a = np.asarray(f.convert('RGBA'))[..., 3] > 0; m = a if m is None else m | a
    ys, xs = np.nonzero(m); H, W = m.shape
    return tuple(float(round(v, 6)) for v in (xs.min() / W, (xs.max() + 1) / W, ys.min() / H, (ys.max() + 1) / H))
# Taille d'un groupe (Voky, 2026-11-20), en part de la largeur de l'écran : petit sous 25 %, moyen jusqu'à 75 %,
# grand au-delà (« ce qui prend la largeur de l'écran »). Seuls petits et moyens deviennent des calques animés ;
# un grand reste au fond, fixe : le repeindre derrière lui laisse un fond mal fait (guirlandes et arc-en-ciel, 92 %).
PETIT, GRAND = 0.25, 0.75
def taille(largeur, ecran): f = largeur / ecran; return 'petit' if f < PETIT else ('moyen' if f < GRAND else 'grand')
# Les vies (animations au repos) : le bloc css du SKILL.md d'animer-en-gif, seule source ; l'analyseur balaie chaque calque par la sienne.
def _fonctions(t):
    """Fonctions d'une transformation css dans l'ordre : [('translateY', [-26.0]), ('scale', [0.97, 1.04])] ; none : []."""
    return [] if t.strip() == 'none' else [(f, [float(v.strip().replace('px', '').replace('deg', '')) for v in a.split(',')])
                                           for f, a in re.findall(r'([a-zA-Z]+)\(([^)]*)\)', t)]
def vies():
    """{classe : (images clés [(part 0 à 1, fonctions)], origine en fractions de la boîte)} pour chaque classe animée du bloc css."""
    css = re.search(r'```css\n(.*?)```', (pathlib.Path(__file__).resolve().parents[2] / 'animer-en-gif' / 'SKILL.md').read_text(), re.S).group(1)
    cles = {}
    for nom, corps in re.findall(r'@keyframes ([\w-]+)\{(.*?\})\}', css):
        cles[nom] = sorted((float(p.rstrip('%')) / 100, _fonctions(t.group(1)) if (t := re.search(r'transform:([^;]+)', d)) else [])
                           for parts, d in re.findall(r'([\d%,]+)\{([^}]*)\}', corps) for p in parts.split(','))
    out = {}
    for classe, anim, reste in re.findall(r'^\.([a-z-]+)\{animation:([\w-]+)([^}]*)\}', css, re.M):
        o = re.search(r'transform-origin:([\d.]+)% ([\d.]+)%', reste)
        out[classe] = (cles[anim], (float(o.group(1)) / 100, float(o.group(2)) / 100) if o else (0.5, 0.5))
    return out
def _matrice(fonctions):
    M = np.eye(3)
    for f, v in fonctions:
        if f == 'translateX': F = [[1, 0, v[0]], [0, 1, 0]]
        elif f == 'translateY': F = [[1, 0, 0], [0, 1, v[0]]]
        elif f == 'scale': F = [[v[0], 0, 0], [0, v[-1], 0]]
        elif f == 'rotate': c, s_ = np.cos(np.radians(v[0])), np.sin(np.radians(v[0])); F = [[c, -s_, 0], [s_, c, 0]]
        else: raise ValueError(f'transformation inconnue : {f}')
        M = M @ np.vstack([F, [0, 0, 1]])
    return M
def _poses(boite, vie, pas=10):
    """Les transformations d'une vie sur toute l'animation (images clés et pas intermédiaires) : (matrice 3×3, origine) ; un point p
    va en M·(p − o) + o. boite : (x, y, l, h) de l'image animée, d'où se prend l'origine."""
    cles, (ox, oy) = vies()[vie]; x, y, l, h = boite; o = np.array([x + ox * l, y + oy * h])
    for (t0, f0), (t1, f1) in zip(cles, cles[1:]):
        meme = [f for f, _ in f0] == [f for f, _ in f1]
        for k in (np.linspace(0, 1, pas) if meme else (0, 1)):
            fs = [(f, [a + k * (b - a) for a, b in zip(va, vb)]) for (f, va), (_, vb) in zip(f0, f1)] if meme else (f0 if k == 0 else f1)
            yield _matrice(fs), o
def _bouge(pts, M, o):
    """Points (2 × n) déplacés par une pose de _poses."""
    q = pts - o[:, None]; return (M @ np.vstack([q, np.ones(q.shape[1])]))[:2] + o[:, None]
def balaye(m, boite, vie, pas=10):
    """Les pixels m d'un calque (page entière, à sa place du montage), balayés par sa vie : l'union de leurs positions sur toute
    l'animation (images clés et pas intermédiaires). boite : (x, y, l, h) de l'image animée, d'où se prend l'origine."""
    ys, xs = np.nonzero(m); pts = np.stack([xs + 0.5, ys + 0.5]); out = np.zeros_like(m)
    for M, o in _poses(boite, vie, pas):
        q = _bouge(pts, M, o)
        X, Y = np.floor(q[0]).astype(int), np.floor(q[1]).astype(int); ok = (X >= 0) & (X < m.shape[1]) & (Y >= 0) & (Y < m.shape[0])
        out[Y[ok], X[ok]] = True
    return nd.binary_dilation(out)
def decolle(m, boite, vie, pas=10):
    """De combien de px, au plus, un calque collé au bord de la page s'en détache en vivant : le fond repeint se voit alors contre le
    bord (bâtiment coupé par le bord gauche qui saute : scale(.97), 2026-11-20). 0 s'il ne touche pas le bord, ou s'il ne bouge que
    le long de lui (flotte-bas contre un bord gauche ou droit)."""
    H, W = m.shape; ys_g, ys_d, xs_h, xs_b = np.nonzero(m[:, 0])[0], np.nonzero(m[:, -1])[0], np.nonzero(m[0])[0], np.nonzero(m[-1])[0]
    cotes = [(np.stack([np.full(len(ys_g), 0.5), ys_g + 0.5]), (1, 0)), (np.stack([np.full(len(ys_d), W - 0.5), ys_d + 0.5]), (-1, 0)),
             (np.stack([xs_h + 0.5, np.full(len(xs_h), 0.5)]), (0, 1)), (np.stack([xs_b + 0.5, np.full(len(xs_b), H - 0.5)]), (0, -1))]
    pire = 0.0
    for M, o in _poses(boite, vie, pas):
        for pts, (dx, dy) in cotes:
            if pts.shape[1]:
                q = _bouge(pts, M, o)
                pire = max(pire, float((dx * (q[0] - pts[0]) + dy * (q[1] - pts[1])).max()))
    return pire


ECRAN = 1080


def calques_ecran2(couvre, n):
    """Les calques (indices 0..n-1 de couvre, -1 ailleurs) qui atteignent l'écran 2 (y ≥ 1080). Une page d'un seul écran, peinte en
    1088 px (1080 arrondi au multiple de 16 de l'API), n'en a pas (kumo, 2026-12-07)."""
    if couvre.shape[0] <= -(-ECRAN // 16) * 16: return []
    bas = couvre[ECRAN:]
    return [k for k in range(n) if (bas == k).any()]
