"""Découpe le décor d'une page entière en calques, un par groupe, sans rien redessiner (skill decor-en-calques).
Chaque zone (un groupe, choisi à l'œil sur la page, zones listées de haut en bas) est détourée par BiRefNet ; l'interface y est
peinte en ciel avant. Un pixel disputé par deux zones va à la dernière listée si elle est presque aussi sûre (0,1 près).
Usage : decouper.py <page.png> <sortie/> --zone nom=x0,y0,x1,y1 … [--ui x0,y0,x1,y1 …] [--ui-ovale x0,y0,x1,y1 …] [--ciel #a2e0f5] [--marge 12]
        [--marge-ui N] [--surface x0,y0,x1,y1 …] [--coupe-permise nom:côté=raison …] [--plein-poly nom:x1,y1,x2,y2,x3,y3[,…] …]
        [--retirer-poly nom:x1,y1,… …]
Boîtes d'interface SERRÉES, une par élément (titre, phrase, bouton) : un grand rectangle avale le décor voisin (bâton de guirlande coupé,
2026-11-19). La scène principale de l'écran 1 se donne en ovale (--ui-ovale, l'ellipse inscrite dans la boîte).
Avec --inventaire, la zone d'un élément est sa boîte élargie de 40 px, la même pour le détourage, les signes et l'analyseur, et un calque
ne sort jamais du territoire de son élément : tout pixel va à l'élément le plus proche (inventaire.npz, recopié dans <sortie/> pour
verifier.py).
Sorties : calque-<nom>.png (RGBA rogné, commun.MARGE_FICHIER px transparents à chaque bord sauf celui de la page, pixels de la page, bord démêlé du ciel d'origine : commun.demeler), calques.json (positions), trous.png (masque de remplir-trous.py :
transparent sous chaque groupe élargi de --marge px, sauf le nuage qui passe devant lui, sous chaque boîte d'interface élargie de
--marge-ui px, défaut --marge, et sous chaque surface), surfaces.png (même format : les seules surfaces, opaque partout sans elles).
--surface x0,y0,x1,y1 : une boîte d'interface posée sur une surface lisse (texte d'une carte, champ, pilule), la boîte prenant l'ombre
de ses lettres : interface pour la découpe, trou exact sans marge (12 px mordaient le bord de la carte, son ombre et sa lueur : FAQ,
2026-11-30), repeinte par calcul depuis la carte autour (remplir-trous.py --surfaces surfaces.png), jamais par l'API, qui y peignait du
ciel, des plaques roses ou des marches (Confidentialité, Nous contacter, FAQ). Sans zone (inventaire tout ignoré ou grand) : zéro
calque, calques.json vide, trous.png de l'interface seule ; rembg ne se charge que s'il y a une zone à détourer.
Une image à part (--zone) que sa zone coupe (commun.bords_coupes) : code 1, rien d'écrit ; --coupe-permise la laisse passer, raison écrite.
--plein-poly nom:… : la partie claire ouverte de l'image à part nom (halo blanc entre un personnage et un bouton peint, que le détoureur
laisse) devient opaque en pixels de la page dans le polygone, dans sa zone, hors de l'interface : son bas passe sous le vrai bouton.
--retirer-poly nom:… : ce que le détoureur colle au calque nom dans le polygone (ombre lavande d'un nuage au bout d'une queue) devient transparent.
Lancer : uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python decouper.py …"""
import argparse, json, pathlib, shutil, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import commun
ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('sortie')
ap.add_argument('--zone', action='append', default=[]); ap.add_argument('--inventaire'); ap.add_argument('--ignorer', default='', help='éléments de l\'inventaire à laisser (taches de bord, restes de l\'interface)');
ap.add_argument('--effacer', default='', help='éléments de l\'inventaire éliminés : ni calque ni fixes, repeints avec les trous'); ap.add_argument('--ui', action='append', default=[])
ap.add_argument('--ui-ovale', action='append', default=[]); ap.add_argument('--ciel', default='#a2e0f5'); ap.add_argument('--marge', type=int, default=12)
ap.add_argument('--marge-ui', type=int, help='marge des boîtes d\'interface dans trous.png (défaut : --marge)')
ap.add_argument('--surface', action='append', default=[], help='x0,y0,x1,y1 : boîte posée sur une surface lisse, trou exact, repeinte par calcul')
ap.add_argument('--garder-interface', action='store_true', help='trous sans l\'interface (essai : la page garde ses textes peints)')
ap.add_argument('--coupe-permise', action='append', default=[], help='nom:côté=raison : une image à part (--zone) coupée là passe, avec sa raison')
ap.add_argument('--plein-poly', action='append', default=[], help='nom:x1,y1,x2,y2,x3,y3[,…] : partie claire ouverte de l\'image à part nom rendue opaque (pixels de la page), hors interface')
ap.add_argument('--retirer-poly', action='append', default=[], help='nom:x1,y1,x2,y2,x3,y3[,…] : ce que le détoureur colle au calque nom dans le polygone devient transparent')
a = ap.parse_args(); out = pathlib.Path(a.sortie)   # rien ne s'y écrit avant le refus d'une image coupée (code 1)
boite = lambda s: tuple(int(v) for v in s.split(','))
P = Image.open(a.page).convert('RGB'); H, W = P.height, P.width; p = np.asarray(P)
fixes_inv, propre, etiquettes, numero, effaces = {}, {}, np.zeros((H, W), np.int16), {}, set()
if a.inventaire:                                   # zones tirées de inventaire.py : petits et moyens détourés, grands laissés au fond
    ignores, effaces = set(filter(None, a.ignorer.split(','))), set(filter(None, a.effacer.split(',')))
    for e in [e for e in json.load(open(a.inventaire)) if e['nom'] not in ignores]:   # un élément effacé se détoure comme un calque :
        # il part entier, avec ses parties non saturées reliées à lui, que l'inventaire ne prend pas (roche grise et pied de cascade
        # d'un château, tours roses et blanches : Product Engineer, 2026-11-27)
        if e['taille'] == 'grand' and e['nom'] not in effaces: fixes_inv[e['nom']] = {k: e[k] for k in ('x', 'y', 'l', 'h')}
        else: a.zone.append(f"{e['nom']}={e['zone']}"); propre[e['nom']] = (e['x'] - 40, e['y'] - 40, e['x'] + e['l'] + 40, e['y'] + e['h'] + 40)
    for e in json.load(open(a.inventaire)):        # un élément ignoré (tache de bord, reste d'interface) reste au fond, sans être un oubli
        if e['nom'] in ignores: fixes_inv[e['nom']] = dict({k: e[k] for k in ('x', 'y', 'l', 'h')}, ignore=True)
        if e['nom'] in effaces: fixes_inv[e['nom']] = dict({k: e[k] for k in ('x', 'y', 'l', 'h')}, efface=True)   # éliminé (hors sujet,
        # sans personnage, château) : il part au fond et se repeint avec les trous ; --ignorer le garde au fond tel quel, sans repeint
    npz = pathlib.Path(a.inventaire).with_suffix('.npz')
    if not npz.exists(): ap.error(f'{npz} manque : relancer inventaire.py')
    inv = np.load(npz); etiquettes = inv['etiquettes']; numero = {str(n): k for k, n in enumerate(inv['noms'], 1)}
terr = commun.territoires(etiquettes)
hors = lambda nom: (terr != numero[nom]) if nom in numero else np.zeros((H, W), bool)   # hors du territoire de l'élément
if not a.zone and not a.inventaire: ap.error('aucune zone : --zone ou --inventaire')
if not a.zone: print('aucune zone : tous les éléments sont ignorés ou grands ; trous.png ne porte que l\'interface')   # zéro calque, pas
# une erreur : l'interface reste à repeindre, fixes.json à écrire (Product Engineer et accueil s'arrêtaient avant trous.png, 2026-11-27)
ciel = tuple(int(a.ciel[i:i + 2], 16) for i in (1, 3, 5))
U = Image.new('L', (W, H), 0); du = ImageDraw.Draw(U)
for b in a.ui: du.rectangle(boite(b), fill=255)
for b in a.ui_ovale: du.ellipse(boite(b), fill=255)
surface = np.zeros((H, W), bool)                   # les surfaces : de l'interface pour la découpe, un trou exact pour remplir-trous.py
for b in a.surface: x0, y0, x1, y1 = boite(b); surface[max(0, y0):y1, max(0, x0):x1] = True
ui = (np.asarray(U) > 0) | surface
noms = [z.split('=')[0] for z in a.zone]
zone_de = {n: propre.get(n, boite(z.split('=')[1])) for n, z in zip(noms, a.zone)}   # LA zone de l'élément : une seule, partout
try: permises = commun.coupes_permises(a.coupe_permise, [n for n in noms if n not in propre])
except ValueError as e: ap.error(str(e))
alphas = []
if a.zone: import carte; from rembg import remove; s = carte.session('birefnet-general-lite')   # chargé seulement s'il y a à détourer
for nom, z in zip(noms, a.zone):
    x0, y0, x1, y1 = boite(z.split('=')[1])        # le détoureur voit un peu plus large que la zone, pour comprendre l'élément
    c = np.asarray(P.crop((x0, y0, x1, y1))).copy(); c[ui[y0:y1, x0:x1]] = ciel; c = Image.fromarray(c)
    full = np.zeros((H, W)); full[y0:y1, x0:x1] = np.asarray(remove(c, session=s, only_mask=True)) / 255
    full[ui] = 0
    x0p, y0p, x1p, y1p = zone_de[nom]; garde = np.zeros((H, W), bool); garde[max(0, y0p):y1p, max(0, x0p):x1p] = True
    full[~garde | hors(nom)] = 0                   # mais ne garde que sa zone et son territoire : il prend sinon le voisin le plus visible
    alphas.append(full)
# un nuage d'un calque qui touche l'interface retourne au fond : sinon la boîte le coupe droit et le bord se voit quand le calque bouge
hsv = np.asarray(P.convert('HSV')).astype(float) / 255; ciel_libre = commun.ciel(p, hsv); nuages = commun.nuage(hsv); fond = ciel_libre | nuages
pres_ui = nd.binary_dilation(ui, iterations=3)       # ciel et lueurs aussi : la lueur sous une barre n'est pas l'élément
bords = {}
def au_fond(F, seuil):
    """Les plages de F (fond du calque) qui touchent seuil (interface ou bord de la zone), d'un tenant."""
    lab, n = nd.label(F)
    if not n: return np.zeros_like(F)
    touche = np.unique(lab[seuil & (lab > 0)]); return np.isin(lab, touche[touche > 0])
for k, nom in enumerate(noms):                     # un nuage du calque qui déborde de sa zone (l'îlot sous un arbre) retourne au fond aussi (Voky)
    bords[nom] = commun.rive(zone_de[nom], H, W)    # le bord de la page n'en est pas : la façade d'un bâtiment coupé par lui restait au fond
    L = alphas[k] > 0.5; F = L & fond; retire = au_fond(F, pres_ui | bords[nom])
    objet = commun.plages_d_objet(retire & ciel_libre & ~nuages, ciel_libre & ~L, p, hsv, zone_de[nom])
    if objet.any(): retire = au_fond(F & ~objet, pres_ui | bords[nom])   # la teinte du ciel d'un objet (bas cyan clair d'une pièce de
    # puzzle) n'est pas le fond : elle reste, et le blanc qu'elle reliait au nuage aussi (symbole de la calculatrice, Projets, 2026-11-27)
    if retire.any(): alphas[k] = np.where(nd.binary_dilation(retire, iterations=2), 0, alphas[k])
# ce que le détourage laisse, hors du corps, dans la zone et le territoire de l'élément, à moins de 60 px, loin de l'interface (12 px) :
# - collé au corps, il le complète (bâton d'une guirlande, buissons d'un îlot), sauf le ciel vu à travers lui (bordé par le calque et
#   couleur ciel : entre les cordes d'une nacelle, entre des feuilles) ;
# - détaché, c'est un signe (traits d'expression, étincelles, gouttes, cœurs) s'il flotte dans le fond et tranche sur lui (une ombre
#   de nuage s'y fond) : il bouge avec son personnage (Voky).
# Jamais : un morceau qui sort de la zone (il appartient à autre chose), un bout de moins de 20 px (bruit du contour, lamelles au flanc).
elem = commun.elements(p, hsv, ui); loin_ui = ~nd.binary_dilation(ui, iterations=12); bleu_ciel = commun.teinte_ciel(hsv)
for k, nom in enumerate(noms):
    x0, y0, x1, y1 = zone_de[nom]; L = alphas[k] > 0.5
    E = np.zeros_like(L); E[max(0, y0):y1, max(0, x0):x1] = elem[max(0, y0):y1, max(0, x0):x1]; E &= ~L & loin_ui & ~hors(nom)
    lab, n = nd.label(nd.binary_closing(E, iterations=2) & ~L)
    if not n: continue
    pres = commun.proche(L); colle = nd.binary_dilation(L, iterations=2); libre = commun.libre_autour(elem, L); plein = nd.binary_fill_holes(L)
    sort = set(np.unique(lab[bords[nom] & (lab > 0)])); ajout = np.zeros_like(L)
    for c, sl in enumerate(nd.find_objects(lab), 1):
        mc = np.zeros_like(L); mc[sl] = lab[sl] == c
        if c in sort or not (pres[sl] & mc[sl]).any(): continue
        if mc.sum() < 20 and (mc & ~plein).any(): continue   # bruit du contour ; un trou du corps (rose d'une joue, 16 px,
        # e04 de Projets, 2026-11-27) n'en est pas : enfermé dans le calque, il le complète quelle que soit sa taille
        if (colle[sl] & (lab[sl] == c)).any(): garde = not (commun.enferme(mc, L) and bleu_ciel[mc].mean() >= 0.5)
        else: garde = commun.signe(mc, libre, p)
        if garde: ajout |= mc
    ajout &= E
    alphas[k] = np.maximum(alphas[k], nd.gaussian_filter(nd.binary_dilation(ajout, iterations=1).astype(float), 0.8))
    alphas[k][hors(nom)] = 0
def attribuer(A):
    """Un pixel disputé va à la dernière zone listée si elle est presque aussi sûre (0,1 près) ; sous 0,5 partout, chacune garde le sien."""
    proche = A >= (A.max(0) - 0.1)[None]; gagnant = len(A) - 1 - np.argmax(proche[::-1], axis=0); faible = A.max(0) < 0.5
    return [np.where((gagnant == k) | faible, A[k], 0) for k in range(len(A))]
# miettes : cherchées sur le calque final, APRÈS l'attribution, qui peut détacher un bout (résidu de 15 px de la montgolfière bleue,
# 2026-11-20) ; une miette retirée retourne à l'attribution, et le voisin qui la disputait la reprend
A = np.stack(alphas) if alphas else np.zeros((0, H, W)); finals = []
for _ in range(5 if alphas else 0):
    finals, retirees = attribuer(A), 0
    for k, al in enumerate(finals):
        sien = etiquettes == numero[noms[k]] if noms[k] in numero else None
        for mj in commun.miettes(al > 0.3, ciel_libre, fond & ~(al > 0.3), p, sien=sien): A[k][nd.binary_dilation(mj, iterations=2)] = 0; retirees += 1
        for mj in commun.bouts_de_fond(al > 0.3, p, hsv): A[k][nd.binary_dilation(mj)] = 0; retirees += 1   # ciel pris au bord
    if not retirees: break
# reflets percés : le reflet blanc d'un œil, que BiRefNet prend pour du fond et que rien d'autre ne rend (blanc : ni élément ni signe),
# revient au calque, son bord antialiasé compris ; le ciel ou le nuage vu à travers un objet reste transparent (commun.reflets)
for k, nom in enumerate(noms):
    L = finals[k] > 0.5; r = commun.reflets(L, p, hsv, ui) & ~hors(nom)
    if r.any(): finals[k] = np.where(nd.binary_dilation(r, iterations=2) & nd.binary_fill_holes(L), 1.0, finals[k]); print(nom, f': {int(r.sum())} px de reflet rendus')
    if nom not in propre:                          # image à part (--zone) : ses parties claires enfermées (papier d'un porte-bloc, écran,
        c = commun.parties_claires(finals[k] > 0.5, p, ui)   # bulle) que le détoureur rate reviennent ; le fond vu à travers reste
        if c.any(): finals[k] = np.where(nd.binary_dilation(c, iterations=2) & nd.binary_fill_holes(finals[k] > 0.5), 1.0, finals[k]); print(nom, f': {int(c.sum())} px clairs rendus')
# partie claire ouverte (--plein-poly) : le halo blanc entre le bas des fantômes et un bouton peint, que le détoureur laisse ; sans lui
# l'image s'arrête droit au-dessus du vrai bouton (scène de l'accueil, 2026-11-29) ; --retirer-poly, l'inverse : une ombre lavande de
# nuage collée au bout d'une queue, qui bougeait avec le fantôme dans son GIF (e04 de Projets) ; avant le contrôle de coupe, qui les voit
for opt, pls, val in (('--plein-poly', a.plein_poly, 1.0), ('--retirer-poly', a.retirer_poly, 0.0)):
    for pl in pls:
        nom, _, pts = pl.partition(':')
        if nom not in noms or (val and nom in propre): ap.error(f'{opt} {pl!r} : {nom!r} n\'est pas ' + ('une image à part (--zone)' if val else 'une zone'))
        try: pts = [int(float(v)) for v in pts.split(',')]
        except ValueError: ap.error(f'{opt} {pl!r} : nombres séparés par des virgules')
        if len(pts) < 6 or len(pts) % 2: ap.error(f'{opt} {pl!r} : au moins trois points x,y')
        M_ = Image.new('L', (W, H), 0); ImageDraw.Draw(M_).polygon(list(zip(pts[::2], pts[1::2])), fill=255)
        x0, y0, x1, y1 = zone_de[nom]; Z_ = np.zeros((H, W), bool); Z_[max(0, y0):y1, max(0, x0):x1] = True
        k = noms.index(nom); M_ = (np.asarray(M_) > 0) & Z_ & (~ui if val else (finals[k] > 0))
        finals[k] = np.where(M_, val, finals[k]); print(nom, f': {int(M_.sum())} px', 'rendus par' if val else 'retirés par', opt)
# une image à part (--zone) dont le bord de zone coupe son élément est refusée (mascotte du Product Engineer tranchée 32 px sous le haut
# de sa tête, 2026-11-28) : le détoureur revoit la zone élargie de commun.ELARGIR px ; l'élément est le calque, et hors de la zone ce que le détoureur
# y voit d'un tenant avec lui
coupees = {}
for k, nom in enumerate(noms):
    if nom in propre or nom in effaces or not (finals[k] > 0.5).any(): continue
    x0, y0, x1, y1 = zone_de[nom]; X0, Y0, X1, Y1 = (max(0, x0 - commun.ELARGIR), max(0, y0 - commun.ELARGIR), min(W, x1 + commun.ELARGIR),
                                                      min(H, y1 + commun.ELARGIR))
    c = p[Y0:Y1, X0:X1].copy(); c[ui[Y0:Y1, X0:X1]] = ciel
    large = np.zeros((H, W), bool); large[Y0:Y1, X0:X1] = np.asarray(remove(Image.fromarray(c), session=s, only_mask=True)) > 127
    dedans = np.zeros((H, W), bool); dedans[max(0, y0):y1, max(0, x0):x1] = True
    el = commun.element_vu(finals[k] > 0.5, large, dedans, ui)   # dans la zone le calque seul : un nuage qu'il a rendu au fond n'est pas coupé
    refuses, gardes, vains = commun.trier_coupes(commun.bords_coupes(el, (x0, y0, x1, y1), []), permises.get(nom, {}))
    for c, raison in gardes: print(f'zone {nom} : coupe permise, {c} ({raison})')
    for c in vains: print(f'zone {nom} : coupe permise sans objet, {c} (la permission se retire)')
    if refuses: coupees[nom] = refuses
for nom, cotes in coupees.items(): print(f"zone {nom} coupe son élément : {', '.join(cotes)} (la zone s'élargit, jamais se garde ; deux voisins qui se touchent : --coupe-permise {nom}:<côté>=<raison>)")
if coupees: raise SystemExit(1)                    # avant toute écriture : une sortie d'avant ne passe pas pour la nouvelle (M1, 2026-11-28)
out.mkdir(parents=True, exist_ok=True); np.save(out / 'interface.npy', ui)
if a.inventaire and npz.resolve() != (out / 'inventaire.npz').resolve(): shutil.copy(npz, out / 'inventaire.npz')
info, fixes, trous, efface_m, mele = {}, dict(fixes_inv), np.zeros((H, W), bool), np.zeros((H, W), bool), np.zeros((H, W), bool)
for k, nom in enumerate(noms):
    al = finals[k]; ys, xs = np.nonzero(al > 0.04)
    if nom in effaces: efface_m |= al > 0.5; print(nom, ': effacé, repeint avec les trous'); continue   # ni calque ni fixe
    if not len(ys): print(nom, ': rien de détouré, zone à revoir'); continue
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    if commun.taille(x1 - x0, W) == 'grand' and nom in propre:   # un grand groupe de l'inventaire reste au fond, fixe, sans trou à
        # repeindre ; une zone nommée par --zone est une image à part (scène principale, illustration), découpée quelle que soit sa
        # largeur (Projets : --zone projets-scene=172,352,1698,1052, 79 % de la largeur, ne sortait pas, 2026-11-27)
        fixes[nom] = dict(x=int(x0), y=int(y0), l=int(x1 - x0), h=int(y1 - y0)); print(nom, f': grand ({100 * (x1 - x0) / W:.0f} % de la largeur), reste au fond'); continue
    py0, py1, px0, px1 = max(0, y0 - 8), min(H, y1 + 8), max(0, x0 - 8), min(W, x1 + 8)   # bord démêlé du ciel d'origine (fond autour)
    rgb = commun.demeler(p[py0:py1, px0:px1], al[py0:py1, px0:px1])[y0 - py0:y1 - py0, x0 - px0:x1 - px0]
    fx0, fy0, fx1, fy1 = commun.cadre_marge(x0, y0, x1, y1, W, H)   # le fichier : le contour plus MARGE_FICHIER px transparents
    c = np.zeros((fy1 - fy0, fx1 - fx0, 4), np.uint8); c[y0 - fy0:y1 - fy0, x0 - fx0:x1 - fx0] = np.dstack([rgb, (al[y0:y1, x0:x1] * 255 + .5).astype(np.uint8)])
    Image.fromarray(c, 'RGBA').save(out / f'calque-{nom}.png')
    zx0, zy0, zx1, zy1 = zone_de[nom]                  # la zone réelle du calque, pour l'analyseur
    info[nom] = dict(x=int(fx0), y=int(fy0), l=int(fx1 - fx0), h=int(fy1 - fy0), zone=[int(max(0, zx0)), int(max(0, zy0)), int(min(W, zx1)), int(min(H, zy1))]); trous |= al > 0.5
    mele |= al > commun.HORS
if a.inventaire:                                   # un élément éliminé se repeint : son détourage et ses pixels (inventaire.npz)
    for nom in effaces:
        if nom in numero: efface_m |= etiquettes == numero[nom]
elif a.effacer: ap.error('--effacer : seulement avec --inventaire (les pixels de l\'élément viennent de inventaire.npz)')
trous, reste = nd.binary_dilation(trous, iterations=a.marge), nd.binary_dilation(efface_m, iterations=a.marge)
marge_ui = a.marge if a.marge_ui is None else a.marge_ui
if not a.garder_interface: reste |= (nd.binary_dilation(ui & ~surface, iterations=marge_ui) if marge_ui else ui & ~surface) | surface
# un nuage qui passe devant un calque (il continue hors des trous) garde ses pixels dans la marge : elle le repeignait en ciel (plaque
# de ciel sous le fantôme assis dans son nuage, e04 de Projets, 2026-11-27) ; le bord mêlé du calque (alpha > HORS) et 2 px se
# repeignent toujours, comme le liseré blanc de l'élément, qui ne rejoint aucun nuage hors des trous, et toute la marge d'un élément
# effacé ou de l'interface
mele = nd.binary_dilation(mele, iterations=2); lab, n = nd.label(nuages & ~mele & ~ui)
if n:
    dehors = np.unique(lab[~(trous | reste) & (lab > 0)]); passe = np.isin(lab, dehors[dehors > 0])
    garde = trous & ~mele & passe & ~reste; trous &= ~garde
    if garde.any(): print(f'marge des calques : {int(garde.sum())} px de nuage gardés de la page')
trous |= reste
m = np.zeros((H, W, 4), np.uint8); m[..., 3] = np.where(trous, 0, 255)
Image.fromarray(m, 'RGBA').save(out / 'trous.png'); json.dump(info, open(out / 'calques.json', 'w'), indent=1); json.dump(fixes, open(out / 'fixes.json', 'w'), indent=1)
m[..., 3] = np.where(surface & trous, 0, 255); Image.fromarray(m, 'RGBA').save(out / 'surfaces.png')   # écrit même vide : jamais celui d'avant
for n, i in info.items(): print(n, commun.taille(i['l'], W), i)
print(f'trous (groupes et interface) : {100 * trous.mean():.1f} % de la page')
