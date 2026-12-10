"""Détoure une scène peinte dans une page par calcul, en pixels de la page, sans rien redessiner (option « 4a » du maître,
Recrutez 2026-11-27 : decouper.py, fait pour le décor, retirait le nuage où s'assoit un fantôme, comptait un fauteuil bleu pour du
ciel et perçait une chaise claire). Trois fonds (aplat : voir plus bas) :
- verre : la scène est posée sur un panneau lisse (carte de profil, panneau d'une page de profil). Le verre est estimé lisse
  (par rangée hors de --boite, une pente en largeur, et le liseré clair du bord du panneau : voir verre()) ; la scène est ce qui s'en écarte, nuage
  compris ; une ombre douce entre en alpha partiel (voulu : elle se pose sur le verre CSS du montage).
- ciel : la scène est posée sur le ciel et les nuages de la page (scène d'un écran 1). Le fond est le ciel turquoise clair, le
  nuage clair (commun.nuage) et la lueur blanche ou crème ; la scène est le reste, un fond enfermé de moins de --trou px compris
  (partie claire d'un objet), les encoches du bord refermées (--fermer : reflet clair en haut d'un fauteuil bleu) ; un nuage de
  devant reste au fond.
La scène est ce qui s'écarte du fond DANS --boite (le fond s'estime sur --verre, le panneau entier) ; --exclure retire une boîte
(texte du panneau entré dans --boite). Puis les morceaux de moins de --min px partent (bruit), une ombre ne reste qu'à --ombre px
de la scène au plus, les trous enfermés se ferment (reflet d'œil, cœur blanc d'une bulle, intérieur clair d'un tableau ; le verre
d'un jour entre un bras et le corps est celui du montage), et le
bord se démêle de son fond (F = (P − (1 − a)·B) / a, B : le verre estimé, ou le fond le plus proche).
Une image coupée par sa boîte ou par une exclusion (son élément continue au-delà : commun.bords_coupes, sur ce que BiRefNet voit
de la boîte élargie de commun.ELARGIR px, hors du verre estimé : commun.element_vu) sort en code 1, « image <nom> coupée : exclusion 1, bas », sans rien
écrire que ses planches (<nom>-coupe-<côté>.png, une par côté signalé, permis compris : commun.planche_coupe) : la boîte s'élargit ou
l'exclusion contourne le personnage (mascotte de l'arrivée du Product Engineer tranchée 32 px sous le haut
de sa tête par la boîte du panneau, --exclure 65,3045,1850,3402, 2026-11-28). --coupe-permise <nom>:<côté>=<raison> (nom : celui de la
sortie sans .png) garde une coupe voulue (deux voisins qui se touchent, chacun image à part ; un cadre droit), jamais un personnage tranché.
Usage : detourer-scene.py <page.png> <sortie.png> --boite x0,y0,x1,y1 [--exclure x0,y0,x1,y1 …] [--fond verre|ciel]
        [--verre x0,y0,x1,y1] [--arrondi R] [--lisere 16] [--fermer 12] [--seuils 10,40] [--min 150] [--ombre 24] [--trou 400] [--birefnet] [--controle <png>]
        [--coupe-permise nom:côté=raison …] [--plein x0,y0,x1,y1[,r] …] [--plein-ovale x0,y0,x1,y1 …] [--plein-poly x1,y1,x2,y2,x3,y3 …] [--devant <image.png> …]
        [--disque [N]] [--nuage] [--jours] [--remplir x,y[,r] …] [--retirer ciel|blanc|nuage|verre|fil|miettes:x0,y0,x1,y1[,seuil…] | morceau:x,y …]
  Gestes des pages (2026-11-29), après le détourage, dans la boîte et hors des exclusions : --plein, la partie claire d'un objet non
  enfermée (grille, fenêtre, tableau ; ovale : bulle) rendue opaque ; --devant, la silhouette d'une image à part posée par-dessus
  retirée ; --remplir, le clair d'un tenant avec un point (bulle à lobes) ; --disque, une icône ronde recoupée à sa pastille ; --nuage (fond verre), le nuage pastel d'un tenant avec la scène y entre ; --retirer, le fond collé dans une zone (commun.retrait ; ciel, blanc et nuage comptent les jours vidés par --jours comme fond ;
  nuage : le nuage teinté qui borde le fond et son bord pâle, sans le liseré blanc de l'objet ; verre : le verre lisse, à moins du
  seuil du fond estimé, que BiRefNet joint), dans l'ordre, sans reprendre ce que --plein et --remplir ont rendu opaque ; le contrôle de coupe ôte de ce qu'il voit
  autour de la boîte ce qu'ôtent --devant et les retraits de couleur.
  --fond aplat : icône sur une pastille unie, le fond est la médiane du pourtour de --boite. --fond carte : scène sur le nuage pastel
  d'une carte de l'accueil (voir carte()). Le bord du --verre que l'élément traverse est un bord de coupe (« verre, bas »). --jours (fond ciel) : le ciel enfermé dans la
  silhouette finale (entre les cordes d'un parachute dont BiRefNet rend la voile couleur de nuage) reste transparent (--jours x0,y0,x1,y1 :
  seuls les morceaux d'un tenant avec la zone, la lentille d'une loupe gardée) ; pas par défaut :
  un reflet bleuté sur une tête, un hublot ont la teinte du ciel, et la couleur du pourtour (commun.parties_claires) prenait le blanc
  d'un tampon de QA pour du fond.
  --birefnet : union avec le masque de BiRefNet sur --boite, trois recadrages (il voit un nuage blanc sur un verre presque blanc ; le calcul voit les
  traits, les ombres et ce que BiRefNet rate : table, fauteuils).
  --boite : la scène entière, rien d'autre ; --verre : le panneau entier, où s'estime le verre (requis en fond verre) ; --arrondi :
  le rayon de ses coins (le ciel hors d'un coin arrondi s'écartait du verre et entrait dans la scène).
Sorties : le PNG détouré (RGBA rogné à l'alpha > 0,04, plus commun.MARGE_FICHIER px transparents à chaque bord, sauf au bord de la
page : un bord opaque au ras du fichier se lisait comme une coupe) ; sur la sortie standard une ligne JSON {x, y, l, h} (la place du
fichier dans la page) ; --controle : la scène sur orange, la page au même endroit, l'alpha en gris.
Lancer : uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python ~/.claude/skills/decor-en-calques/scripts/detourer-scene.py …"""
import argparse, glob, json, os, pathlib, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # le commun.py de son dossier, même sous python -I
import commun

ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('sortie')
ap.add_argument('--boite', required=True); ap.add_argument('--exclure', action='append', default=[])
SEUILS = {'verre': '10,40', 'aplat': '15,70', 'carte': '8,30'}   # écart au fond, alpha 0 puis 1 ; aplat : à 25, l'ombre bleu foncé d'un
                                                                  # calendrier sortait tranchée (cadre-1 du Product Engineer)
ap.add_argument('--fond', choices=('verre', 'ciel', 'aplat', 'carte'), default='verre'); ap.add_argument('--verre')
ap.add_argument('--seuils', help='écart au fond, alpha 0 puis 1 (défaut : ' + ', '.join(f'{v} en {k}' for k, v in SEUILS.items()) + ')')
ap.add_argument('--min', type=int, default=150)
ap.add_argument('--ombre', type=int, default=24); ap.add_argument('--trou', type=int, default=400); ap.add_argument('--controle')
ap.add_argument('--fermer', type=int, default=12, help='fond ciel : encoches de moins de 2 × N px refermées au bord de la scène')
ap.add_argument('--lisere', type=int, default=16, help='px du bord du panneau où seul le cœur (alpha >= 0,5) reste : le liseré clair du verre n\'est pas la scène')
ap.add_argument('--arrondi', type=int, default=0, help='rayon des coins du panneau --verre (la scène n\'en sort pas)')
ap.add_argument('--birefnet', action='store_true', help='union avec le masque de BiRefNet sur --boite (nuage pastel sur verre pastel)')
ap.add_argument('--coupe-permise', action='append', default=[], help='nom:côté=raison : coupe gardée (nom de la sortie sans .png)')
ap.add_argument('--plein', action='append', default=[], help='x0,y0,x1,y1[,r] : partie claire non enfermée rendue opaque (pixels de la page)')
ap.add_argument('--plein-ovale', action='append', default=[], help='x0,y0,x1,y1 : idem, l\'ellipse inscrite (bulle au contour ouvert)')
ap.add_argument('--plein-poly', action='append', default=[], help='x1,y1,x2,y2,x3,y3[,…] : idem, le polygone (queue triangulaire d\'une bulle)')
ap.add_argument('--retirer', action='append', default=[], metavar='SORTE:ZONE',
                help='ciel|blanc|nuage|verre|fil|miettes:x0,y0,x1,y1[,seuil…] ou morceau:x,y : fond collé ôté dans une zone, dans l\'ordre donné')
ap.add_argument('--devant', action='append', default=[], help='<image.png> (place dans <image>.json) posée par-dessus : sa silhouette sort')
ap.add_argument('--jours', action='append', nargs='?', const='', default=[], metavar='x0,y0,x1,y1',
                help='fond ciel : le ciel enfermé dans la silhouette (entre des cordes) reste transparent ; avec une zone, seul celui d\'un '
                     'tenant avec elle (une poche entre une loupe et un panneau, la lentille gardée)')
ap.add_argument('--nuage', action='store_true', help='fond verre : le nuage pastel relié à la scène en fait partie (le calcul le voit à moitié)')
ap.add_argument('--remplir', action='append', default=[], help='x,y[,r] : le clair d\'un tenant avec ce point, fermé de r px (3), opaque (bulle à lobes)')
ap.add_argument('--disque', nargs='?', type=int, const=3, help='icône ronde : recoupée au disque de sa pastille saturée, plus N px (3)')
a = ap.parse_args(); nom = pathlib.Path(a.sortie).stem
if a.fond in ('verre', 'carte') and not a.verre: ap.error(f'--fond {a.fond} : --verre x0,y0,x1,y1 (le panneau entier) est requis, le fond s\'estime hors de --boite')
try: permises = commun.coupes_permises(a.coupe_permise, [nom]).get(nom, {})
except ValueError as e: ap.error(str(e))
boite = lambda s: tuple(int(v) for v in s.split(','))
for zj in a.jours:
    if zj and (len(zj.split(',')) != 4 or not all(v.strip().lstrip('-').isdigit() for v in zj.split(','))): ap.error(f'--jours {zj!r} : x0,y0,x1,y1')
P = Image.open(a.page).convert('RGB'); p = np.asarray(P).astype(float); H, W = p.shape[:2]
bx0, by0, bx1, by1 = boite(a.boite); vx0, vy0, vx1, vy1 = boite(a.verre) if a.verre else (bx0, by0, bx1, by1)
t0, t1 = (float(v) for v in (a.seuils or SEUILS.get(a.fond, '10,40')).split(','))
try: retraits = [commun.retrait(r) for r in a.retirer]
except ValueError as e: ap.error(str(e))
if a.fond == 'ciel' and any(r_[0] == 'verre' for r_ in retraits): ap.error('--retirer verre : fond verre, aplat ou carte (le verre estimé)')
exclu = np.zeros((H, W), bool)
for b in a.exclure: ex0, ey0, ex1, ey1 = boite(b); exclu[max(0, ey0):ey1, max(0, ex0):ex1] = True
from PIL import ImageDraw
Z = Image.new('L', (W, H), 0); ImageDraw.Draw(Z).rounded_rectangle((vx0, vy0, vx1 - 1, vy1 - 1), radius=a.arrondi, fill=255)
zone = np.asarray(Z) > 0                                  # le panneau, coins arrondis : le ciel hors d'un coin n'est pas la scène
hsv = np.asarray(P.convert('HSV')).astype(float) / 255
gris = p.mean(-1); grad = np.hypot(nd.sobel(gris, 0), nd.sobel(gris, 1)) / 8   # lisse : verre(), carte()


def verre():
    """Le verre lisse sur --verre, hors de --boite (là vit la scène) : par rangée, la médiane des pixels clairs, peu saturés et
    lisses (hors textes), lissée en hauteur (le verre d'une carte va du rose en haut au lavande en bas : un polynôme de degré 2
    prenait le nuage du bas pour du verre) ; puis une pente en largeur, ajustée sur les mêmes pixels, trois passes en rejetant ce
    qui s'écarte de plus de 12. Un nuage pastel sur un verre pastel s'en écarte de 30 à 70."""
    hors_scene = np.ones((H, W), bool); hors_scene[by0:by1, bx0:bx1] = False
    cand = zone & hors_scene & ~nd.binary_dilation(exclu, iterations=6) & (hsv[..., 2] > 0.7) & (hsv[..., 1] < 0.4) & (grad < 3)
    xc = (vx0 + vx1) / 2; B = np.zeros_like(p); garde = cand.copy()
    for _ in range(3):
        rang = np.full((H, 3), np.nan)
        for y in range(vy0, vy1):
            m = garde[y]
            if m.sum() >= 12: rang[y] = np.median(p[y][m], 0)
        ok = ~np.isnan(rang[:, 0]); ys = np.arange(H)
        for c in range(3): rang[:, c] = np.interp(ys, ys[ok], rang[ok, c])
        rang = nd.gaussian_filter1d(rang, 6, axis=0)
        res = p - rang[:, None, :]; xx = np.broadcast_to(np.arange(W)[None, :], (H, W)) - xc
        A = np.stack([np.ones(int(garde.sum())), xx[garde]], 1); coef = np.linalg.lstsq(A, res[garde], rcond=None)[0]
        B[zone] = rang[np.nonzero(zone)[0]] + coef[0] + np.outer(xx[zone], coef[1])
        dist = nd.distance_transform_edt(zone)                    # le liseré du panneau : plus clair près du bord, partout autour
        r = (p - B); bande = garde & (dist < 40); liseré = np.zeros((40, 3))
        for k in range(40):
            mk = bande & (dist >= k) & (dist < k + 1)
            if mk.sum() >= 20: liseré[k] = np.median(r[mk], 0)
        liseré = nd.gaussian_filter1d(liseré, 1.5, axis=0); dk = np.clip(dist, 0, 39).astype(int)
        B[zone & (dist < 40)] += liseré[dk[zone & (dist < 40)]]
        garde = cand & (np.abs(p - B).max(-1) < 12)
    print(f'verre : {int(garde.sum())} px pour l\'ajustement, écart résiduel médian {np.median(np.abs(p - B).max(-1)[garde]):.1f}', file=sys.stderr)
    return B


NUAGE_VERRE = 6     # écart au verre estimé (max RGB) d'un nuage relié (--nuage) : le verre lisse reste sous 4 (écart résiduel médian)
blanc = (hsv[..., 1] < 0.15) & (hsv[..., 2] > 0.9)        # lueur blanche ou crème autour d'un objet (traits jaunes) : du fond
fond_ciel = commun.ciel_clair(hsv) | commun.nuage(hsv) | blanc   # le fond d'une scène posée sur le ciel


def carte():
    """Fond « nuage de carte » (cartes de l'accueil) : la palette du nuage pastel de la carte, relevée dans --verre hors de --boite
    (pixels lisses et clairs : ni texte ni étiquette), en cases de 4 niveaux RGB ; l'écart d'un pixel au fond est sa distance à la case
    occupée la plus proche, B sa couleur. Le nuage est peint en bosses (clair au centre, ombré au bord) : le verre, lisse par rangée,
    s'en écartait de 10 à 40 et le prenait pour la scène (2026-11-29)."""
    hors = zone & ~dans & ~nd.binary_dilation(exclu, iterations=6) & (hsv[..., 2] > 0.6) & (hsv[..., 1] < 0.5) & (grad < 6)
    h_ = hsv[..., 0] * 360; teinte = hors & (hsv[..., 1] > 0.05)  # la teinte du nuage : le mode, à 25° près ; ni le ciel ni un arbre voisin
    if teinte.any():                                               # pris dans le rectangle --verre, ni l'étiquette ou le bouton saturés
        mode = np.argmax(np.histogram(h_[teinte], bins=72, range=(0, 360))[0]) * 5 + 2.5
        hors &= (np.abs((h_ - mode + 180) % 360 - 180) <= 25) | (hsv[..., 1] <= 0.05)
    q = (p // 4).astype(int); occ = np.zeros((64, 64, 64), int); np.add.at(occ, (q[hors, 0], q[hors, 1], q[hors, 2]), 1)
    d, idx = nd.distance_transform_edt(occ < 3, return_indices=True)
    ecart = d[q[..., 0], q[..., 1], q[..., 2]] * 4; Bc = np.stack([idx[c][q[..., 0], q[..., 1], q[..., 2]] * 4 + 2 for c in range(3)], -1)
    ecart[fond_ciel] = 0; Bc[fond_ciel] = p[fond_ciel]      # le ciel et les nuages autour de la carte (coins du rectangle) : du fond aussi
    print(f'carte : {int(hors.sum())} px, {int((occ >= 3).sum())} cases de palette', file=sys.stderr)
    return ecart, Bc.astype(float)


def calcul(zone_):
    """L'alpha du calcul seul (sans BiRefNet), nul hors de zone_ : dans le panneau, l'écart au verre, à l'aplat ou à la carte ; hors du
    panneau (zone_ élargie du contrôle de coupe) et en fond ciel, ce qui n'est ni ciel clair, ni nuage, ni blanc."""
    if a.fond == 'ciel':
        sujet = ~fond_ciel & zone_
        if a.fermer:                                          # reflet clair au bord d'un objet (haut d'un fauteuil bleu) : encoche refermée
            dq = np.hypot(*np.mgrid[-a.fermer:a.fermer + 1, -a.fermer:a.fermer + 1]) <= a.fermer
            sujet |= nd.binary_closing(np.pad(sujet, a.fermer), structure=dq)[a.fermer:-a.fermer, a.fermer:-a.fermer] & zone_
        lab, n = nd.label(fond_ciel & zone_)                  # un fond enfermé et petit est une partie claire d'un objet
        if n:
            aires = nd.sum(np.ones((H, W)), lab, range(1, n + 1)); bord_z = zone_ & ~nd.binary_erosion(zone_)
            petit = np.zeros(n + 1, bool); petit[1:] = aires <= a.trou; petit[np.unique(lab[bord_z & (lab > 0)])] = False; petit[0] = False
            sujet |= petit[lab]
        return np.where(zone_, nd.gaussian_filter(sujet.astype(float), 0.7), 0.0), sujet
    al = np.where(zone, np.clip((ecart_fond - t0) / (t1 - t0), 0, 1), 0.0)
    dehors = zone_ & ~zone
    if dehors.any(): al = np.where(dehors, nd.gaussian_filter((~fond_ciel).astype(float), 0.7), al)
    return np.where(zone_, al, 0.0), None


def birefnet(alpha_, b_, peindre):
    """Union avec BiRefNet sur la boîte b_, trois recadrages (selon le cadre, il voit ou non un nuage pâle : Marketing, 2026-11-27) ;
    peindre : exclusions peintes en fond avant (l'image), ou non (le contrôle de coupe, qui doit voir ce qu'elles avalent)."""
    x0_, y0_, x1_, y1_ = b_
    for m_ in (0, 30, 60):
        cx0, cy0, cx1, cy1 = max(0, x0_ - m_), max(0, y0_ - m_), min(W, x1_ + m_), min(H, y1_ + m_)
        c = p[cy0:cy1, cx0:cx1].copy()
        if peindre: e = exclu[cy0:cy1, cx0:cx1]; c[e] = B[cy0:cy1, cx0:cx1][e]
        m = np.asarray(remove(Image.fromarray(c.round().astype(np.uint8)), session=session, only_mask=True)) / 255
        alpha_[cy0:cy1, cx0:cx1] = np.maximum(alpha_[cy0:cy1, cx0:cx1], m)
    return alpha_


def nuage_relie(alpha_, garde_):
    """--nuage : le nuage pastel (commun.nuage ; dans le panneau, à NUAGE_VERRE au moins du verre) d'un tenant avec le cœur de la scène,
    ses plis compris, y entre, opaque sauf son bord ; un nuage lavande sur un verre rose s'en écarte de 10 à 25, BiRefNet ne le voit pas
    (carte Product Manager de Recrutez, 2026-11-29)."""
    nu = commun.nuage(hsv) & ((ecart_fond >= NUAGE_VERRE) | ~zone) & garde_
    ln, nn = nd.label(nu)
    if not nn: return alpha_
    relie = np.isin(ln, np.unique(ln[nd.binary_dilation(alpha_ >= 0.5, iterations=2) & (ln > 0)])); relie[ln == 0] = False
    relie = nd.binary_fill_holes(nd.binary_closing(relie, iterations=2)) & garde_
    alpha_ = np.where(relie, np.maximum(alpha_, nd.gaussian_filter(relie.astype(float), 0.7)), alpha_)
    alpha_[relie & nd.binary_erosion(relie | (alpha_ >= 0.5))] = 1
    return alpha_


jours = np.zeros((H, W), bool)                            # le fond vu à travers un objet (fond ciel, --jours) : reste transparent
vides = np.zeros((H, W), bool)                            # les jours vidés : du fond pour --retirer ciel|blanc (commun.a_retirer)
dans = np.zeros((H, W), bool); dans[by0:by1, bx0:bx1] = True
if a.fond == 'verre': B = verre(); ecart_fond = np.abs(p - B).max(-1)
elif a.fond == 'aplat':                                   # icône sur un aplat uni (pastille saturée) : le fond est la médiane du pourtour
    bord_b = np.concatenate([p[by0, bx0:bx1], p[by1 - 1, bx0:bx1], p[by0:by1, bx0], p[by0:by1, bx1 - 1]])
    B = np.broadcast_to(np.median(bord_b, 0), p.shape).copy(); ecart_fond = np.abs(p - B).max(-1)
elif a.fond == 'carte': ecart_fond, B = carte()
else: ecart_fond = np.zeros((H, W))
alpha, sujet = calcul(zone)
if a.fond == 'ciel':
    loin = fond_ciel & ~sujet; iy, ix = nd.distance_transform_edt(~loin, return_distances=False, return_indices=True); B = p[iy, ix]
    if a.jours: jours = commun.ciel_clair(hsv)            # la teinte du ciel : voir « jours » plus bas
lisse = zone & (ecart_fond <= t0) if a.fond != 'ciel' else np.zeros((H, W), bool)   # verre, aplat ou carte estimé (contrôle de coupe)
import carte; from rembg import remove        # BiRefNet : --birefnet, et le contrôle de coupe
session = carte.session('birefnet-general-lite')   # sur la carte graphique si elle est là (carte.py)
if a.birefnet: alpha = birefnet(alpha, (bx0, by0, bx1, by1), peindre=True)   # ce que BiRefNet voit (un nuage blanc sur un verre presque
                                             # blanc), plus ce qui s'écarte du fond (traits, ombres, fauteuil qu'il ne voit pas)
alpha[exclu | ~dans] = 0                                          # la scène est dans --boite : un texte du panneau reste dehors
coeur = alpha >= 0.5; lab, n = nd.label(coeur)
if n:
    aires = nd.sum(coeur, lab, range(1, n + 1)); garder = np.zeros(n + 1, bool); garder[1:] = aires >= a.min; coeur &= garder[lab]
alpha[nd.distance_transform_edt(~coeur) > a.ombre] = 0           # une ombre ou un reflet loin de la scène n'en est pas
if a.fond == 'verre': alpha[(nd.distance_transform_edt(zone) < a.lisere) & (alpha < 0.5)] = 0   # liseré du panneau : seul le cœur y reste
alpha[~zone] = 0
if a.nuage and a.fond != 'ciel': alpha = nuage_relie(alpha, zone & dans & ~exclu)
plein = alpha >= 0.5; trous = nd.binary_fill_holes(plein) & ~plein   # trous dans le cœur : tout trou enfermé est une partie claire d'un
if trous.any():                          # objet (cœur d'une bulle, reflet d'œil, intérieur d'un tableau) ; un jour entre un bras et le corps
    alpha[trous] = 1                     # prend la couleur du verre, celle du montage ; l'anneau mi-transparent autour suit le trou (cadre-1
    alpha[nd.binary_dilation(trous, iterations=2) & plein] = 1   # du Product Engineer : 361 px restaient entre 0,5 et 0,95)
if jours.any():                          # --jours : le ciel vu à travers l'objet (entre les cordes d'un parachute) : un morceau de teinte du
    M_ = alpha >= 0.5; lj, nj = nd.label(jours & M_)   # ciel enfermé dans la silhouette finale (après BiRefNet, qui rend la voile couleur
    if nj:                               # de nuage, Recrutez 2026-11-29) reste transparent. Pas par défaut : un reflet bleuté sur la tête d'un
                                         # fantôme (203, 210, 239) et le hublot d'une fusée (156, 243, 249) ont la teinte du ciel (signes de QA)
        dehors = nd.binary_dilation(~nd.binary_fill_holes(M_), iterations=2)
        touche = np.unique(lj[dehors & (lj > 0)]); aires = nd.sum(np.ones((H, W)), lj, range(1, nj + 1))
        garde_ = np.ones(nj + 1, bool); garde_[0] = False; garde_[touche] = False; garde_[1:][aires < 20] = False
        if '' not in a.jours:            # --jours x0,y0,x1,y1 : seuls les morceaux d'un tenant avec une zone (la lentille d'une loupe, de
            Zj = np.zeros((H, W), bool)  # teinte ciel, reste : comparatif-fantome du Product Engineer, 2026-11-29)
            for zj in a.jours: z_ = boite(zj); Zj[max(0, z_[1]):z_[3], max(0, z_[0]):z_[2]] = True
            dans_z = np.zeros(nj + 1, bool); dans_z[np.unique(lj[Zj & (lj > 0)])] = True; garde_ &= dans_z
        alpha[garde_[lj]] = 0; vides = garde_[lj]
# gestes des pages (2026-11-29) : partie claire ouverte, image posée devant, icône ronde, fond collé ; dans la boîte et le panneau, hors des
# exclusions
declares = np.zeros((H, W), bool)                         # --plein, --remplir : des parties de l'objet qu'aucun retrait ne reprend
for pl in a.plein + a.plein_ovale:
    v_ = boite(pl); M_ = Image.new('L', (W, H), 0); d_ = ImageDraw.Draw(M_)
    if pl in a.plein_ovale: d_.ellipse((v_[0], v_[1], v_[2] - 1, v_[3] - 1), fill=255)
    else: d_.rounded_rectangle((v_[0], v_[1], v_[2] - 1, v_[3] - 1), radius=v_[4] if len(v_) > 4 else 0, fill=255)
    M_ = (np.asarray(M_) > 0) & dans & zone & ~exclu; alpha[M_] = 1; declares |= M_
for pl in a.plein_poly:                  # une queue de bulle en triangle : quatre --plein en escalier se lisaient en marches (TPO, 2026-11-29)
    try: pts = [int(float(v)) for v in pl.split(',')]
    except ValueError: ap.error(f'--plein-poly {pl!r} : nombres séparés par des virgules')
    if len(pts) < 6 or len(pts) % 2: ap.error(f'--plein-poly {pl!r} : au moins trois points x,y')
    M_ = Image.new('L', (W, H), 0); ImageDraw.Draw(M_).polygon(list(zip(pts[::2], pts[1::2])), fill=255)
    M_ = (np.asarray(M_) > 0) & dans & zone & ~exclu; alpha[M_] = 1; declares |= M_
for rp in a.remplir:
    try: M_ = commun.remplissage(rp, p, dans & zone & ~exclu)
    except ValueError as e: ap.error(str(e))
    alpha[M_] = 1; declares |= M_
silhouettes = [commun.silhouette_posee(f_, H, W) for f_ in a.devant]
for s_ in silhouettes: alpha[s_] = 0
if a.disque is not None: alpha[~commun.disque_de_pastille(p, alpha, a.disque)] = 0
coupes_retrait, retires, objets = [], {}, {}
for k_, r_ in enumerate(retraits, 1):
    R_ = commun.a_retirer(r_, p, hsv, alpha, vides, ecart_fond) & ~declares
    if r_[0] in ('ciel', 'blanc'):                # un objet entier de la couleur (partie blanche au bord d'un jour) : code 1, pas de silence ;
                                                  # verre prend le fond estimé lui-même, nuage garde l'objet qu'il ne borde pas (CONTACT_NUAGE)
        O_ = commun.objets_du_retrait(R_, alpha, vides)
        if O_.any(): coupes_retrait.append(f'retrait {k_}, objet'); objets[f'retrait {k_}'] = O_
    alpha[R_] = 0; retires[f'retrait {k_}'] = R_
    coupes_retrait += [f'retrait {k_}, {c}' for c in commun.coupes_de_retrait(r_, R_, hsv, alpha, ecart=ecart_fond)]
bord = (alpha > 0.05) & (alpha < 0.95); F = p.copy()
F[bord] = np.clip((p[bord] - (1 - alpha[bord])[:, None] * B[bord]) / alpha[bord][:, None], 0, 255)
ys, xs = np.nonzero(alpha > 0.04)
for vieille in pathlib.Path(a.sortie).parent.glob(f'{glob.escape(nom)}-coupe-*.png'): vieille.unlink()   # celles d'un passage d'avant, même sans rien de détouré
if not len(ys): sys.exit('rien de détouré')
# contrôle de coupe, avant toute écriture : l'élément est l'image dans la boîte et le panneau moins les exclusions, et ailleurs ce que
# l'image garderait si la boîte et le panneau étaient plus grands de commun.ELARGIR px (même calcul, même BiRefNet, même --nuage ;
# exclusions NON peintes : il y voit la tête qu'elles avalent), plus ce que BiRefNet voit d'un tenant avec elle hors du fond lisse
E = commun.ELARGIR; gx0, gy0, gx1, gy1 = max(0, bx0 - E), max(0, by0 - E), min(W, bx1 + E), min(H, by1 + E)
grand = np.zeros((H, W), bool); grand[gy0:gy1, gx0:gx1] = True
zone_g = zone | grand if a.fond in ('verre', 'carte') else grand
vu_a, _ = calcul(zone_g & grand)
if a.birefnet: vu_a = birefnet(vu_a, (gx0, gy0, gx1, gy1), peindre=False)
if a.nuage and a.fond != 'ciel': vu_a = nuage_relie(vu_a, zone_g & grand)
vu = (vu_a >= 0.5) & grand & ~lisse
vu[gy0:gy1, gx0:gx1] |= (np.asarray(remove(Image.fromarray(p[gy0:gy1, gx0:gx1].round().astype(np.uint8)), session=session, only_mask=True)) > 127) & ~lisse[gy0:gy1, gx0:gx1]
for s_ in silhouettes: vu &= ~s_                   # comme l'image : sans ce qu'ôtent --devant et les retraits de couleur, zone prolongée
for r_ in retraits:                                # au-delà d'un bord de la boîte qu'elle touche (nuage sous le socle de l'exemple de TPO)
    if r_[0] in ('ciel', 'blanc', 'nuage', 'verre'):
        vu &= ~(commun.a_retirer(commun.zone_prolongee(r_, (bx0, by0, bx1, by1), E), p, hsv, vu.astype(float), vides, ecart_fond) & ~declares)
el = commun.element_vu(alpha >= 0.5, vu, dans & zone & ~exclu, np.zeros((H, W), bool))
panneau = (vx0, vy0, vx1, vy1) if a.fond in ('verre', 'carte') and a.verre else None
cotes = commun.bords_coupes(el, (bx0, by0, bx1, by1), [boite(b) for b in a.exclure], verre=panneau) + coupes_retrait
refuses, gardes, vains = commun.trier_coupes(cotes, permises)
# une planche par côté signalé (refusé ou permis), à côté de la sortie : le jugement de l'agent de page (voisin ou vraie coupe)
rects = {'': (bx0, by0, bx1, by1), 'verre': (vx0, vy0, vx1, vy1)}
for k_, b in enumerate(a.exclure, 1): rects[f'exclusion {k_}'] = boite(b)
for k_, r_ in enumerate(retraits, 1): rects[f'retrait {k_}'] = r_[1]
for c in refuses + [c for c, _ in gardes]:
    quoi, _, cote = c.rpartition(', ')
    chemin = pathlib.Path(a.sortie).with_name(f"{nom}-coupe-{c.replace(', ', '-').replace(' ', '-')}.png")
    segs = commun.planche_coupe(p, alpha, el, rects[quoi], cote, chemin, retire=objets[quoi] if cote == 'objet' else retires.get(quoi))
    print(f'planche : {chemin}', file=sys.stderr)
    if c not in refuses: print(f'image {nom} : {c} : {len(segs)} segments coupés, une permission les couvre tous : les regarder un à un', file=sys.stderr)
for c, raison in gardes: print(f'image {nom} : coupe permise, {c} ({raison})', file=sys.stderr)
for c in vains: print(f'image {nom} : coupe permise sans objet, {c} (la permission se retire)', file=sys.stderr)
if refuses:
    print(f"image {nom} coupée : {' ; '.join(refuses)} (la boîte s'élargit ou l'exclusion contourne le personnage ; coupe voulue : "
          f"--coupe-permise {nom}:<côté>=<raison>)"); raise SystemExit(1)
cx0, cy0, cx1, cy1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1                  # le contour (alpha > 0,04)
X0, Y0, X1, Y1 = commun.cadre_marge(cx0, cy0, cx1, cy1, W, H)                        # le fichier : plus MARGE_FICHIER px transparents
rgba = np.zeros((Y1 - Y0, X1 - X0, 4), np.uint8)
rgba[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0] = np.dstack([F[cy0:cy1, cx0:cx1], alpha[cy0:cy1, cx0:cx1] * 255]).round().clip(0, 255).astype(np.uint8)
pathlib.Path(a.sortie).parent.mkdir(parents=True, exist_ok=True); Image.fromarray(rgba, 'RGBA').save(a.sortie)
print(json.dumps(dict(x=int(X0), y=int(Y0), l=int(X1 - X0), h=int(Y1 - Y0))))
if a.controle:
    c = Image.fromarray(rgba, 'RGBA'); o = Image.new('RGBA', c.size, (255, 140, 40, 255)); o.alpha_composite(c)
    g = Image.fromarray((alpha[Y0:Y1, X0:X1] * 255).astype(np.uint8)).convert('RGB')
    C = Image.new('RGB', (c.width * 3 + 16, c.height), 'white')
    C.paste(o.convert('RGB'), (0, 0)); C.paste(P.crop((X0, Y0, X1, Y1)), (c.width + 8, 0)); C.paste(g, (2 * c.width + 16, 0))
    pathlib.Path(a.controle).parent.mkdir(parents=True, exist_ok=True); C.save(a.controle)
