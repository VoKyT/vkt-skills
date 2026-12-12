"""Anime en GIF un élément isolé d'une page (calque, scène, illustration), sur place, par une retouche de l'API (skill animer-en-gif).
Voky (2026-11-20) : « quand t'as fini d'isoler les éléments d'une page générée, tu peux le transformer en gif et le mettre dans notre
page en pensant à stocker l'original ». L'original (l'image fixe) se garde : il se sert en mouvement réduit.
Usage : animer-gif.py <élément.png> <sortie/> [--l L --h H] [--images 9] [--ms 160] [--details "…"] [--sans-fantome | --personnages "…"] [--recaler]
  --recaler : chaque image recalée sur le socle de la première (recaler()) ; les décalages vont dans job.json.
        animer-gif.py <élément.png> <sortie/> --reposer : refait element.gif et job.json depuis brut.gif et job.json de <sortie/>, sans
    appel à l'API (un GIF posé avant la marge transparente, 2026-11-28, ou par l'union de ses images, avant 2026-11-30) ; prompt,
    jetons, images et durée du job gardés ; original.png refait aussi, à servir avec lui ; element.webp aussi, même pose, en couleurs
    pleines, depuis les cases de decouper-planche.py (<sortie/>/cases/). Il repart de
    brut.gif : un fonçage fait après coup est perdu, relancer fantomes.py --foncer (acme-site) après la repose.
  --l, --h : sa taille dans la page (par défaut celle du fichier) ; la génération se fait à commun.taille_gif() (1,5 fois, dans le
    budget et dans la planche de l'API : 1 280 px de côté au plus pour 9 images).
  --details : ce qui bouge, propre à l'élément (« the ghosts type on the laptop », « the tree sways ») ; le reste vient du prompt commun.
  --sans-fantome : élément sans personnage (montage.json : "sans_fantome": true) ; voir prompt().
  --personnages "…" : personnages qui ne sont pas des fantômes, décrits à la place de la phrase des fantômes ; voir prompt().
Sorties : element.gif (son image 1 posée sur l'original, voir aligner()), original.png (l'original dans le même cadre, la marge que le
mouvement demande comprise : c'est lui qui se sert en mouvement réduit), brut.gif (le GIF de l'API), envoi.png (l'image envoyée, voir
envoi()), job.json (taille et contour utile d'element.gif, alignement, images, durée, jetons, prompt).
Un refus de la pose (--recaler, alpha non binaire, palette) arrive après l'appel : job.json est écrit avant elle (jetons, prompt,
original), brut.gif seul ; --reposer le pose sans l'API (comparatif-fantome de QA, 2026-11-29 : brut.gif payé, ni job ni jetons).
Modèle gpt-image-2.6-sunburst, effort EFFORT_GIF (high), complexité commun.COMPLEXITE (Voky).
Lancer : uv run -q --with Pillow --with numpy --with scipy python animer-gif.py …"""
import argparse, base64, json, pathlib, sys
import numpy as np
from PIL import Image, ImageSequence
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'decor-en-calques' / 'scripts'))   # commun.py : une seule source, dans decor-en-calques
import commun

CONTOUR = 40       # alpha du contour utile d'un original : le seuil de contour-alpha.sh (maquette-par-reference), celui du montage ;
                   # le WebP d'un original porte un bruit d'alpha faible
MARGE = commun.MARGE_FICHIER   # px transparents autour de element.gif (aligner), comme autour de tout fichier détouré
DECOUPE = MARGE + 2   # px : un original dont le contour vient à DECOUPE px de ses quatre bords est découpé à son contour (calque : 1 px
                      # au plus sur e01 à e05 de Recrutez avant la marge des fichiers) ; une image à part garde ses marges (48 px au
                      # moins, mesurés le 2026-11-26)
TRANSPARENT = 255  # indice transparent de chaque image d'element.gif
WEBP_QUALITE = 90  # element.webp, en couleurs pleines (Voky, 2026-12-12)


def envoi(rgba):
    """L'image envoyée à l'API : l'original, RGBA à zéro sous sa transparence (alpha sous commun.HORS). L'API lit la couleur qu'elle
    cache : sous un calque, le ciel de la page (193, 223, 252 sous l'alpha 0, calque e01 de Recrutez), où elle peignait ciel et
    nuages (2026-11-20) ; sous une image Codex, un voile gris. Le reste au pixel près, bord démêlé compris."""
    out = rgba.copy(); out[rgba[..., 3] < commun.HORS * 255] = 0; return out


# L'effort des GIF : high, le moins cher qui garde les oreilles de Yier entières sur les neuf images (kumo, 2026-12-08, cinq efforts
# comparés : low et medium les coupaient, max les frôlait ; Voky, « 2a ») ; commun.EFFORT (medium) reste celui des éléments et des trous.
# La norme du 2026-12-09 (medium d'abord, un cran de plus si l'essai rate) garde high ici : medium a déjà raté, mesuré.
EFFORT_GIF = 'high'


def prompt(details='', sans_fantome=False, fenetre=False, personnages=''):
    """Le prompt commun autour des details de l'élément : il fait sauter et cligner les personnages et dit la couleur des fantômes
    (#6b625b, la clarté des références, Voky 2026-12-01). sans_fantome : il ne parle d'aucun personnage et interdit d'en ajouter ; le prompt commun faisait inventer des fantômes
    à un bâtiment (calque e01 de Recrutez, 2026-11-20), ses details disant pourtant « add no ghost ». personnages : la description de
    personnages qui ne sont pas des fantômes, à la place de la phrase des fantômes et de leur couleur (Yier et Bubu de kumo, 2026-12-07)."""
    if sans_fantome:
        gestes = 'sparkles twinkle; lights glow softly; leaves, bushes and flags sway'
        garde = (' There is no character in this illustration: add no ghost, no person, no animal and no face anywhere. Keep everything '
                 'else EXACTLY identical to the image: same objects, colors, framing and scale; nothing moves out of its place.')
    elif personnages.strip():
        gestes = 'characters bounce softly, wave their arms, blink; sparkles twinkle; leaves and flags sway'
        garde = (' Keep everything else EXACTLY identical to the image: same characters, faces, objects, colors, framing and scale; '
                 'nothing moves out of its place. ' + personnages.strip())
    else:
        gestes = 'characters bounce softly, wave their short round arms, blink; sparkles twinkle; leaves and flags sway'
        garde = (' Keep everything else EXACTLY identical to the image: same characters, faces, objects, colors, framing and scale; '
                 'nothing moves out of its place. The ghosts are cute kawaii ghosts with very short round arms, no elbows, no wrists, no '
                 "fingers; their bodies keep the mascot's soft warm charcoal color (#6b625b): never lighter, never washed out, never blurred.")
    fond = (' This is a full opaque picture: keep its whole background, sky and clouds, exactly as it is, never transparent and never '
            'removed; draw no border around it; only the characters and their signs move.' if fenetre else ' Transparent background.')
    return (f'Animate this exact illustration into a short seamless looping animation, in place: small gentle motions only ({gestes}). '
            + details + garde + fond + ' The last frame flows back into the first one so the loop is seamless.')


def poser_fenetre(images, O):
    """Une fenêtre (--fenetre : l'illustration entière d'une case, opaque) se pose par son cadre, pas par son contour : chaque image de
    l'API est étirée sur le cadre de l'original, posée sur lui (ses trous montrent le ciel immobile), puis recoupée à son alpha. Caler le
    contour d'une image opaque estimait une échelle fausse (Priorités du QA : 1,16 × 1,19, un fantôme sorti du cadre, 2026-12-02) ;
    recouper sans mettre l'original à la taille du GIF rognait au quart haut gauche (cadre-1). Palette refaite par image (255 couleurs) :
    l'original y apporte les siennes. Rend (indices, palettes, original, pose, composer) ; composer(rgba) fait la même pose, en couleurs
    pleines, d'une image de la taille de celles de l'API (le WebP : une seule source pour les deux sorties)."""
    Ho, Lo = O.shape[:2]; o = Image.fromarray(O, 'RGBA'); opaque = O[..., 3] >= 128; indices, palettes = [], []
    etirer = lambda a: np.asarray(Image.fromarray(a, 'RGBA').resize((Lo, Ho), Image.LANCZOS))
    dx, dy = caler_couleur(etirer(images[0]), O)

    def composer(a):
        e = etirer(a); d = np.zeros_like(e); ys, yd = (slice(max(0, -dy), Ho - max(0, dy)), slice(max(0, dy), Ho - max(0, -dy)))
        xs, xd = (slice(max(0, -dx), Lo - max(0, dx)), slice(max(0, dx), Lo - max(0, -dx))); d[yd, xd] = e[ys, xs]
        b = o.copy(); b.alpha_composite(Image.fromarray(d, 'RGBA')); b = np.asarray(b).copy(); b[~opaque, 3] = 0; return b
    for a in images:
        q = Image.fromarray(composer(a), 'RGBA').convert('RGB').quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        i = np.asarray(q).copy(); i[~opaque] = TRANSPARENT; indices.append(i.astype(np.uint8)); palettes.append(q.getpalette()[:255 * 3] + [0, 0, 0])
    return indices, palettes, O, dict(etire=True, translation=[dx, dy],
                                      fenetre="chaque image étirée sur le cadre de l'original, calée par la couleur, recoupée à son alpha"), composer


def caler_couleur(e, O, rayon=24):
    """La translation (dx, dy), en px de l'original, qui pose l'image étirée e sur l'original O au plus près de sa couleur (écart
    moyen sur les pixels opaques des deux) : l'API recadre parfois la fenêtre (prix-3-en du QA : 10 px, 2026-12-02). Cherchée au
    quart de la taille, puis affinée au pixel."""
    def ecart(a, b, dx, dy):
        H, W = a.shape[:2]
        A = a[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)]; B = b[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
        m = (A[..., 3] >= 128) & (B[..., 3] >= 128)
        return np.abs(A[..., :3].astype(float) - B[..., :3]).sum(-1)[m].mean() if m.sum() > 0.5 * m.size else np.inf
    q = 4; Hq, Wq = O.shape[0] // q, O.shape[1] // q
    eq = np.asarray(Image.fromarray(e, 'RGBA').resize((Wq, Hq))); oq = np.asarray(Image.fromarray(O, 'RGBA').resize((Wq, Hq)))
    r = rayon // q; _, gx, gy = min((ecart(oq, eq, x, y), x, y) for x in range(-r, r + 1) for y in range(-r, r + 1))
    _, dx, dy = min((ecart(O, e, x, y), x, y) for x in range(gx * q - q, gx * q + q + 1) for y in range(gy * q - q, gy * q + q + 1))
    return dx, dy


def _boite(m):
    ys, xs = np.nonzero(m); return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def _code(a):
    """La couleur de chaque pixel RGBA en un entier (R, G, B)."""
    return (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]


def couleurs(images):
    """Les couleurs opaques de toutes les images RGBA d'un GIF."""
    return set(np.unique(np.concatenate([_code(a)[a[..., 3] == 255] for a in images])).tolist())


def _recouvrement(Om, G1, sx, sy, f=1):
    """Pour l'image 1 (masque G1, px du GIF) ramenée en px de l'original à (sx, sy) px du GIF par px de l'original, puis réduite de f :
    (meilleur recouvrement des masques, dx, dy) sur toutes les translations ; dx, dy : coin de l'image ramenée dans l'original, en px de
    l'original réduit. Par corrélation (FFT)."""
    from scipy.signal import fftconvolve
    O = Om[::f, ::f].astype(float); h, w = max(1, round(G1.shape[0] / sy / f)), max(1, round(G1.shape[1] / sx / f))
    G = np.asarray(Image.fromarray(G1.astype(np.uint8) * 255).resize((w, h), Image.NEAREST)) > 127
    ov = fftconvolve(O, G[::-1, ::-1].astype(float), mode='full'); iou = ov / np.maximum(O.sum() + G.sum() - ov, 1)
    i, j = np.unravel_index(int(np.argmax(iou)), iou.shape); return float(iou[i, j]), j - (w - 1), i - (h - 1)


def caler(G1, Om, isotrope=True):
    """L'image 1 (masque opaque G1) posée sur l'original (masque Om, alpha > CONTOUR) : (sx, sy, tx, ty, recouvrement), x_g = sx·x_o + tx
    en px du GIF. Échelles cherchées autour du rapport des boîtes (± 8 %, par 1 %), sur des masques réduits, puis affinées (± 1 %, par
    0,25 %) au pixel ; isotrope : une seule échelle (image à part, aucune déformation) ; sinon, une par axe (calque : l'API ne garde
    pas ses proportions, 2 à 4 % mesurés)."""
    gx0, gy0, gx1, gy1 = _boite(G1); ox0, oy0, ox1, oy1 = _boite(Om)
    bx, by = (gx1 - gx0) / (ox1 - ox0), (gy1 - gy0) / (oy1 - oy0); f = max(1, round(max(Om.shape) / 300))
    meilleur = None
    for ax, ay, pas, ff in ((bx, by, 0.01, f), (None, None, 0.0025, 1)):
        if ax is None: ax, ay = meilleur[1], meilleur[2]
        if isotrope and ff == f: ax = ay = (bx * by) ** 0.5
        n = 8 if ff == f else 4; pres = sorted(range(-n, n + 1), key=abs)   # à recouvrement égal, l'échelle la plus proche de l'estimée
        for i in pres:
            for j in ([i] if isotrope else pres):
                sx, sy = ax * (1 + pas * i), ay * (1 + pas * j)
                v, dx, dy = _recouvrement(Om, G1, sx, sy, ff)
                if meilleur is None or v > meilleur[0]: meilleur = (v, sx, sy, dx * ff, dy * ff)
    v, sx, sy, dx, dy = meilleur
    return sx, sy, -sx * dx, -sy * dy, v


def aligner(images, original):
    """Les images RGBA du GIF de l'API posées sur leur original (RGBA) par leur image 1 : le <picture> du montage pose l'un et l'autre
    au même endroit, à la même largeur (le GIF au repos, l'original en mouvement réduit) ; l'image 1 doit donc retomber sur l'original.
    Poser l'union des images sur le contour de l'original la décalait et la rétrécissait dès que le mouvement élargit l'union d'un côté
    (Confidentialité : dossier +6, +6 px, salut +8, +6 px ; 58 GIF servis sur 75 au-delà de 2 px, 2026-11-30 ; contournement de la page :
    refonte/calques/confidentialite/poser-sur-original.py, dont ceci reprend la méthode).
    L'image 1 se cale sur l'original (caler : recouvrement maximal des masques). Image à part (ses marges) : une échelle, chaque image
    seulement translatée, sans rééchantillonnage. Original découpé à son contour (calque) : une échelle par axe, l'image 1 couvre la boîte
    du calque, chaque image étirée au plus proche voisin. Le cadre du GIF est celui de l'original à k px du GIF par px de l'original,
    élargi d'une marge (en px entiers de l'original) là où le mouvement sort de l'original, MARGE px transparents au moins à chaque bord
    du GIF (l'alpha d'un GIF est binaire : un bord opaque se lit comme une coupe, contrôle 4 de verifier_montage, 2026-11-28) ; l'original
    reçoit la même marge (original.png) : même cadre, mêmes proportions, pour le même <img>.
    Sans perte de couleur : chaque image garde ses couleurs exactes en palette, tout se fait sur les indices (une requantification par
    Pillow éclaircissait le corps des fantômes : 85 → 89 mesurés, 2026-11-20).
    Rend (images en indices, leurs palettes, original avec sa marge (RGBA), pose, cadrer) ; cadrer(rgba) fait la même pose, en couleurs
    pleines, d'une image de la taille de celles de l'API (le WebP : une seule source pour les deux sorties)."""
    if any(((a[..., 3] > 0) & (a[..., 3] < 255)).any() for a in images): raise SystemExit("GIF de l'API : alpha non binaire")
    union = np.any([a[..., 3] == 255 for a in images], axis=0)
    if not union.any() or not (images[0][..., 3] == 255).any(): raise SystemExit("GIF de l'API vide")
    Ho, Lo = original.shape[:2]; Om = original[..., 3] > CONTOUR; ox0, oy0, ox1, oy1 = _boite(Om)
    etire = max(ox0, oy0, Lo - ox1, Ho - oy1) <= DECOUPE
    sx, sy, tx, ty, v = caler(images[0][..., 3] == 255, Om, isotrope=not etire)
    k = max(sx, sy)                                                        # px du GIF par px de l'original dans le cadre
    ux0, uy0, ux1, uy1 = _boite(union)
    pl = max(0, int(np.ceil(MARGE / k - (ux0 - tx) / sx))); pt = max(0, int(np.ceil(MARGE / k - (uy0 - ty) / sy)))
    pr = max(0, int(np.ceil((ux1 - tx) / sx + MARGE / k - Lo))); pb = max(0, int(np.ceil((uy1 - ty) / sy + MARGE / k - Ho)))
    W, H = round((Lo + pl + pr) * k), round((Ho + pt + pb) * k)
    if etire:                                                              # plus proche voisin : x_g = tx + (x_c / k − pl)·sx
        sel_x = np.floor(tx + ((np.arange(W) + 0.5) / k - pl) * sx).astype(int); sel_y = np.floor(ty + ((np.arange(H) + 0.5) / k - pt) * sy).astype(int)
    else:                                                                  # translation entière : aucun rééchantillonnage
        sel_x = np.arange(W) - round(k * pl - tx); sel_y = np.arange(H) - round(k * pt - ty)
    hg, lg = images[0].shape[:2]; ok_x, ok_y = (sel_x >= 0) & (sel_x < lg), (sel_y >= 0) & (sel_y < hg)

    def cadrer(a, fond=0):
        """L'image a (H × W d'indices, ou RGBA) dans le cadre du GIF ; fond : ce qui l'entoure (transparent)."""
        c = np.full((H, W) + a.shape[2:], fond, a.dtype); c[np.ix_(ok_y, ok_x)] = a[np.ix_(sel_y[ok_y], sel_x[ok_x])]; return c
    indices, palettes = [], []
    for a in images:
        op = a[..., 3] == 255; c = np.unique(_code(a)[op])
        if len(c) > 255: raise SystemExit(f"GIF de l'API : {len(c)} couleurs dans une image, pas de palette exacte")
        i = np.full(a.shape[:2], TRANSPARENT, np.uint8); i[op] = np.searchsorted(c, _code(a)[op])
        cadre = cadrer(i, TRANSPARENT)
        if not etire and int((cadre != TRANSPARENT).sum()) != int(op.sum()): raise SystemExit('pose : du contenu sortirait du cadre')
        indices.append(cadre); palettes.append([int(v_) for x in c for v_ in ((x >> 16) & 255, (x >> 8) & 255, x & 255)] + [0] * 3 * (256 - len(c)))
    O = np.zeros((Ho + pt + pb, Lo + pl + pr, 4), np.uint8); O[pt:pt + Ho, pl:pl + Lo] = original
    return indices, palettes, O, dict(etire=bool(etire), echelle_x_y=[round(sx, 4), round(sy, 4)], translation=[round(tx, 1), round(ty, 1)],
                                      recouvrement=round(v, 3), marge_originale=[pl, pt, pr, pb]), cadrer


def recaler(images):
    """Chaque image RGBA de l'API translatée (px entiers) pour que son socle (bas 20 % de son contenu opaque : milieu en x, bas en y)
    rejoigne celui de la première : l'API décale en x les images d'une même colonne de sa planche 3 × 3 (Recrutez, 2026-11-27 et
    2026-11-29 : 0/14/26 px), et la pose d'un bloc gardait ce tremblement. Rien de redessiné. Refus si du contenu sortait du cadre
    (Marketing : 42 et 58 px). Rend (images, décalages [[dx, dy], …])."""
    def socle(a):
        m = a[..., 3] == 255; ys = np.nonzero(m.any(1))[0]; bas = ys.max() + 1 - max(1, round(0.2 * (ys.max() + 1 - ys.min())))
        c = np.nonzero(m[bas:].any(0))[0]; return (c.min() + c.max()) / 2, ys.max()
    x0, y0 = socle(images[0]); out, dec = [], []
    for a in images:
        x, y = socle(a); dx, dy = int(round(x0 - x)), int(y0 - y); n = decaler(a, dx, dy)
        perdu = int((a[..., 3] == 255).sum() - (n[..., 3] == 255).sum())
        if perdu: raise SystemExit(f'--recaler : image {len(out) + 1} décalée de {dx:+d}, {dy:+d} px, {perdu} px de contenu sortiraient du cadre ; '
                                   'GIF non recalé (relancer sans --recaler, ou le refaire)')
        out.append(n); dec.append([dx, dy])
    return out, dec


def decaler(a, dx, dy):
    """L'image a translatée de (dx, dy) px entiers dans son cadre, transparent où elle découvre."""
    H, W = a.shape[:2]; n = np.zeros_like(a)
    n[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = a[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]; return n


def lire_gif(chemin, ms):
    """Les images RGBA d'un GIF et leurs durées (ms à défaut)."""
    images, durees = [], []
    with Image.open(chemin) as g:
        for f in ImageSequence.Iterator(g):
            durees.append(f.info.get('duration', ms)); images.append(np.asarray(f.convert('RGBA')).copy())
    return images, durees


def ecrire_gif(chemin, indices, palettes, durees):
    """Écrit le GIF : chaque image en indices sur sa palette exacte, durées gardées, en boucle, fond transparent."""
    ims = []
    for i, pal in zip(indices, palettes):
        p = Image.fromarray(i, 'P'); p.putpalette(pal); ims.append(p)
    ims[0].save(chemin, save_all=True, append_images=ims[1:], duration=durees, loop=0, disposal=2, transparency=TRANSPARENT, optimize=False)


def ecrire_webp(chemin, images, durees):
    """Écrit le WebP animé en couleurs pleines : images RGBA, durées gardées, en boucle, qualité WEBP_QUALITE, alpha sans perte."""
    ims = [Image.fromarray(a, 'RGBA') for a in images]
    ims[0].save(chemin, 'WEBP', save_all=True, append_images=ims[1:], duration=durees, loop=0, quality=WEBP_QUALITE, alpha_quality=100)


def lire_cases(dossier, images):
    """Les cases en couleurs pleines de decouper-planche.py (dossier/01.png …), si elles vont avec les images de brut.gif (même nombre,
    même taille) ; sinon None."""
    fs = sorted(dossier.glob('[0-9][0-9].png')) if dossier and dossier.is_dir() else []
    cases = [np.asarray(Image.open(f).convert('RGBA')).copy() for f in fs]
    return cases if len(cases) == len(images) and all(c.shape == a.shape for c, a in zip(cases, images)) else None


def poser(O, out, ms, job, recale=False, fenetre=False, cases=None):
    """Pose brut.gif de out sur l'original O (RGBA) : écrit element.gif, vérifie ses couleurs à la relecture, écrit job.json (job : ce
    que la pose n'établit pas, prompt, jetons, images, durée, original, sans_fantome) ; rend le job complet. cases : le dossier des
    cases en couleurs pleines (decouper-planche.py) ; element.webp en sort par la même pose (Voky, 2026-12-12 : les 256 couleurs du GIF
    font des taches sur les dégradés)."""
    images, durees = lire_gif(out / 'brut.gif', ms)
    taille_api = [images[0].shape[1], images[0].shape[0]]; pleines = lire_cases(cases, images)
    (out / 'element.webp').unlink(missing_ok=True)                # celui d'une pose d'avant ne correspond plus
    if recale:
        images, decalages = recaler(images)
        if pleines: pleines = [decaler(c, dx, dy) for c, (dx, dy) in zip(pleines, decalages)]
    indices, palettes, original, pose, meme_pose = poser_fenetre(images, O) if fenetre else aligner(images, O)
    if recale: pose['recale'] = decalages
    ecrire_gif(out / 'element.gif', indices, palettes, durees)
    if pleines: ecrire_webp(out / 'element.webp', [meme_pose(c) for c in pleines], durees)
    Image.fromarray(original, 'RGBA').save(out / 'original.png')   # l'original servi en mouvement réduit : même cadre que le GIF
    relues, _ = lire_gif(out / 'element.gif', ms)
    if not fenetre and not couleurs(relues) <= couleurs(images): raise SystemExit('element.gif : couleurs changées à la relecture')
    hg, lg = relues[0].shape[:2]; original = job.pop('original')
    job = dict(taille=[lg, hg], images=job['images'], ms=job['ms'], contour=commun.contour_gif(out / 'element.gif'), usage=job['usage'],
               prompt=job['prompt'], sans_fantome=job['sans_fantome'], fenetre=fenetre,
               aligne_sur_l_original=dict(taille_api=taille_api, contour_api=commun.contour_gif(out / 'brut.gif'),
                                          original=original, **pose))
    (out / 'job.json').write_text(json.dumps(job, indent=1, ensure_ascii=False) + '\n')
    return job


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument('element'); ap.add_argument('sortie')
    ap.add_argument('--l', type=int); ap.add_argument('--h', type=int); ap.add_argument('--images', type=int, default=9)
    ap.add_argument('--ms', type=int, default=160); ap.add_argument('--details', default='')
    ap.add_argument('--fenetre', action='store_true', help='illustration entière d\'une case, ciel peint compris (forme a) : fond opaque gardé, chaque image recoupée au contour de l\'original')
    ap.add_argument('--sans-fantome', action='store_true', help='élément sans personnage : le prompt commun n\'en fait ajouter aucun')
    ap.add_argument('--effort', default=EFFORT_GIF, choices=('low', 'medium', 'high', 'xhigh', 'max'), help='effort de l\'API (quality), EFFORT_GIF (high) par défaut ; les cinq pour comparer un même GIF (Voky, 2026-12-08)')
    ap.add_argument('--personnages', default='', help='personnages qui ne sont pas des fantômes : leur description remplace la phrase des fantômes')
    ap.add_argument('--recaler', action='store_true', help='chaque image recalée sur le socle de la première (l\'API décale ses colonnes) ; '
                    '--reposer le refait si le job le porte')
    ap.add_argument('--reposer', action='store_true', help='refait element.gif et job.json depuis brut.gif et job.json de <sortie/>, sans l\'API ; repart de brut.gif : un fonçage fait '
                    'après coup est perdu, relancer fantomes.py --foncer après la repose')
    a = ap.parse_args(); out = pathlib.Path(a.sortie)
    O = np.asarray(Image.open(a.element).convert('RGBA')); nom = pathlib.Path(a.element).name
    if a.reposer:
        if not (out / 'brut.gif').exists() or not (out / 'job.json').exists(): ap.error(f'--reposer : {out}/brut.gif et {out}/job.json requis')
        ancien = json.loads((out / 'job.json').read_text())
        if ancien['aligne_sur_l_original']['original'] != nom:
            ap.error(f"--reposer : le GIF a été posé sur {ancien['aligne_sur_l_original']['original']}, pas sur {nom}")
        job = poser(O, out, ancien['ms'], dict({k: ancien[k] for k in ('images', 'ms', 'usage', 'prompt', 'sans_fantome')}, original=nom),
                    recale=a.recaler or 'recale' in ancien['aligne_sur_l_original'], fenetre=a.fenetre or ancien.get('fenetre', False),
                    cases=out / 'cases')
        webp = ('element.webp en couleurs pleines' if (out / 'element.webp').exists()
                else 'pas de element.webp : cases/ absent ou autre que brut.gif, relancer decouper-planche.py')
        print(f"element.gif reposé ({job['taille'][0]} × {job['taille'][1]}, sans appel à l'API) ; contour {job['contour']} ; {webp}"); return
    out.mkdir(parents=True, exist_ok=True); l, h = a.l or O.shape[1], a.h or O.shape[0]
    L, H = commun.taille_gif(l, h, a.images)
    Image.fromarray(envoi(O), 'RGBA').save(out / 'envoi.png'); P = prompt(a.details, a.sans_fantome, a.fenetre, a.personnages)
    champs = dict(model='gpt-image-2.6-sunburst', prompt=P, size=f'{L}x{H}', quality=a.effort, complexity=commun.COMPLEXITE, n='1',
                  output_format='gif', frame_count=str(a.images), frame_duration_ms=str(a.ms), background='transparent')
    # le vérificateur refuse un GIF par OpenAI : les GIF passent par Nano Banana 3 (Voky, 2026-12-10 ; generer-nb3.py) ; --reposer reste permis
    r = commun.appel_images('edits', champs, [('image[]', str(out / 'envoi.png'))], verification=dict(genre='gif', destination=(l, h)))
    (out / 'brut.gif').write_bytes(base64.b64decode(r['data'][0]['b64_json']))
    (out / 'element.gif').unlink(missing_ok=True)                 # celui d'un passage d'avant ne correspond plus à ce brut.gif
    brut = dict(images=a.images, ms=a.ms, usage=r.get('usage'), prompt=P, sans_fantome=a.sans_fantome,
                aligne_sur_l_original=dict(original=nom, pose='aucune : brut.gif seul, --reposer le pose'))
    (out / 'job.json').write_text(json.dumps(brut, indent=1, ensure_ascii=False) + '\n')   # avant tout refus de la pose : jetons gardés
    job = poser(O, out, a.ms, dict(images=a.images, ms=a.ms, usage=r.get('usage'), prompt=P, sans_fantome=a.sans_fantome, original=nom),
                recale=a.recaler, fenetre=a.fenetre)
    n = len(lire_gif(out / 'brut.gif', a.ms)[0])
    print(f"element.gif écrit ({job['taille'][0]} × {job['taille'][1]}, {'étiré sur' if job['aligne_sur_l_original']['etire'] else 'centré dans'} "
          f"le contour de {nom} ; API {L} × {H}, {n} images de {a.ms} ms) ; contour {job['contour']} ; jetons {json.dumps(r.get('usage'))[:120]}")


if __name__ == '__main__':
    main()
