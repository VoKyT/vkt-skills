"""Repeint ce qu'il y a derrière les groupes et l'interface (ciel et nuages) par une retouche API limitée au masque, puis compose le
fond : la page telle quelle hors des trous, la retouche dedans, raccordée en ton à la page au bord des trous (raccorder) et fondue sur
3 px (skill repeindre-le-fond). Les trous partent remplis de la couleur limite du ciel (PREREMPLI) : laissés tels quels, une page à grands
trous revenait en noir (« Votre logiciel sur mesure », 84 % de trous ; Recrutez, 69 % ; accueil, trou du bord haut ; 2026-11-27) ;
préremplis de #a2e0f5, le repeint de l'accueil est sorti propre. Une retouche noire ou transparente dans les trous s'arrête en code 1,
sans fond.png. --entiere garde l'image entière de l'API, plafonnée ensuite comme le fond (voir raccorder).
Une page plus haute que ce que l'API accepte (page de profil raccordée, environ 6 000 px) se repeint par tranches, un appel par
tranche : chaque groupe de trous en entier dans une seule tranche, avec CONTEXTE px de page au-dessus et au-dessous (un groupe plus
haut qu'une tranche s'y coupe en morceaux) ; de haut en bas, chaque tranche voit ce que les précédentes ont repeint, ne repeint que le
reste et se raccorde en ton à la page et à elles ; une page qui tient en un appel garde son appel unique, son prompt et sa sortie.
--surfaces <surfaces.png> (decouper.py --surface) : ces trous-là, posés sur une carte, un champ ou une pilule, ne partent pas à l'API
(elle y peignait du ciel, des plaques roses ou des marches, 2026-11-30) ; ils se repeignent par calcul depuis la surface autour
(harmonique), et etendre n'entre pas dans la matière de leur carte (panneau). Sans autre trou, aucun appel : fond.png seul.
Usage : remplir-trous.py <page.png> <trous.png> <sortie/> [prompt.txt] [--entiere] [--surfaces <surfaces.png>] [--effort low|medium|high|xhigh|max]  → fond.png, retouche.png, job.json (jetons) ;
par tranches, en plus : tranche-<k>.png (la retouche de chaque appel), et job.json donne la place et les jetons de chaque tranche.
Modèle gpt-image-2.6-sunburst, effort commun.EFFORT et complexité commun.COMPLEXITE (Voky). Clé : OPENAI_API_KEY du fichier MAQUETTE_CLE_ENV, jamais affichée.
L'appel passe en direct : route_media.py n'envoie pas de masque. Lancer : uv run -q --with Pillow --with numpy --with scipy python …"""
import base64, json, pathlib, sys, tempfile, warnings, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix, identity
from scipy.sparse.linalg import splu
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'decor-en-calques' / 'scripts'))   # commun.py : une seule source, dans decor-en-calques
import commun
PROMPT = ("Edit the attached web page only inside the transparent areas of the mask. Inside each area, remove what stands there and "
          "paint what is behind it, continuing exactly what surrounds the area: the light turquoise sky, in exactly the same colour and the "
          "same light as the sky just around the area, and the soft white clouds with very light violet shading, their shapes completed "
          "naturally. Inside the areas there is only sky and clouds: never paint a character, an animal, a building, an object, a sign, a "
          "text, a panel, an island, grass, a hill, any ground or any new element. Outside the areas, keep the image exactly as it is. Same "
          "canvas size and same framing. Paint every area fully opaque, edge to edge: never leave any area transparent, empty, dark or black.")
# Le prompt du troisième appel de « Votre logiciel sur mesure » (2026-11-27), le seul propre sur 84 % de trous. Aucune couleur écrite :
# l'API suit l'hexadécimal plus que l'image et sortait un ciel plus pâle ; sans « only sky and clouds », elle inventait des îlots
# d'herbe et une prairie ; sans « fully opaque », elle rendait les trous transparents, donc noirs.
PREREMPLI = (162, 224, 245)   # #a2e0f5, la couleur limite du ciel, dans les trous de l'image envoyée
NOIR = 0.01                   # part des pixels d'un trou à moins de 30 sur chaque canal (ou transparents) au-delà de laquelle l'appel a échoué
MODELE = 'gpt-image-2.6-sunburst'
BORD, FORME, PIXELS = commun.BORD_API, commun.FORME_API, commun.PIXELS_API   # limites de l'API (commun)
CONTEXTE = 256   # px de page au-dessus et au-dessous d'un groupe de trous, dans la tranche qui le repeint (moins au bord de la page)
FONDU = 12       # portée du fondu de 3 px (gaussienne de σ 3) : au-delà, la page reste au pixel ; deux trous à moins de 2 × FONDU font un groupe


def hauteur_max(l):
    """La plus haute tranche qu'accepte l'API pour une largeur de l px : bord, forme et pixels, en multiple de 16."""
    return min(BORD, FORME * l, PIXELS[1] // l) // 16 * 16


def composer(p, m, t, bloc=512):
    """Le fond : la page p hors des trous m, la retouche t dedans, fondue sur 3 px ; par bandes de rangées, mêmes calculs qu'en un bloc."""
    w = nd.gaussian_filter(m.astype(float), 3); out = np.empty_like(p)
    for y in range(0, p.shape[0], bloc):
        ww = w[y:y + bloc][..., None]
        out[y:y + bloc] = (p[y:y + bloc].astype(float) * (1 - ww) + t[y:y + bloc].astype(float) * ww + .5).astype(np.uint8)
    return out


def laplace(inconnu, connu, valeur, eps=1e-6):
    """valeur (h, w, c) dont les pixels inconnu sont remplacés par la solution de l'équation de Laplace (5 points, résolution directe) :
    chacun vaut la moyenne de ses voisins inconnus ou connus ; un voisin ni l'un ni l'autre, ou hors de la grille, ne compte pas
    (bord libre). Un morceau sans voisin connu tend vers 0 (régularisation eps) ; eps fausse un grand morceau (4 niveaux sur une
    rangée de 300 × 1 640 px) : harmonique, dont chaque morceau a un bord connu, passe 0. Partagée par raccorder (grille des cases) et
    harmonique (au pixel)."""
    h, w = inconnu.shape; N = int(inconnu.sum()); out = valeur.astype(float).copy()
    if not N: return out
    idx = -np.ones((h, w), int); idx[inconnu] = np.arange(N); ys, xs = np.nonzero(inconnu); i = idx[ys, xs]
    lignes, colonnes, degre, b = [], [], np.zeros(N), np.zeros((N, out.shape[2]))
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = ys + dy, xs + dx; dans = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w); yy, xx = np.clip(yy, 0, h - 1), np.clip(xx, 0, w - 1)
        inc, con = dans & inconnu[yy, xx], dans & connu[yy, xx]
        lignes.append(i[inc]); colonnes.append(idx[yy[inc], xx[inc]]); degre += inc | con; np.add.at(b, i[con], out[yy[con], xx[con]])
    lignes, colonnes = np.concatenate(lignes), np.concatenate(colonnes)
    L = coo_matrix((np.r_[-np.ones(len(lignes)), np.maximum(degre, 1)], (np.r_[lignes, np.arange(N)], np.r_[colonnes, np.arange(N)])),
                   shape=(N, N)).tocsc() + eps * identity(N, format='csc')   # un trou sans bord connu garde sa retouche (correction nulle)
    lu = splu(L, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True))   # symétrique : degré minimum, 3 fois moins de mémoire
    out[ys, xs] = lu.solve(b); return out                                            # que l'ordre par défaut (2 M px : 4,1 Go contre 8,3)


RACCORD = 8   # px : la case de la correction de ton (raccorder)


def raccorder(p, m, t, K=RACCORD):
    """La retouche t raccordée en ton à la page p au bord des trous m. D = page − retouche sur l'anneau de 2 à 8 px hors des trous
    (pixels lisses, |D| borné à 40, médiane par case de K px) ; une correction harmonique dans les trous (équation de Laplace sur la
    grille des cases), égale à D sur leur bord, lissée, ajoutée à la retouche. Sans elle, le fondu de 3 px laissait la dérive de ton de
    l'API en couture (Projets, ΔE 3,8 à 5,0 au bord des boîtes, 2026-11-27 ; d'un appel à l'autre, le ton varie).
    Mesuré le 2026-11-27, couture = ΔE de part et d'autre du bord des trous (4 à 8 px, ciel lisse), médiane et 90e centile :
    « Votre logiciel » (84 % de trous) 4,4 et 13,7 en collage simple, 1,9 et 7,9 raccordé ; Projets (65 %) 6,2 et 15,7, puis 0,9 et
    8,5. L'image entière de l'API n'a pas de couture (0,9 et 5,6 ; 0,6 et 7,0) mais change la page hors des trous de ΔE 6 et 13 en
    moyenne (20 et 42 au 95e centile : elle redessine le décor gardé) : le collage raccordé reste le défaut. Il garde le bout de page
    entre deux grands trous tel quel, et un nuage coupé par le bord d'un trou s'y voit : --entiere, page à regarder au cas par cas."""
    P, R = p.astype(float), t.astype(float); H, W = m.shape; h, w = -(-H // K), -(-W // K)
    gris = P.mean(-1); lisse = np.hypot(nd.sobel(gris, 0), nd.sobel(gris, 1)) / 8 < 3
    anneau = nd.binary_dilation(m, iterations=8) & ~nd.binary_dilation(m, iterations=2) & lisse
    cases = lambda x: np.pad(x, ((0, h * K - H), (0, w * K - W)) + ((0, 0),) * (x.ndim - 2)).reshape(h, K, w, K, *x.shape[2:])
    A = cases(anneau); connu = A.sum((1, 3)) >= 4; valeur = np.zeros((h, w, 3))
    for c in range(3):
        v = np.where(A, cases(np.clip(P[..., c] - R[..., c], -40, 40)), np.nan).transpose(0, 2, 1, 3).reshape(h, w, -1)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning); valeur[..., c] = np.where(connu, np.nanmedian(np.where(connu[..., None], v, 0.0), -1), 0)
    inconnu = (cases(m).mean((1, 3)) > 0.5) & ~connu; C = laplace(inconnu, connu, np.where(connu[..., None], valeur, 0.0))
    Cf = np.stack([nd.gaussian_filter(nd.zoom(C[..., c], K, order=1)[:H, :W], 4) for c in range(3)], -1)
    return np.clip(R + Cf, 0, 255)


def harmonique(f, s):
    """f (H × W × c) dont les pixels s sont remplacés par la solution de l'équation de Laplace égale à f autour (bord de la page :
    libre) : une surface lisse continuée depuis ce qui la borde, sans l'API (--surfaces). Résolution directe exacte, morceau par morceau
    (laplace) ; mesuré le 2026-11-30 : la carte de Nous contacter (2 008 320 px) en 21 s et 2,7 Go, les surfaces de la FAQ (2,7 M px) en 14 s.
    Trois méthodes essayées sur les pages du 2026-11-30 (Task 1.2 de PROMPT-20261125-001) : la cascade de Jacobi de Nous contacter (sans
    résolution exacte au plus grossier : 16 à 64 niveaux d'écart à la solution exacte sur un pourtour bruité ; sur la carte de la page,
    ΔE moyen 1,8, un creux au centre au contraste poussé), le Poisson guidé par une
    retouche de l'API de la FAQ (garde la texture de l'API, et coûte un appel), Laplace exact de Confidentialité, retenu : rien d'inventé,
    seule la surface autour ; une grille grossière suivie de surrelaxation gardait 2 niveaux d'écart sur 1 200 × 1 000 px."""
    H, W = s.shape; out = np.asarray(f, float).copy(); lab, n = nd.label(s)
    for j, sl in enumerate(nd.find_objects(lab), 1):
        b = (slice(max(0, sl[0].start - 1), min(H, sl[0].stop + 1)), slice(max(0, sl[1].start - 1), min(W, sl[1].stop + 1)))
        t = lab[b] == j
        if t.all(): raise SystemExit('surfaces : une surface couvre toute la page, rien autour pour la continuer')
        out[b] = laplace(t, ~t, out[b], eps=0)
    return out


LISSE_PANNEAU, BORD_PANNEAU = 1.0, 20   # gradient (gris, sobel / 8) sous lequel la matière d'un panneau est lisse ; px gardés autour
# d'elle : liseré et ombre (jusqu'à 11 px au bas des cartes de Confidentialité, où le dégradé du liseré dépasse le seuil), plus le
# déplacement du bord que l'API redessine (4 à 6 px), plus le fondu de 3 px
PORTEE_PANNEAU = 150   # px : la matière d'un panneau ne se cherche pas plus loin de ses surfaces. La carte en déborde de 60 (FAQ), 75 à 90
# (Confidentialité) et 110 px (Nous contacter) ; une carte nuage soudée à un banc de nuages l'emportait jusqu'au ciel de l'écran 1,
# où etendre ne passait plus : le liseré lumineux d'un texte peint restait en trait entre deux trous (FAQ, 2026-11-30)


def panneau(p, s):
    """La matière des panneaux qui portent les surfaces s : le clair lisse de la page d'un tenant avec leur pourtour (3 px), élargi de
    BORD_PANNEAU px (liseré blanc, ombre, lueur, et le bord tel que l'API le déplace). etendre n'y entre jamais : la retouche de l'API y redessinait la carte (Confidentialité,
    bord bas des cartes déplacé de 4 à 6 px, 2026-11-30). Mesuré sur Confidentialité et Nous contacter : à ce seuil, chaque carte seule ;
    une carte nuage soudée à un banc de nuages (FAQ) l'emporterait avec elle, jusqu'au ciel : à PORTEE_PANNEAU px des surfaces au plus."""
    if not s.any(): return s.copy()
    hsv = np.asarray(Image.fromarray(np.asarray(p).astype(np.uint8)).convert('HSV')).astype(float) / 255
    gris = np.asarray(p).astype(float).mean(-1); lisse = np.hypot(nd.sobel(gris, 0), nd.sobel(gris, 1)) / 8 < LISSE_PANNEAU
    pres = nd.distance_transform_edt(~s) <= PORTEE_PANNEAU
    lab_, _ = nd.label(lisse & commun.clair_hsv(hsv) & ~s & pres); k = np.unique(lab_[nd.binary_dilation(s, iterations=3) & (lab_ > 0)])
    return nd.distance_transform_edt(~(np.isin(lab_, k[k > 0]) | s)) <= BORD_PANNEAU


ETENDRE, ECART_FORME = 160, 8   # px de portée hors des trous ; ΔE (Lab) au-delà duquel la retouche raccordée n'a pas la forme de la page


def etendre(p, m, t, portee=ETENDRE, ecart=ECART_FORME, garde=None):
    """Les trous m étendus au fond de la page (ciel et nuages, jamais un élément ni l'interface) où la retouche raccordée t dessine
    autre chose que la page, d'un tenant avec un trou et à moins de portee px : le nuage que l'API peint à cheval sur le bord d'un trou
    s'y arrêtait droit contre le ciel de la page (Recrutez, gauche de la carte Product Engineer, x 40, y 1700-1850), et le bout de
    nuage de la page resté entre deux trous y était coupé (« Votre logiciel sur mesure »), 2026-11-27. Le raccord corrige le ton, pas la
    forme : la forme vient de la retouche, jusqu'à ce que retouche et page se rejoignent (ciel contre ciel), où le fondu de 3 px suffit.
    garde : ce qu'il ne prend jamais (panneau : la matière des cartes qui portent une surface).
    Le ciel est celui de la page (commun.ciel_de_page, cherché sur la page aux trous repeints : l'interface n'y compte plus), pas toute
    plage de sa teinte : la porte bleu clair d'un coffre gardé au fond y était remplacée par celle de l'API (Confidentialité, 2026-11-30)."""
    hsv = np.asarray(Image.fromarray(p.astype(np.uint8)).convert('HSV')).astype(float) / 255
    ciel = commun.ciel_de_page(np.where(m[..., None], np.asarray(t, float), p))[0]
    fond = (ciel | commun.nuage(hsv) | commun.clair_hsv(hsv)) & ~m
    if garde is not None: fond &= ~garde
    lab = lambda x: commun._lab(np.asarray(x))
    autre = np.sqrt(((lab(t.round().astype(np.uint8)) - lab(p)) ** 2).sum(-1)) > ecart
    pres = nd.distance_transform_edt(~m) <= portee; candidat = nd.binary_opening(fond & autre & pres, iterations=1)
    lab_, n = nd.label(candidat)
    if not n: return m
    touche = np.unique(lab_[nd.binary_dilation(m, iterations=2) & (lab_ > 0)])
    return m | nd.binary_closing(np.isin(lab_, touche[touche > 0]), iterations=2) & fond


def noire(t, m):
    """La part des pixels des trous m que la retouche t (RGB ou RGBA) rend noirs (moins de 30 sur chaque canal) en plage épaisse, ou
    transparents. Un trait noir de 8 px au plus (contour d'un nuage kawaii) part à l'ouverture : il ne compte pas (kumo,
    calendrier, 2026-12-07 : 2,7 et 3,9 % de « noir », rien que des contours)."""
    a = np.asarray(t); mauvais = nd.binary_opening((a[..., :3] < 30).all(-1), iterations=4)
    if a.shape[-1] == 4: mauvais |= a[..., 3] < 128
    return float(mauvais[m].mean()) if m.any() else 0.0


def couper(lab, n, hauteur):
    """Les groupes (étiquettes lab, 1 à n) plus hauts que hauteur, coupés en morceaux de rangées égaux, chacun sous hauteur : un
    morceau est un groupe de plus (étiquette n + 1, …), plus bas que le précédent. Rend (lab, nombre de groupes)."""
    for j, sl in enumerate(nd.find_objects(lab)[:n], 1):
        haut, bas = sl[0].start, sl[0].stop; k = -(-(bas - haut) // hauteur)
        for i in range(1, k):
            ya, yb = haut + (bas - haut) * i // k, haut + (bas - haut) * (i + 1) // k; bande = lab[ya:yb]
            n += 1; bande[bande == j] = n
    return lab, n


def plan(m, h_tranche, contexte=CONTEXTE):
    """Les tranches d'une page dont le masque m (True = trou) est plus haut que h_tranche : (étiquettes des groupes, [(y0, [groupes])]).
    Un groupe : des trous à moins de 2 × FONDU px, avec leur fondu. Chaque groupe va en entier dans une seule tranche, CONTEXTE px de
    page au-dessus et au-dessous (moins au bord de la page, ou s'il est trop haut pour en avoir autant) ; une tranche prend tous les
    groupes qui tiennent dans sa hauteur, puis se centre sur eux. La coupe passe donc entre les groupes, ou les tranches se recouvrent.
    Un groupe plus haut qu'une tranche se coupe en morceaux (couper), chacun avec son contexte : main() les repeint de haut en bas, chaque
    tranche voyant ce que les précédentes ont repeint (4 825 px au Product Engineer, refusé puis taillé à la main, 2026-11-27)."""
    H = m.shape[0]; besoins = []
    if not m.any(): return np.zeros(m.shape, np.int32), []   # sans trou, rien à repeindre (et sans zéro, la distance part du coin)
    lab, n = nd.label(nd.distance_transform_edt(~m) <= FONDU)
    if 2 * contexte >= h_tranche: raise SystemExit(f'tranches de {h_tranche} px : trop basses pour {contexte} px de contexte')
    lab, n = couper(lab, n, h_tranche - 2 * contexte)
    for j, sl in enumerate(nd.find_objects(lab), 1):
        haut, bas = sl[0].start, sl[0].stop
        c = min(contexte, (h_tranche - (bas - haut)) // 2); besoins.append((max(0, haut - c), min(H, bas + c), j))
    restants, tranches = sorted(besoins), []
    while restants:
        y0 = min(restants[0][0], H - h_tranche)
        pris = [g for g in restants if g[0] >= y0 and g[1] <= y0 + h_tranche]
        a, b = min(g[0] for g in pris), max(g[1] for g in pris)
        tranches.append((int(np.clip((a + b - h_tranche) // 2, max(0, b - h_tranche), min(a, H - h_tranche))), [g[2] for g in pris]))
        restants = [g for g in restants if g not in pris]
    return lab, tranches


def _somme(a, b):
    """Les jetons de deux appels additionnés, champ par champ (usage de l'API, dictionnaires imbriqués)."""
    if isinstance(a, dict) and isinstance(b, dict): return {k: _somme(a.get(k), b.get(k)) for k in {**a, **b}}
    return (a or 0) + (b or 0) if isinstance(a or 0, (int, float)) and isinstance(b or 0, (int, float)) else a or b


def _echec(part, ou):
    return (f"l'API a rendu {100 * part:.1f} % des trous noirs ou transparents ({ou}) : fond.png non écrit, relancer l'appel "
            f"(job.json garde les jetons) ; des trous sur plus de la moitié de la page reviennent noirs à chaque appel (kumo, 88 % de "
            f"trous : 68 à 83 % rendus noirs, 2026-12-07) : les réduire d'abord, decouper.py --garder-interface quand le HTML couvre "
            f"l'interface peinte")


def main(argv):
    global EFFORT
    if {'-h', '--help'} & set(argv): print(__doc__); return
    EFFORT = commun.EFFORT
    if '--effort' in argv:
        k = argv.index('--effort'); EFFORT = argv[k + 1]; argv = argv[:k] + argv[k + 2:]
        if EFFORT not in ('low', 'medium', 'high', 'xhigh', 'max'): raise SystemExit(f'--effort {EFFORT} : low, medium, high, xhigh ou max')
    entiere = '--entiere' in argv; argv = [x for x in argv if x != '--entiere']
    surfaces = None
    if '--surfaces' in argv: k = argv.index('--surfaces'); surfaces = argv[k + 1]; argv = argv[:k] + argv[k + 2:]
    if len(argv) < 3: print(next(l for l in __doc__.splitlines() if l.startswith('Usage')), file=sys.stderr); sys.exit(2)
    page, trous, sortie = argv[:3]; out = pathlib.Path(sortie); out.mkdir(parents=True, exist_ok=True)
    prompt = open(argv[3]).read() if len(argv) > 3 else PROMPT
    P = Image.open(page).convert('RGB'); W, H = P.size; h_tranche = hauteur_max(W); p = np.asarray(P)
    s = np.asarray(Image.open(surfaces).convert('RGBA'))[..., 3] < 128 if surfaces else np.zeros((H, W), bool)   # repeintes par calcul
    T = np.asarray(Image.open(trous).convert('RGBA')).copy(); T[s, 3] = 255; m = T[..., 3] < 128   # les trous de l'API, sans les surfaces
    if not m.any():   # rien pour l'API : la page, ses surfaces repeintes par calcul
        if entiere: raise SystemExit('--entiere : aucun trou pour l\'API (tous sont des surfaces)')
        Image.fromarray((harmonique(p, s) + .5).clip(0, 255).astype(np.uint8)).save(out / 'fond.png')
        print(f'fond.png écrit sans appel : {int(s.sum())} px de surface repeints par calcul'); return
    garde = panneau(p, s); envoi = p.copy(); envoi[m] = PREREMPLI
    with tempfile.TemporaryDirectory() as tmp:
        if s.any(): trous = f'{tmp}/trous-api.png'; Image.fromarray(T).save(trous)   # le masque de l'API ne porte pas les surfaces
        _repeindre(P, p, T, m, s, garde, envoi, trous, out, prompt, entiere, h_tranche)


EFFORT = commun.EFFORT   # --effort le change pour un appel (essai des cinq efforts, Voky, 2026-12-08)


def _surfaces(chemin, s):
    """Le fond écrit en chemin, ses surfaces s repeintes par calcul (harmonique) depuis ce qui les entoure."""
    if s.any():
        f = np.asarray(Image.open(chemin).convert('RGB'))
        Image.fromarray((harmonique(f, s) + .5).clip(0, 255).astype(np.uint8)).save(chemin)
        print(f'surfaces : {int(s.sum())} px repeints par calcul')


def _repeindre(P, p, T, m, s, garde, envoi, trous, out, prompt, entiere, h_tranche):
    W, H = P.size
    if H <= h_tranche:   # la page tient en un appel
        taille = f'{W}x{H}'
        with tempfile.TemporaryDirectory() as tmp:
            Image.fromarray(envoi).save(f'{tmp}/page.png')
            r = commun.appel_images('edits', dict(model=MODELE, prompt=prompt, size=taille, quality=EFFORT, complexity=commun.COMPLEXITE, n='1'),
                                    [('image[]', f'{tmp}/page.png'), ('mask', trous)],
                                    verification=dict(genre='trous', destination=(W // 2, H // 2)))   # la page s'affiche à la moitié de ses px
        (out / 'retouche.png').write_bytes(base64.b64decode(r['data'][0]['b64_json']))
        json.dump(dict(usage=r.get('usage'), taille=taille, prompt=prompt), open(out / 'job.json', 'w'), indent=1, ensure_ascii=False)
        brute = Image.open(out / 'retouche.png').resize(P.size); part = noire(brute, m)
        if part > NOIR: raise SystemExit(_echec(part, 'appel unique'))
        t = np.asarray(brute.convert('RGB'))
        if entiere: Image.fromarray(t).save(out / 'fond.png')
        else: tr = raccorder(p, m, t); Image.fromarray(composer(p, etendre(p, m, tr, garde=garde), tr)).save(out / 'fond.png')
        _surfaces(out / 'fond.png', s); print('fond.png écrit ; jetons', json.dumps(r.get('usage'))[:160]); return
    if entiere: raise SystemExit("--entiere : seulement pour une page qui tient en un appel (par tranches, l'image entière n'existe pas)")
    if W % 16: raise SystemExit(f"largeur {W} px : une tranche doit avoir des côtés multiples de 16")
    lab, tranches = plan(m, h_tranche); retouche, raccordee, reste = p.copy(), p.astype(float), m.copy(); usage, faites = None, []
    # de haut en bas, chaque tranche voit ce que les précédentes ont repeint (raccordé) et ne repeint que le reste : le morceau d'un
    # trou plus haut qu'une tranche continue celui d'au-dessus ; puis il se raccorde en ton à la page et à lui (raccorder)
    with tempfile.TemporaryDirectory() as tmp:
        for k, (y0, groupes) in enumerate(tranches, 1):
            fp, fm = f'{tmp}/page-{k}.png', f'{tmp}/trous-{k}.png'; b = slice(y0, y0 + h_tranche)
            Tk = T[b].copy(); Tk[..., 3] = np.where(reste[b], 0, np.where(m[b], 255, Tk[..., 3]))   # repeint : du contexte
            Image.fromarray(envoi[b]).save(fp); Image.fromarray(Tk).save(fm)
            taille = f'{W}x{h_tranche}'
            r = commun.appel_images('edits', dict(model=MODELE, prompt=prompt, size=taille, quality=EFFORT, complexity=commun.COMPLEXITE, n='1'),
                                    [('image[]', fp), ('mask', fm)], verification=dict(genre='trous', destination=(W // 2, h_tranche // 2)))
            (out / f'tranche-{k}.png').write_bytes(base64.b64decode(r['data'][0]['b64_json']))
            brute = Image.open(out / f'tranche-{k}.png').resize((W, h_tranche)); t = np.asarray(brute.convert('RGB'))
            zone = np.isin(lab[b], groupes); retouche[b][zone] = t[zone]   # ses groupes, en entier
            tr = raccorder(envoi[b], reste[b], t); raccordee[b][zone] = tr[zone]
            fait = zone & reste[b]; envoi[b][fait] = tr[fait].round().astype(np.uint8); reste[b][zone] = False
            usage = _somme(usage, r.get('usage')); faites.append(dict(y0=y0, hauteur=h_tranche, taille=taille, groupes=len(groupes), usage=r.get('usage')))
            part = noire(brute, m[y0:y0 + h_tranche] & zone)
            if part > NOIR:
                json.dump(dict(usage=usage, taille=f'{W}x{H}', prompt=prompt, tranches=faites), open(out / 'job.json', 'w'), indent=1, ensure_ascii=False)
                raise SystemExit(_echec(part, f'tranche {k}'))
            print(f'tranche {k}/{len(tranches)} : rangées {y0} à {y0 + h_tranche}, {len(groupes)} groupe(s) de trous')
    Image.fromarray(retouche).save(out / 'retouche.png')
    json.dump(dict(usage=usage, taille=f'{W}x{H}', prompt=prompt, tranches=faites), open(out / 'job.json', 'w'), indent=1, ensure_ascii=False)
    Image.fromarray(composer(p, etendre(p, m, raccordee, garde=garde) & (retouche != p).any(-1) | m, raccordee)).save(out / 'fond.png')
    _surfaces(out / 'fond.png', s); print(f'fond.png écrit ; {len(tranches)} tranches ; jetons', json.dumps(usage)[:160])


if __name__ == '__main__':
    main(sys.argv[1:])
