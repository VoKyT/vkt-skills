"""Analyse une découpe en calques : ce qui manque, ce qui est coupé net, ce qui ne se recompose pas (skill decor-en-calques).
Voky (2026-11-19) : « il faut qu'il y ait un analysateur qui voit ce qui va pas, parce que sinon je dois revoir à chaque fois ».
1. Oublis : un morceau du décor (pixels saturés ou sombres, hors ciel, hors interface) qu'aucun calque ne couvre ; « signe oublié » s'il
   flotte près d'un calque et tranche sur le fond (traits d'expression restés au fond pendant que le fantôme saute). Un morceau bordé
   par un calque (le ciel vu entre les cordes d'une nacelle) est le fond vu à travers : il se regarde, ce n'est pas un défaut.
2. Coupes nettes : un calque qui s'arrête droit sur le bord d'une boîte d'interface ou de sa zone alors que le décor continue derrière.
3. Miettes, voisins, éléments incomplets : un morceau détaché qui n'est pas l'élément ; un calque qui sort du territoire de son élément
   (tout pixel va à l'élément le plus proche de l'inventaire), ou qui porte moins de 90 % de son élément (inventaire.npz, recopié par
   decouper.py).
4. Règle des 384 px entre deux calques de l'écran 2, aux places du montage (montage.json : {"e20": {"dx": 25, "dy": 0, "vie": "saute"}},
   lu aussi par le montage) ; un calque déplacé ne touche jamais l'interface, ni en bougeant : balayé par sa vie (bloc css du SKILL.md).
5. Recomposition : fond + calques contre la page, part des pixels des groupes à plus de 24 d'écart (seuil 3 %).
Usage : verifier.py <page.png> <fond.png> <dossier de decouper.py> [--min 150] → rapport, recompose.png, planche-calques.png ; code 1 s'il y a un défaut.
Lancer : uv run -q --with Pillow --with numpy --with scipy python verifier.py …"""
import argparse, json, pathlib, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import commun
ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('fond'); ap.add_argument('dossier'); ap.add_argument('--min', type=int, default=150)
a = ap.parse_args(); D = pathlib.Path(a.dossier); info = json.load(open(D / 'calques.json'))
P = Image.open(a.page).convert('RGB'); p = np.asarray(P).astype(int); H, W = p.shape[:2]
ui = np.load(D / 'interface.npy') if (D / 'interface.npy').exists() else np.zeros((H, W), bool)
etiquettes, numero, fond_inv = np.zeros((H, W), np.int16), {}, np.zeros((H, W), bool)
if (D / 'inventaire.npz').exists():
    inv = np.load(D / 'inventaire.npz'); etiquettes = inv['etiquettes']; numero = {str(n): k for k, n in enumerate(inv['noms'], 1)}
    if 'fond' in inv.files: fond_inv = inv['fond']   # le fond que l'inventaire a retiré d'un élément (poche de ciel sous un buisson au bord
    # de la page, Product Engineer, 2026-11-27) : les mêmes morceaux que lui, sans quoi il sortait en oubli, sans nom pour l'ignorer
terr = commun.territoires(etiquettes)
montage = json.load(open(D / 'montage.json')) if (D / 'montage.json').exists() else {}
F = Image.open(a.fond).convert('RGBA'); R = F.copy(); couvre = np.zeros((H, W), np.int16) - 1; groupes = np.zeros((H, W), bool)
for k, (nom, b) in enumerate(info.items()):
    c = Image.open(D / f'calque-{nom}.png'); R.alpha_composite(c, (b['x'], b['y']))
    al = np.asarray(c)[..., 3] > 76; sl = (slice(b['y'], b['y'] + b['h']), slice(b['x'], b['x'] + b['l']))
    couvre[sl][al] = k; groupes[sl] |= al
R.convert('RGB').save(D / 'recompose.png'); r = np.asarray(R.convert('RGB')).astype(int)
hsv = np.asarray(P.convert('HSV')).astype(float) / 255; ciel_libre = commun.ciel(p, hsv); fond = ciel_libre | commun.nuage(hsv)
elem = nd.binary_opening(commun.elements(p, hsv, nd.binary_dilation(ui, iterations=6)), iterations=1)
noms = list(info); defauts, a_regarder, boites_regarder = [], [], []; libre = fond & (couvre < 0)
fixe = np.zeros((H, W), bool)                      # grands groupes et éléments ignorés, laissés au fond par décision : pas des oublis
for b in (json.load(open(D / 'fixes.json')) if (D / 'fixes.json').exists() else {}).values(): fixe[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['l']] = True
for nom, b in info.items():
    if commun.taille(b['l'], W) == 'grand': defauts.append(f'grand : {nom} prend {100 * b["l"] / W:.0f} % de la largeur ; il reste au fond, fixe (règle de Voky)')
oubli = elem & (couvre < 0) & ~nd.binary_dilation(fixe, iterations=8) & ~fond_inv; lab, n = nd.label(nd.binary_closing(oubli, iterations=3))
pres = commun.proche(couvre >= 0); _, (iy, ix) = nd.distance_transform_edt(couvre < 0, return_indices=True); plus_proche = couvre[iy, ix]
for i, sl in enumerate(nd.find_objects(lab), 1):
    m = (lab[sl] == i) & oubli[sl]
    if m.sum() < a.min: continue
    contact = pres[sl] & (lab[sl] == i)
    voisin = ''
    if contact.any(): voisin = f', collé au calque {noms[int(np.bincount(plus_proche[sl][m]).argmax())]}'   # le calque le plus proche
    texte = f'x {sl[1].start}-{sl[1].stop} y {sl[0].start}-{sl[0].stop} ({int(m.sum())} px{voisin})'
    morceau = np.zeros((H, W), bool); morceau[sl] = lab[sl] == i
    if voisin and not commun.signe(morceau, commun.libre_autour(elem, couvre >= 0), p):   # pas un signe : le fond vu à travers le calque (ciel entre des cordes), ou une tache
        note = 'bordé par le calque : fond vu à travers ?' if commun.enferme(morceau, couvre >= 0) else 'ni signe ni bordé par le calque : tache du fond ?'
        a_regarder.append(f'{texte} : {note}'); boites_regarder.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    elif voisin and m.sum() < 3000: defauts.append('signe oublié : petit morceau resté au fond près d\'un calque (traits d\'expression ?) ' + texte)
    elif voisin: a_regarder.append(texte); boites_regarder.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    elif m.sum() >= 3000: defauts.append('oubli : morceau du décor qu\'aucune zone ne couvre ' + texte)
for k, (nom, b) in enumerate(info.items()):
    al = couvre == k; bord = al & ~nd.binary_erosion(al)
    sous_ui = bord & nd.binary_dilation(ui, iterations=2) & ~ui          # bord du calque collé au bord d'une boîte : coupé par elle
    if sous_ui.sum() > 25: defauts.append(f'coupe nette : {nom} s\'arrête droit sur une boîte d\'interface ({int(sous_ui.sum())} px de bord) : boîte trop grande ?')
    if 'zone' in b:                                   # le calque touche-t-il le bord de sa zone (et non le sien) ? alors la zone le coupe
        zx0, zy0, zx1, zy1 = b['zone']
        for cote, ligne, bord_page in (('haut', al[zy0, zx0:zx1], zy0 == 0), ('bas', al[zy1 - 1, zx0:zx1], zy1 == H),
                                       ('gauche', al[zy0:zy1, zx0], zx0 == 0), ('droite', al[zy0:zy1, zx1 - 1], zx1 == W)):
            if not bord_page and ligne.sum() > 40: defauts.append(f'coupe nette : {nom} touche le bord {cote} de sa zone sur {int(ligne.sum())} px : zone trop petite')
    for mj in commun.miettes(al, ciel_libre, fond & ~al, p, sien=etiquettes == numero[nom] if nom in numero else None):   # comme decouper.py
        ys, xs = np.nonzero(mj); defauts.append(f'miette : {nom} emporte un morceau détaché x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} ({int(mj.sum())} px)')
    lab_r, n_r = nd.label(commun.reflets(al, p, hsv, ui))   # la même définition que decouper.py, qui les rend au calque
    for j_r, sl_r in enumerate(nd.find_objects(lab_r), 1):
        defauts.append(f'reflet : {nom} est percé d\'un reflet blanc x {sl_r[1].start}-{sl_r[1].stop - 1} y {sl_r[0].start}-{sl_r[0].stop - 1} ({int((lab_r[sl_r] == j_r).sum())} px) : BiRefNet l\'a pris pour du fond, relancer decouper.py')
    for mj in commun.bouts_de_fond(al, p, hsv):   # la même définition que decouper.py, qui les retire
        ys, xs = np.nonzero(mj); defauts.append(f'fond : {nom} emporte un bout du fond collé à lui x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} ({int(mj.sum())} px) : ciel ou nuage pris par le détoureur')
    if nom in numero:                                 # un calque ne sort jamais du territoire de son élément (decouper.py l'y tient)
        a_lui = terr[al & (terr != numero[nom])]
        if len(a_lui) > 4: defauts.append(f'voisin : {nom} sort de son territoire sur {len(a_lui)} px, chez {list(numero)[np.bincount(a_lui).argmax() - 1]}')
        sien = etiquettes == numero[nom]; part = al[sien].mean()   # et il porte tout son élément : 96 à 100 % mesurés (2026-11-20)
        if part < 0.9: defauts.append(f'incomplet : {nom} ne couvre que {100 * part:.0f} % de son élément : un morceau perdu (une nacelle ?), ou une tache de nuage que le détoureur ne voit pas (--ignorer)')
# règle des 384 px (Voky, 20 % de la largeur) entre deux calques de l'écran 2 : distance vraie entre leurs pixels, aux places du montage
couvre_m = np.zeros((H, W), np.int16) - 1
for k, nom in enumerate(noms):
    ys, xs = np.nonzero(couvre == k); d = montage.get(nom, {}); ys, xs = ys + d.get('dy', 0), xs + d.get('dx', 0)
    dedans = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
    if nom in montage:
        if not dedans.all(): defauts.append(f'montage : {nom} déplacé sort de la page')
        if ui[ys[dedans], xs[dedans]].any(): defauts.append(f'montage : {nom} déplacé touche l\'interface')
        print(f"montage : {nom} déplacé de {d.get('dx', 0):+d} px, {d.get('dy', 0):+d} px (montage.json)")
    couvre_m[ys[dedans], xs[dedans]] = k
for k, nom in enumerate(noms):                     # une vie qui mène le calque contre l'interface (puzzle sous la barre, 2026-11-20)
    vie = montage.get(nom, {}).get('vie')
    if not vie: continue
    if vie not in commun.vies(): defauts.append(f'montage : {nom} a une vie inconnue du skill ({vie})'); continue
    b = info[nom]; d = montage[nom]; boite = (b['x'] + d.get('dx', 0), b['y'] + d.get('dy', 0), b['l'], b['h'])
    touche = int((commun.balaye(couvre_m == k, boite, vie) & nd.binary_dilation(ui, iterations=2)).sum())
    if touche: defauts.append(f'mouvement : {nom} touche l\'interface en bougeant ({vie}, {touche} px dans une boîte élargie de 2 px)')
    decolle = commun.decolle(couvre_m == k, boite, vie)   # bâtiment coupé par le bord gauche qui saute : 16 px de fond découverts (2026-11-20)
    if decolle > 1: defauts.append(f'mouvement : {nom} se détache du bord de la page en bougeant ({vie}, {decolle:.0f} px de fond découverts contre le bord) : une vie qui glisse le long du bord')
seuil = round(0.2 * W); bas = commun.calques_ecran2(couvre_m, len(noms))
dist = {k: nd.distance_transform_edt(couvre_m != k) for k in bas}
for x, k in enumerate(bas):
    for j in bas[x + 1:]:
        d = float(dist[k][couvre_m == j].min())
        if d < seuil: defauts.append(f'trop proches : {noms[k]} et {noms[j]}, {d:.0f} px (règle des {seuil} px : déplacer l\'un au montage, montage.json, sinon le retirer)')
ecart = (np.abs(p - r).max(-1) > 24)[groupes].mean() if groupes.any() else 0
if ecart > 0.03: defauts.append(f'recomposition : {100 * ecart:.1f} % des pixels des groupes à plus de 24 d\'écart (seuil 3 %)')
lignes = []
for nom, b in info.items():
    box = (b['x'], b['y'], b['x'] + b['l'], b['y'] + b['h']); c = Image.open(D / f'calque-{nom}.png')
    o = Image.new('RGBA', c.size, (255, 140, 40, 255)); o.alpha_composite(c); sc = min(1, 600 / c.width, 300 / c.height)
    t = (max(1, int(c.width * sc)), max(1, int(c.height * sc))); lignes.append((o.convert('RGB').resize(t), F.crop(box).convert('RGB').resize(t)))
pl = Image.new('RGB', (1210, sum(x.height + 8 for x, _ in lignes) or 1), 'white'); y = 0
for x, f in lignes: pl.paste(x, (0, y)); pl.paste(f, (610, y)); y += x.height + 8
pl.save(D / 'planche-calques.png')
if boites_regarder:
    vues = []
    for x0, y0, x1, y1 in boites_regarder[:24]:
        c = R.crop((max(0, x0 - 60), max(0, y0 - 60), min(W, x1 + 60), min(H, y1 + 60))).convert('RGB'); d = ImageDraw.Draw(c)
        d.rectangle((x0 - max(0, x0 - 60), y0 - max(0, y0 - 60), x1 - max(0, x0 - 60), y1 - max(0, y0 - 60)), outline=(255, 0, 0), width=3)
        c.thumbnail((290, 220)); vues.append(c)
    pv = Image.new('RGB', (1200, 230 * ((len(vues) + 3) // 4)), 'white')
    for k, c in enumerate(vues): pv.paste(c, ((k % 4) * 300, (k // 4) * 230))
    pv.save(D / 'a-regarder.png')
    print('à regarder (morceaux restés dans le fond, collés à un calque : îlot ou fond voulu, ou morceau oublié ?) : a-regarder.png\n  ' + '\n  '.join(a_regarder))
print('\n'.join(defauts) if defauts else 'aucun défaut trouvé', f'\nrecomposition : {100 * ecart:.2f} % ; recompose.png et planche-calques.png écrits')
sys.exit(1 if defauts else 0)
