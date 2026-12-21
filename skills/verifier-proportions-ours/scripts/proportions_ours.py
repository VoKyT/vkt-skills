"""Proportions de Yier et Bubu, image par image, contre le modèle du projet.

    uv run -q --with Pillow --with numpy --with scipy python proportions_ours.py <image|gif|webp>… --reglage <projet>/….json
        [--personnages yier,bubu] [--repos 0.10] [--mouvement 0.10] [--controle <dossier>]

Le visage (deux yeux, une bouche) donne l'échelle et l'axe de la tête ; l'image est redressée sur cet axe, puis :
  tête  = (sommet du crâne → haut du trait du menton) / largeur de la tête, traits du contour compris, oreilles exclues ;
  corps = hauteur de tête / hauteur totale, debout seulement (deux jambes séparées, tête droite), sinon « non jugé ».
Le modèle est mesuré par le même code à chaque lancement : aucun rapport n'est écrit en dur.

Codes : 0 toutes les têtes attendues jugées et bonnes ; 1 au moins une refusée ; 2 réglage ou appel fautif ;
3 rien de refusé, mais au moins une tête attendue non lue ou non jugée.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageSequence, UnidentifiedImageError
from scipy import ndimage

SEUILS = {"repos": 0.10, "mouvement": 0.10}  # par défaut (Voky, 2026-12-20, « 2c ») ; le réglage du projet, puis les options, passent devant
FOND = (120, 255, 120)  # sous la transparence : ni peau, ni trait ; clair, sinon son bord fondu épaissirait les traits
SOMBRE = 115         # luminance d'un trait
ECART_PEAU = 40      # distance RVB à la couleur de peau du réglage
YEUX = 160           # distance des yeux dans l'image redressée
CENTRE = (520, 460)  # milieu des yeux dans l'image redressée
CADRE = (1040, 1500)
TETE_MIN = 60        # px : plus petite, un pixel pèse plus de 2 %
PENCHE_MAX = 30      # degrés
PENCHE_DEBOUT = 9    # degrés : au-delà, la hauteur totale ne se juge plus
RIDE = 0.006         # part de la largeur : au-delà, un trait du menton qui remonte est une patte ou un bras
DESACCORD = 0.07     # part de la largeur : deux côtés du menton plus éloignés ne se départagent pas


class Illisible(Exception):
    pass


def aplatir(image):
    """RVB, la transparence remplacée par FOND (alpha franc : les lueurs ne comptent pas)."""
    a = np.asarray(image.convert("RGBA")).astype(np.int16)
    rvb = a[..., :3].copy()
    rvb[a[..., 3] < 128] = FOND
    return rvb


def luminance(rvb):
    return rvb @ np.array([0.299, 0.587, 0.114])


def regions(rvb):
    """Traits sombres et plages claires, étiquetés. Le fond transparent n'est ni l'un ni l'autre."""
    sombre = luminance(rvb) < SOMBRE
    fond = np.abs(rvb - np.array(FOND)).sum(-1) < 12
    sombre &= ~fond
    clair = ~sombre & ~fond
    return sombre, ndimage.label(sombre, np.ones((3, 3)))[0], ndimage.label(clair)[0]


def couleur(texte):
    t = texte.lstrip("#")
    return np.array([int(t[i:i + 2], 16) for i in (0, 2, 4)])


def visages(rvb, peaux):
    """Chaque visage : deux taches sombres semblables (yeux), une troisième entre elles un peu dessous (bouche), sur une même peau."""
    _, traits, clairs = regions(rvb)
    h, l = traits.shape
    taches = []
    for n, s in enumerate(ndimage.find_objects(traits), 1):
        ht, lt = s[0].stop - s[0].start, s[1].stop - s[1].start
        if lt < 3 or ht < 2 or max(ht, lt) > 0.2 * max(h, l) or ht > 2.2 * lt or lt > 5 * ht:
            continue
        y0, y1, x0, x1 = max(s[0].start - 3, 0), s[0].stop + 3, max(s[1].start - 3, 0), s[1].stop + 3
        moi = traits[y0:y1, x0:x1] == n
        autour = ndimage.binary_dilation(moi, iterations=3) & ~moi
        pays = clairs[y0:y1, x0:x1][autour]
        pays = pays[pays > 0]
        if not len(pays):
            continue
        num, compte = np.unique(pays, return_counts=True)
        if compte.max() < 0.6 * autour.sum():
            continue
        ton = np.median(rvb[y0:y1, x0:x1][autour & (clairs[y0:y1, x0:x1] == num[compte.argmax()])], axis=0)
        nom = min(peaux, key=lambda p: np.linalg.norm(peaux[p] - ton))
        if np.linalg.norm(peaux[nom] - ton) > ECART_PEAU:
            continue
        cy, cx = (s[0].start + s[0].stop - 1) / 2, (s[1].start + s[1].stop - 1) / 2
        taches.append((cx, cy, lt, ht, num[compte.argmax()], nom))
    propositions = []
    for i, a in enumerate(taches):
        for b in taches[i + 1:]:
            g, d = (a, b) if a[0] < b[0] else (b, a)
            if g[4] != d[4]:
                continue
            ex, ey = d[0] - g[0], d[1] - g[1]
            dist = math.hypot(ex, ey)
            angle = math.degrees(math.atan2(ey, ex))
            if dist < 12 or abs(angle) > PENCHE_MAX:
                continue
            tg, td = max(g[2:4]), max(d[2:4])
            if not (0.6 < tg / td < 1.67 and 0.12 < (tg + td) / 2 / dist < 0.55):
                continue
            for m in taches:
                if m is a or m is b or m[4] != g[4]:
                    continue
                mx, my = m[0] - (g[0] + d[0]) / 2, m[1] - (g[1] + d[1]) / 2
                u, v = (mx * ex + my * ey) / dist**2, (-mx * ey + my * ex) / dist**2
                if abs(u) < 0.22 and -0.02 < v < 0.5 and m[2] / dist < 0.6:
                    propositions.append((abs(u) + abs(math.log(tg / td)), g, d, dist, angle, g[5], m))
    pris, sortie = set(), []
    for _, g, d, dist, angle, nom, m in sorted(propositions, key=lambda p: p[0]):
        if pris & {g, d, m}:
            continue
        pris |= {g, d, m}
        sortie.append({"nom": nom, "milieu": ((g[0] + d[0]) / 2, (g[1] + d[1]) / 2), "yeux": dist, "angle": angle})
    return sorted(sortie, key=lambda v: v["milieu"][0])


def redresser(rvb, visage):
    """L'image tournée et mise à l'échelle : yeux à l'horizontale, à YEUX px l'un de l'autre, leur milieu en CENTRE."""
    e = visage["yeux"] / YEUX
    c, s = math.cos(math.radians(visage["angle"])) * e, math.sin(math.radians(visage["angle"])) * e
    mx, my = visage["milieu"]
    coef = (c, -s, mx + 0.5 - c * CENTRE[0] + s * CENTRE[1], s, c, my + 0.5 - s * CENTRE[0] - c * CENTRE[1])
    image = Image.fromarray(rvb.astype(np.uint8))
    return np.asarray(image.transform(CADRE, Image.AFFINE, coef, Image.BICUBIC, fillcolor=FOND)).astype(np.int16)


def course(ligne, depart, pas):
    """Dernier indice atteint depuis `depart` sans quitter la plage."""
    i = depart
    while 0 <= i + pas < len(ligne) and ligne[i + pas]:
        i += pas
    return i


def suite(valeurs, saut):
    """Coupe une suite de (u, v) là où v saute."""
    morceaux = []
    for u, v in valeurs:
        if morceaux and abs(morceaux[-1][-1][1] - v) <= saut and abs(morceaux[-1][-1][0] - u) <= 4:
            morceaux[-1].append((u, v))
        else:
            morceaux.append([(u, v)])
    return morceaux


def mesurer(rvb, visage, peau, atteinte=0.3):
    """Mesures d'une tête, en px de l'image redressée. Lève Illisible quand un des quatre bords manque."""
    vue = redresser(rvb, visage)
    sombre, traits, clairs = regions(vue)
    cx, cy = CENTRE
    # la peau du visage : la plage claire la plus présente autour des yeux
    zone = clairs[cy - 70:cy + 40, cx - 100:cx + 100]
    n = np.bincount(zone[zone > 0]).argmax()
    tete = clairs == n
    # yeux, bouche et joues cernées ne sont pas un bord
    for k in np.unique(traits[cy - 45:cy + 90, cx - 115:cx + 115]):
        if k:
            ys, xs = np.nonzero(traits == k)
            if xs.max() - xs.min() < 130 and ys.max() - ys.min() < 110:
                ici = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                tete[ici] |= ndimage.binary_fill_holes(traits[ici] == k)
    large = np.s_[cy - 150:cy + 200, cx - 250:cx + 250]
    bouche = np.s_[110:260, 150:350]  # dans `large` : autour des yeux et de la bouche
    tete[large][bouche] |= ndimage.binary_fill_holes(tete[large])[bouche]
    tete[cy - 30:cy + 30, cx - 100:cx + 100] |= clairs[cy - 30:cy + 30, cx - 100:cx + 100] > 0

    # largeur : le plus loin de chaque côté, des tempes au bas des joues
    lignes = [y for y in range(cy - 130, cy + 85) if tete[y, cx]]
    if len(lignes) < 100:
        raise Illisible("visage caché")
    gauche = min(course(tete[y], cx, -1) for y in lignes)
    droite = max(course(tete[y], cx, 1) for y in lignes)
    if gauche <= 1 or droite >= CADRE[0] - 2:
        raise Illisible("contour ouvert sur le côté")
    larg = droite - gauche
    milieu = (gauche + droite) // 2

    # sommet : le plus haut entre les oreilles
    colonnes = [x for x in range(int(milieu - 0.12 * larg), int(milieu + 0.12 * larg)) if tete[cy - 60, x]]
    hauts = [course(tete[:, x], cy - 60, -1) for x in colonnes]
    if not hauts or min(hauts) <= 1:
        raise Illisible("crâne ouvert ou hors de l'image")
    crane = min(hauts)
    # épaisseur du trait : la médiane, une oreille noire qui le touche l'allongerait
    trait = int(np.median([y - course(sombre[:, x], y, -1) for x, y in zip(colonnes, hauts)]))
    if not 1 <= trait <= 0.05 * larg:
        raise Illisible("pas de trait net au sommet du crâne")

    # oreilles : sans elles, un nuage ou un soleil qui sourit passerait pour un ours
    oreilles = 0
    for cote in (-1, 1):
        ox, oy = milieu + cote * 0.385 * larg, crane + 0.09 * larg
        r = 0.06 * larg
        meilleur = 0
        for dx in (-0.06, 0, 0.06):
            for dy in (-0.07, 0, 0.07):
                x, y = int(ox + dx * larg), int(oy + dy * larg)
                carre = sombre[max(int(y - r), 0):int(y + r), max(int(x - r), 0):int(x + r)]
                meilleur = max(meilleur, carre.mean() if carre.size else 0)
        oreilles += meilleur > 0.6
    if not oreilles:
        raise Illisible("aucune oreille : pas un ours")

    menton, fin = chercher_menton(vue, tete, sombre, cy, milieu, larg, peau, atteinte)
    m = {"gauche": gauche - trait, "droite": droite + trait, "crane": crane - trait, "menton": menton, "fin": fin, "milieu": milieu,
         "trait": trait, "angle": visage["angle"], "vue": vue}
    m["largeur"] = m["droite"] - m["gauche"] + 1
    m["hauteur"] = menton - m["crane"]
    m["tete"] = m["hauteur"] / m["largeur"]
    m["largeur_px"] = m["largeur"] * visage["yeux"] / YEUX
    if m["largeur_px"] < TETE_MIN:
        raise Illisible(f"tête de {m['largeur_px']:.0f} px, trop petite")
    m["corps"], m["pourquoi"], m["pieds"] = mesurer_corps(vue, sombre, clairs, m, peau)
    return m


def chercher_menton(vue, tete, sombre, cy, milieu, larg, peau, atteinte):
    """Haut du trait du menton. Chaque côté suit le trait de la joue vers le milieu : Bubu a le cou ouvert, son trait s'arrête avant.
    `atteinte` : jusqu'où le trait va vers le milieu (part de la largeur) ; arrêté avant, ce n'est encore que la joue.
    Un trait qui remonte (patte, bras) ou qui borde un objet n'est pas un menton : l'autre côté répond ; s'ils se contredisent, on ne
    juge pas."""
    bouts, fins = [], []
    for cote in (-1, 1):
        points = []
        for u in range(int(0.30 * larg), -1, -2):
            x = milieu + cote * u
            if tete[cy + 45, x]:
                points.append((u, course(tete[:, x], cy + 45, 1)))
        for morceau in suite(points, 0.02 * larg):
            v = np.array([p[1] for p in morceau])
            if len(v) * 2 < 0.06 * larg:
                continue
            creux = int(v.argmax())
            apres = v[creux] - v[creux:].min()
            if apres > 0.05 * larg:  # un objet coupe net le trait après son point bas : on garde ce qui précède
                entier = morceau[creux][0] <= 0.2 * larg
            else:
                entier = apres <= RIDE * larg and morceau[-1][0] <= atteinte * larg
            monte = (np.maximum.accumulate(v[:creux + 1]) - v[:creux + 1]).max() <= RIDE * larg
            if entier and monte and borde_le_corps(vue, sombre, morceau[:creux + 1], milieu, cote, larg, peau):
                bouts.append(int(v.max()))
                fins.append(morceau[-1][0] / larg)
            break
    if not bouts:
        raise Illisible("menton caché")
    if len(bouts) == 2 and abs(bouts[0] - bouts[1]) > DESACCORD * larg:
        raise Illisible("menton coupé d'un côté (bras ou objet devant)")
    return max(bouts), max(fins)


def borde_le_corps(vue, sombre, morceau, milieu, cote, larg, peau):
    """Sous le trait : la peau du corps, l'écharpe noire, ou rien (tête seule). Une autre couleur : un objet cache le menton."""
    bon = 0
    for u, v in morceau:
        x = milieu + cote * u
        y = course(sombre[:, x], v + 1, 1) + 5
        ton = vue[min(y, CADRE[1] - 1), x]
        bon += y - v > 0.1 * larg or np.linalg.norm(ton - peau) < ECART_PEAU or np.abs(ton - np.array(FOND)).sum() < 40
    return bon >= 0.5 * len(morceau)


def mesurer_corps(vue, sombre, clairs, m, peau):
    """(tête / hauteur totale, raison du non jugé, bas des pieds)."""
    if abs(m["angle"]) > PENCHE_DEBOUT:
        return None, "tête penchée", None
    larg, milieu = m["largeur"], m["milieu"]
    y0 = m["menton"]
    bande = clairs[int(y0 + 0.12 * larg):int(y0 + 0.32 * larg), int(milieu - 0.15 * larg):int(milieu + 0.15 * larg)]
    if not (bande > 0).any():
        return None, "corps absent", None
    n = np.bincount(bande[bande > 0]).argmax()
    corps = clairs == n
    if np.linalg.norm(np.median(vue[corps], axis=0) - peau) > ECART_PEAU:
        return None, "corps caché", None
    bas = {}
    for x in range(int(milieu - 0.36 * larg), int(milieu + 0.36 * larg)):
        ys = np.nonzero(corps[int(y0):, x])[0]
        if len(ys):
            bas[x] = int(y0) + ys[-1]
    centre = [v for x, v in bas.items() if abs(x - milieu) < 0.06 * larg]
    cotes = [[(v, x) for x, v in bas.items() if 0.08 * larg < c * (x - milieu)] for c in (-1, 1)]
    if not centre or not all(cotes):
        return None, "jambes non trouvées", None
    entre, jambes = float(np.median(centre)), [max(c) for c in cotes]
    if min(j[0] for j in jambes) - entre < 0.035 * larg:
        return None, "assis, ou jambes non séparées", None
    # debout, deux jambes étroites et écartées ; assis de face, deux cuisses larges qui se touchent presque
    rang = corps[int(entre + 0.012 * larg)]
    bords = [x for x in range(int(milieu - 0.6 * larg), int(milieu + 0.6 * larg)) if rang[x] != rang[x - 1]]
    if len(bords) != 4 or bords[2] - bords[1] < 0.10 * larg or max(bords[1] - bords[0], bords[3] - bords[2]) > 0.23 * larg:
        return None, "assis, ou jambes non séparées", None
    if abs(jambes[0][0] - jambes[1][0]) > 0.04 * larg:
        return None, "une jambe levée ou cachée", None
    pieds = []
    for v, x in jambes:
        y = course(sombre[:, x], v + 1, 1) if sombre[v + 1:v + 3, x].any() else v
        pieds.append(min(y, v + int(0.09 * larg)))
    if max(pieds) >= CADRE[1] - 2:
        return None, "pieds hors de l'image", None
    return m["hauteur"] / (max(pieds) - m["crane"] + 1), None, max(pieds)


def lire_reglage(chemin):
    """Réglage du projet : le modèle (chemin relatif au fichier, ou à la `racine` qu'il nomme), les peaux, les seuils."""
    chemin = Path(chemin)
    r = json.loads(chemin.read_text(encoding="utf-8"))
    modele = (chemin.parent / r.get("racine", ".") / r["modele"]).resolve()
    peaux = {nom: couleur(p["peau"]) for nom, p in r["personnages"].items()}
    return modele, peaux, {**SEUILS, **r.get("seuils", {})}


def lire_modele(chemin, peaux):
    rvb = aplatir(Image.open(chemin))
    mesures = {}
    for v in visages(rvb, peaux):
        mesures.setdefault(v["nom"], mesurer(rvb, v, peaux[v["nom"]]))
    manque = [n for n in peaux if n not in mesures or mesures[n]["corps"] is None]
    if manque:
        raise Illisible(f"modèle {chemin} : {', '.join(manque)} non mesuré debout")
    return mesures


def juger(rvb, modele, peaux, attendus, seuil):
    """Une ligne par tête : verdict bon, refusé, non jugé (trouvée, pas mesurable) ou non lu (attendue, pas trouvée)."""
    lignes = []
    for v in visages(rvb, peaux):
        nom = v["nom"]
        try:
            m = mesurer(rvb, v, peaux[nom], modele[nom]["fin"] + 0.04)
        except Illisible as e:
            lignes.append({"nom": nom, "verdict": "écarté" if "pas un ours" in str(e) else "non jugé", "raison": str(e)})
            continue
        ecarts = {"tete": m["tete"] / modele[nom]["tete"] - 1}
        if m["corps"] is not None:
            ecarts["corps"] = m["corps"] / modele[nom]["corps"] - 1
        mauvais = [k for k, e in ecarts.items() if abs(e) > seuil]
        lignes.append({"nom": nom, "verdict": "refusé" if mauvais else "bon", "ecarts": ecarts, "mesure": m, "mauvais": mauvais})
    for nom in peaux:
        trouves = sum(x["nom"] == nom and x["verdict"] != "écarté" for x in lignes)
        for _ in range(attendus.count(nom) - trouves):
            lignes.append({"nom": nom, "verdict": "non lu", "raison": "visage non trouvé"})
    return lignes


def dire(ligne):
    if "mesure" not in ligne:
        return f"{ligne['nom']:6} {ligne['verdict'].upper()} : {ligne['raison']}"
    m, e = ligne["mesure"], ligne["ecarts"]
    tete = f"tête {m['tete']:.3f} ({e['tete']:+.1%})"
    corps = f"corps {m['corps']:.3f} ({e['corps']:+.1%})" if "corps" in e else f"corps non jugé ({m['pourquoi']})"
    return f"{ligne['nom']:6} {ligne['verdict'].upper():6} {tete}, {corps}, axe {m['angle']:+.0f}°"


def dessiner(lignes, sortie):
    """Les mesures posées sur l'image redressée : ce qu'on regarde pour croire le verdict."""
    vues = []
    for x in lignes:
        if "mesure" not in x:
            continue
        m = x["mesure"]
        im = Image.fromarray(m["vue"].astype(np.uint8))
        d = ImageDraw.Draw(im)
        for y in (m["crane"], m["menton"], m["pieds"]):
            if y:
                d.line((m["gauche"] - 60, y, m["droite"] + 60, y), fill=(255, 0, 0), width=3)
        for cote in (m["gauche"], m["droite"]):
            d.line((cote, m["crane"], cote, m["menton"]), fill=(0, 0, 255), width=3)
        d.text((10, 10), dire(x), fill=(255, 0, 0), font_size=24)
        vues.append(im.resize((CADRE[0] // 2, CADRE[1] // 2)))
    if vues:
        planche = Image.new("RGB", (sum(v.width for v in vues), vues[0].height))
        for i, v in enumerate(vues):
            planche.paste(v, (i * v.width, 0))
        planche.save(sortie)


def verifier(chemin, modele, peaux, attendus, seuils, controle=None):
    """Juge chaque image du fichier ; rend toutes les lignes. La première image est au repos, les suivantes en mouvement."""
    toutes = []
    with Image.open(chemin) as source:
        images = [aplatir(f) for f in ImageSequence.Iterator(source)]
    print(f"{chemin} ({len(images)} image{'s' * (len(images) > 1)})")
    for i, rvb in enumerate(images, 1):
        lignes = juger(rvb, modele, peaux, attendus, seuils["repos" if i == 1 else "mouvement"])
        for x in lignes:
            print(f"  {i:2} {dire(x)}")
        if controle:
            dessiner(lignes, Path(controle) / f"{Path(chemin).stem}-{Path(chemin).suffix[1:]}-{i:02}.png")
        toutes += [{**x, "image": i} for x in lignes if x["verdict"] != "écarté"]
    juges = [x for x in toutes if "mesure" in x]
    sans = sorted({x["image"] for x in toutes if "mesure" not in x})
    sans_corps = sum("corps" not in x["ecarts"] for x in juges)
    if juges:
        pire = max(juges, key=lambda x: max(map(abs, x["ecarts"].values())))
        cle = max(pire["ecarts"], key=lambda k: abs(pire["ecarts"][k]))
        bilan = f"pire écart {pire['ecarts'][cle]:+.1%} ({cle}, {pire['nom']}, image {pire['image']})"
    else:
        bilan = "aucune tête jugée"
    print(f"  = {bilan} ; {len(juges)} têtes jugées, {sum(x['verdict'] == 'refusé' for x in juges)} refusées ; "
          f"{len(toutes) - len(juges)} têtes non jugées ou non lues{f' (images {sans})' if sans else ''} ; corps non jugés : {sans_corps}")
    return toutes


def code(lignes):
    verdicts = {x["verdict"] for x in lignes}
    return 1 if "refusé" in verdicts else 0 if verdicts == {"bon"} else 3


def main(argv=None):
    a = argparse.ArgumentParser(description="Proportions de Yier et Bubu contre le modèle du projet.")
    a.add_argument("images", nargs="+")
    a.add_argument("--reglage", required=True, help="JSON du projet : modele, personnages, seuils")
    a.add_argument("--personnages", help="ceux que l'image doit montrer (défaut : tous ceux du réglage, une fois ; yier,yier,bubu : deux Yier)")
    a.add_argument("--repos", type=float)
    a.add_argument("--mouvement", type=float)
    a.add_argument("--controle", help="dossier où dessiner les mesures")
    o = a.parse_args(argv)
    try:
        chemin, peaux, seuils = lire_reglage(o.reglage)
        modele = lire_modele(chemin, peaux)
    except (OSError, ValueError, KeyError, Illisible) as e:
        print(f"réglage illisible : {e!r}", file=sys.stderr)
        return 2
    attendus = o.personnages.split(",") if o.personnages else list(peaux)
    if inconnus := [n for n in attendus if n not in peaux]:
        print(f"personnages absents du réglage : {', '.join(inconnus)}", file=sys.stderr)
        return 2
    seuils.update({k: v for k, v in (("repos", o.repos), ("mouvement", o.mouvement)) if v is not None})
    if o.controle:
        Path(o.controle).mkdir(parents=True, exist_ok=True)
    print("modèle : " + " ; ".join(f"{n} tête {m['tete']:.3f}, corps {m['corps']:.3f}" for n, m in modele.items())
          + f" ; seuils : repos {seuils['repos']:.0%}, mouvement {seuils['mouvement']:.0%}")
    lignes = []
    for image in o.images:
        try:
            lignes += verifier(image, modele, peaux, attendus, seuils, o.controle)
        except (OSError, UnidentifiedImageError) as e:
            print(f"{image}\n  NON LU : {e}")
            lignes.append({"nom": "?", "verdict": "non lu"})
    sortie = code(lignes)
    print({0: "BON", 1: "REFUSÉ", 3: "INCOMPLET : des têtes attendues n'ont pas été jugées, les regarder à l'œil"}[sortie])
    return sortie


if __name__ == "__main__":
    sys.exit(main())
