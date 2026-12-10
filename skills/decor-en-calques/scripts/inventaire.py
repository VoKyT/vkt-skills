"""Inventaire de tous les éléments uniques du décor d'une page, classés petit, moyen ou grand (skill decor-en-calques).
Voky (2026-11-20) : « un agent ou un skill qui liste tout ce que comporte l'image, fait un tri, et tout ce qui est petit et moyen
aura une animation ». Les nuages sont l'arrière-plan : jamais des éléments. Un élément = une tache de pixels du décor (saturés ou
sombres, hors ciel, hors nuage, hors interface) ; les morceaux à moins de --rayon px se regroupent (une pièce de puzzle et ses traits).
Usage : inventaire.py <page.png> <sortie/> [--ui x0,y0,x1,y1 …] [--ui-ovale x0,y0,x1,y1 …] [--rayon 18] [--min 200] [--marge 36]
Regarder inventaire.png : une tache de bord ou un reste de l'interface se passe à decouper.py par --ignorer e01,e02.
Sorties : inventaire.json (élément, boîte, taille, zone à détourer), inventaire.npz (l'élément de chaque pixel du décor, relu par
decouper.py et verifier.py : un calque ne porte jamais un morceau d'un autre élément ; « fond » : ce qu'il a retiré des éléments comme
bout de fond, que verifier.py ne compte pas en oubli), inventaire.png (page réduite, chaque élément
encadré et numéroté, avec sa clé de couleurs). decouper.py --inventaire <inventaire.json> en tire ses zones : petits et moyens en calques, grands au fond.
Un petit que le détoureur (BiRefNet) voit dans la silhouette d'un moyen en fait partie : l'enseigne sur la façade blanche d'un bâtiment,
l'écran clair au-dessus d'une table (2026-11-20) ; la couleur seule prend ce blanc ou ce bleu clair pour un nuage ou du ciel.
Lancer : uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python inventaire.py …"""
import argparse, json, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
import commun   # avant carte et rembg : commun se relance par le registre des pics (creneau/inscrire.py), rien chargé pour rien
import carte; from rembg import remove
ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('sortie')
ap.add_argument('--ui', action='append', default=[]); ap.add_argument('--ui-ovale', action='append', default=[])
ap.add_argument('--rayon', type=int, default=18); ap.add_argument('--min', type=int, default=200); ap.add_argument('--marge', type=int, default=60)
a = ap.parse_args(); out = pathlib.Path(a.sortie); out.mkdir(parents=True, exist_ok=True)
boite = lambda s: tuple(int(v) for v in s.split(','))
P = Image.open(a.page).convert('RGB'); W, H = P.size; p = np.asarray(P)
U = Image.new('L', (W, H), 0); du = ImageDraw.Draw(U)
for b in a.ui: du.rectangle(boite(b), fill=255)
for b in a.ui_ovale: du.ellipse(boite(b), fill=255)
ui = np.asarray(U) > 0; hsv = np.asarray(P.convert('HSV')).astype(float) / 255
elem = nd.binary_opening(commun.elements(p, hsv, nd.binary_dilation(ui, iterations=4)), iterations=1)
lab, n = nd.label(nd.binary_dilation(elem, iterations=a.rayon)); liste = []
for i, sl in enumerate(nd.find_objects(lab), 1):
    m = (lab[sl] == i) & elem[sl]
    if m.sum() < a.min: continue
    ys, xs = np.nonzero(m); x0, y0 = sl[1].start + xs.min(), sl[0].start + ys.min(); x1, y1 = sl[1].start + xs.max() + 1, sl[0].start + ys.max() + 1
    liste.append(dict(x=int(x0), y=int(y0), l=int(x1 - x0), h=int(y1 - y0), aire=int(m.sum()), taille=commun.taille(x1 - x0, W),
                      zone=f'{max(0, x0 - a.marge)},{max(0, y0 - a.marge)},{min(W, x1 + a.marge)},{min(H, y1 + a.marge)}', _sl=sl, _m=m))
def masque(e):
    """Tous les pixels d'un élément (page entière) : son corps et ce qui lui est rattaché."""
    m = np.zeros((H, W), bool)
    for sl, mm in [(e['_sl'], e['_m'])] + e.get('_parts', []): m[sl] |= mm
    return m
def rattache(g, e):
    """e (un petit, ou un morceau clair sans élément : sl, m) rejoint g ; sa boîte suit."""
    sl, m = (e['_sl'], e['_m']) if isinstance(e, dict) else e
    ys, xs = np.nonzero(m); x0, y0 = min(g['x'], sl[1].start + xs.min()), min(g['y'], sl[0].start + ys.min())
    x1, y1 = max(g['x'] + g['l'], sl[1].start + xs.max() + 1), max(g['y'] + g['h'], sl[0].start + ys.max() + 1)
    g.update(x=int(x0), y=int(y0), l=int(x1 - x0), h=int(y1 - y0), aire=int(g['aire'] + m.sum())); g.setdefault('_parts', []).append((sl, m))
    if isinstance(e, dict): liste.remove(e)
def rattacher_proches():
    """Un petit dont les pixels sont à moins de 40 px de ceux d'un grand ou d'un moyen en fait partie (une guirlande plantée sur la
    colline d'un grand paysage, les étincelles d'un arbre) ; distance vraie entre pixels, jamais entre boîtes, et sans effet boule de
    neige : un moyen reste toujours à part."""
    for g in [e for e in liste if e['taille'] in ('grand', 'moyen')]:
        dist = nd.distance_transform_edt(~masque(g))
        for e in [e for e in liste if e['taille'] == 'petit']:
            if dist[e['_sl']][e['_m']].min() < 40: rattache(g, e)
rattacher_proches()
# un petit que le détoureur voit dans la silhouette d'un moyen en fait partie (l'enseigne sur la façade blanche d'un bâtiment, l'écran
# au-dessus d'une table) ; le clair que la silhouette met dans l'objet aussi (façade, plateau, écran : commun.clair), sauf l'îlot et le
# nuage voisin. Recadrage du détoureur : 120 px ; à 60 px de l'écran clair, BiRefNet lâchait le plateau de la table (2026-11-20).
s_bir = carte.session('birefnet-general-lite'); fond = commun.ciel(p, hsv) | commun.nuage(hsv); pres_ui = nd.binary_dilation(ui, iterations=3)
for g in [e for e in liste if e['taille'] == 'moyen']:
    x0, y0, x1, y1 = max(0, g['x'] - 120), max(0, g['y'] - 120), min(W, g['x'] + g['l'] + 120), min(H, g['y'] + g['h'] + 120)
    c = p[y0:y1, x0:x1].copy(); c[ui[y0:y1, x0:x1]] = (162, 224, 245)
    sil = np.zeros((H, W), bool); sil[y0:y1, x0:x1] = np.asarray(remove(Image.fromarray(c), session=s_bir, only_mask=True)) > 127
    for e in [e for e in liste if e['taille'] == 'petit']:
        em = np.zeros((H, W), bool); em[e['_sl']] = e['_m']
        if commun.dans_silhouette(em, sil): rattache(g, e)
    occupe = np.zeros((H, W), bool)                  # îlot ou nuage voisin : du clair qui dépasse les pixels colorés de l'objet de
    for e in liste: occupe |= masque(e)              # 60 px (la marge du recadrage de decouper.py) ou touche l'interface ; mesuré :
    marge = (g['x'] - a.marge, g['y'] - a.marge, g['x'] + g['l'] + a.marge, g['y'] + g['h'] + a.marge)   # îlot d'un arbre 120 px,
    k = commun.clair(occupe | ui, sil, fond, commun.rive(marge, H, W), pres_ui)   # écran clair 41 px, plateau et façade 0
    if k.any():
        ys, xs = np.nonzero(k); sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); rattache(g, (sl, k[sl]))
rattacher_proches()                                  # le clair rapproche l'objet de ses signes (étincelles d'un écran clair)
fond_rendu = np.zeros((H, W), bool)               # le fond retiré des éléments, que verifier.py ne compte pas en oubli
for e in liste:                                    # le fond qu'un élément touche n'est pas l'élément : une petite poche de ciel saturé
    m = masque(e); retire = np.zeros((H, W), bool)   # (pas une grande plage de ciel()) comptait au panneau de l'équipe de Recrutez,
    for b in commun.bouts_de_fond(m, p, hsv): retire |= b   # que decouper.py lui retire ensuite (bouts_de_fond, 2026-11-20)
    if retire.any():
        e['_m'] = e['_m'] & ~retire[e['_sl']]; e['_parts'] = [(sl, mm & ~retire[sl]) for sl, mm in e.get('_parts', [])]
        ys, xs = np.nonzero(m & ~retire); fond_rendu |= retire
        if len(ys) < a.min: e['_vide'] = True; fond_rendu |= m; continue   # tout entier du fond (tache de ciel de l'ancienne Recrutez)
        e.update(x=int(xs.min()), y=int(ys.min()), l=int(xs.max() + 1 - xs.min()), h=int(ys.max() + 1 - ys.min()), aire=int((m & ~retire).sum()))
liste = [e for e in liste if not e.get('_vide')]
for e in liste:                                    # la zone suit les rattachements : le détoureur doit voir tout l'élément
    e['zone'] = f"{max(0, e['x'] - a.marge)},{max(0, e['y'] - a.marge)},{min(W, e['x'] + e['l'] + a.marge)},{min(H, e['y'] + e['h'] + a.marge)}"
liste.sort(key=lambda e: (e['y'], e['x']))
for k, e in enumerate(liste, 1): e['nom'] = f'e{k:02d}'
etiquettes = np.zeros((H, W), np.int16)              # l'élément de chaque pixel du décor (0 : aucun), petits rattachés compris
for k, e in enumerate(liste, 1):
    for sl, m in [(e.pop('_sl'), e.pop('_m'))] + e.pop('_parts', []): etiquettes[sl][m] = k
np.savez_compressed(out / 'inventaire.npz', etiquettes=etiquettes, noms=np.array([e['nom'] for e in liste]), fond=fond_rendu)
json.dump(liste, open(out / 'inventaire.json', 'w'), indent=1, ensure_ascii=False)
COUL = {'petit': (40, 170, 60), 'moyen': (255, 140, 0), 'grand': (220, 30, 30)}; sc = 0.25
try: F = ImageFont.truetype('DejaVuSans.ttf', 11)
except OSError: F = ImageFont.load_default()       # celle de Pillow n'a pas « é » : la clé lisait « anim□ »
V = P.resize((int(W * sc), int(H * sc))).convert('RGB'); d = ImageDraw.Draw(V)
for e in liste:
    d.rectangle((e['x'] * sc, e['y'] * sc, (e['x'] + e['l']) * sc, (e['y'] + e['h']) * sc), outline=COUL[e['taille']], width=2)
    d.text((e['x'] * sc + 2, e['y'] * sc + 1), e['nom'][1:], fill=COUL[e['taille']], font=F)
C = Image.new('RGB', (V.width, V.height + 22), 'white'); C.paste(V, (0, 22)); d = ImageDraw.Draw(C); x = 4
for nom, c in COUL.items(): d.rectangle((x, 6, x + 12, 16), outline=c, width=2); d.text((x + 16, 4), nom + (' (fixe)' if nom == 'grand' else ' (animé)'), fill=(0, 0, 0), font=F); x += 110
C.save(out / 'inventaire.png')
compte = {t: sum(e['taille'] == t for e in liste) for t in COUL}
print(f"{len(liste)} éléments : {compte['petit']} petits, {compte['moyen']} moyens, {compte['grand']} grands (fixes) ; inventaire.json, inventaire.npz, inventaire.png")
for e in liste: print(e['nom'], e['taille'], f"x {e['x']}-{e['x'] + e['l']} y {e['y']}-{e['y'] + e['h']}", e['aire'], 'px')
