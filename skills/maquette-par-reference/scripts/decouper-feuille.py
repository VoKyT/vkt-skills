"""Coupe une feuille de neuf miniatures (grille de 3 × 3 pages) à ses gouttières blanches.

    decouper-feuille.py <feuille.png> <dossier> [--grille 2x2] [--premier 5] [--egales]

Écrit <dossier>/miniature-1.png à miniature-9.png (de gauche à droite, puis de haut en bas ; -5 à -8 avec --grille 2x2 --premier 5), sans redimensionner, les
bords blancs de chaque case retirés ; feuille-numerotee.png : la feuille, le numéro de chaque case écrit dans une bande
blanche au-dessus d'elle, pour que Voky choisisse par le numéro ; rangee-1.png à rangee-3.png : ses rangées, pour la
regarder rangée par rangée (une moitié de feuille tranchait la rangée du milieu, 2026-11-21). Code 1, rien d'écrit, si la feuille n'a pas exactement deux gouttières intérieures dans
chaque sens (cases décalées, gouttière absente, colonne de nuage blanche sur toute la hauteur) : repli `--egales`, qui
coupe en neuf cases égales, miniatures à regarder avant d'envoyer la feuille. Une gouttière se cherche blanche sur 98 % de la
feuille, puis, si le compte n'y est pas, sur 90 % (la lueur d'un élément peut la traverser) ; le second essai se dit.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

COLONNES, RANGEES = 3, 3  # la grille par défaut (Voky, 2026-11-21 : « je veux 9 miniatures, donc une grille de 3×3 cases ») ; --grille 2x2
# pour les deux feuilles de quatre de l'écran 2 (2026-11-25)
BLEU = (0, 88, 224)  # #0058e0, la couleur de l'interface (Voky, « 1b », 2026-11-21)
BANDE = 96  # hauteur de la bande blanche ajoutée au-dessus de chaque rangée, qui porte les numéros


def blanches(rgb, axe, part, seuil):
    """Masque des colonnes (axe 0) ou des rangées (axe 1) dont `part` des pixels ont leurs trois canaux à `seuil` ou plus."""
    blanc = (rgb >= seuil).all(axis=2)
    return blanc.mean(axis=axe) >= part


def gouttieres(rgb, sens, part=0.98, seuil=235, largeur_min=1, ecart_max=40):
    """Bandes claires [a, b) d'au moins `largeur_min` px qui traversent toute la feuille : verticales pour `sens` 'x' (positions
    en x), horizontales pour 'y'. Deux bandes à `ecart_max` px ou moins l'une de l'autre n'en font qu'une (une gouttière coupée
    par un liseré) ; une bande à moins d'un neuvième de la feuille d'un bord n'en est pas une (le filet blanc qui traverse les
    trois barres de navigation du haut, feuille de Recrutez, 2026-11-22), ni une qui touche un bord (marges)."""
    ligne = blanches(rgb, 0 if sens == "x" else 1, part, seuil)
    n = len(ligne)
    bandes, i = [], 0
    while i < n:
        if not ligne[i]:
            i += 1
            continue
        a = i
        while i < n and ligne[i]:
            i += 1
        if i - a >= largeur_min and a > 0 and i < n:
            if bandes and a - bandes[-1][1] <= ecart_max:
                bandes[-1] = (bandes[-1][0], i)
            else:
                bandes.append((a, i))
    marge = n // 9
    return [(a, b) for a, b in bandes if a >= marge and b <= n - marge]


PART_REPLI = 0.9  # second essai : une lueur traversait la gouttière (feuille de Recrutez, 2026-11-25 : 95 % de blanc sur la
# largeur, 91 % dans la colonne traversée) ; hors gouttières, 67 % au plus sur cinq feuilles mesurées


def gouttieres_ou_repli(rgb, sens, attendues):
    """Les gouttières à 98 % de blanc ; si leur compte n'est pas `attendues`, celles à `PART_REPLI`, quand leur compte y est."""
    g = gouttieres(rgb, sens)
    if len(g) != attendues and len(r := gouttieres(rgb, sens, part=PART_REPLI)) == attendues:
        print(f"gouttière traversée par un élément : trouvée à {PART_REPLI:.0%} de blanc ({'x' if sens == 'x' else 'y'} {r})")
        return r
    return g


def bornes(longueur, gouttieres):
    """Intervalles [a, b) entre les gouttières, bords de la feuille compris."""
    b = [0] + [v for g in gouttieres for v in g] + [longueur]
    return [(b[i], b[i + 1]) for i in range(0, len(b), 2)]


def inegales(hauteur, gy, tolerance=0.05):
    """Hauteurs des rangées si elles s'écartent de plus de `tolerance` de la plus haute, sinon None : le prompt demande trois
    rangées de même hauteur, et l'outil ne le tient pas toujours (2026-11-21)."""
    h = [b - a for a, b in bornes(hauteur, gy)]
    return h if min(h) < max(h) * (1 - tolerance) else None


def boites(largeur, hauteur, gx, gy):
    """Boîtes (x0, y0, x1, y1) des cases, de gauche à droite puis de haut en bas."""
    return [(x0, y0, x1, y1) for y0, y1 in bornes(hauteur, gy) for x0, x1 in bornes(largeur, gx)]


def rogner(rgb, boite, part=0.98, seuil=235):
    """Retire les rangées et colonnes blanches du bord de la case ; None si elle est toute blanche."""
    x0, y0, x1, y1 = boite
    m = rgb[y0:y1, x0:x1]
    cols = np.flatnonzero(~blanches(m, 0, part, seuil))
    rangs = np.flatnonzero(~blanches(m, 1, part, seuil))
    if not len(cols) or not len(rangs):
        return None
    return (x0 + cols[0], y0 + rangs[0], x0 + cols[-1] + 1, y0 + rangs[-1] + 1)


def numeroter(image, cases, colonnes=COLONNES, premier=1):
    """La feuille numérotée et les boîtes de ses rangées : une bande blanche s'ajoute au-dessus de chaque rangée, et le numéro de
    chaque case s'y écrit, au-dessus d'elle. Rien d'une miniature n'est caché : posée sur la case, la pastille couvrait le logo,
    puis le début du titre (feuilles de l'accueil, 2026-11-21, et de l'écran 1 de Recrutez, 2026-11-23)."""
    rangees = [cases[i:i + colonnes] for i in range(0, len(cases), colonnes)]
    hauts = [(min(c[1] for c in r), max(c[3] for c in r)) for r in rangees]
    out = Image.new("RGB", (image.width, sum(y1 - y0 + BANDE for y0, y1 in hauts)), "white")
    d = ImageDraw.Draw(out)
    police = ImageFont.load_default(size=int(BANDE * 0.6))
    boites, y, k = [], 0, premier - 1
    for r, (y0, y1) in zip(rangees, hauts):
        out.paste(image.crop((0, y0, image.width, y1)), (0, y + BANDE))
        for x0, _, x1, _ in r:
            k += 1
            cx = (x0 + x1) // 2
            d.rounded_rectangle((cx - BANDE, y + 8, cx + BANDE, y + BANDE - 8), radius=BANDE // 3, fill=BLEU)
            d.text((cx, y + BANDE // 2), str(k), fill="white", font=police, anchor="mm")
        boites.append((0, y, image.width, y + BANDE + y1 - y0))
        y += BANDE + y1 - y0
    return out, boites


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("feuille")
    p.add_argument("dossier")
    p.add_argument("--egales", action="store_true", help="cases égales, sans chercher les gouttières")
    p.add_argument("--grille", default=f"{COLONNES}x{RANGEES}", help="colonnes x rangées (3x3 par défaut ; 2x2 pour une feuille de quatre)")
    p.add_argument("--premier", type=int, default=1, help="numéro de la première case (5 pour la seconde feuille de quatre)")
    a = p.parse_args()
    # registre des pics de mémoire (creneau/inscrire.py), après le contrôle d'usage ; code 1 (sans gouttières) compte comme mesure
    sys.path.append(str(Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire((0, 1))
    colonnes, rangs = (int(v) for v in a.grille.lower().split("x"))

    image = Image.open(a.feuille).convert("RGB")
    rgb = np.asarray(image)
    hauteur, largeur = rgb.shape[:2]
    if a.egales:
        gx = [(largeur * c // colonnes,) * 2 for c in range(1, colonnes)]
        gy = [(hauteur * r // rangs,) * 2 for r in range(1, rangs)]
        cases = boites(largeur, hauteur, gx, gy)
    else:
        # Les rangées d'abord, puis les gouttières verticales de chaque rangée : la grille peinte n'est pas toujours alignée
        # d'une rangée à l'autre (feuille de Recrutez, 2026-11-23 : x 1 186 dans la rangée 1, x 1 225 dans les deux autres).
        gy = gouttieres_ou_repli(rgb, "y", rangs - 1)
        if len(gy) != rangs - 1:
            print(f"gouttières horizontales : {len(gy)} {gy} au lieu de {rangs - 1} ; rien d'écrit (repli : --egales)",
                  file=sys.stderr)
            return 1
        cases = []
        for r, (y0, y1) in enumerate(bornes(hauteur, gy), 1):
            gx = gouttieres_ou_repli(rgb[y0:y1], "x", colonnes - 1)
            if len(gx) != colonnes - 1:
                print(f"rangée {r} : {len(gx)} gouttières verticales {gx} au lieu de {colonnes - 1} ; rien d'écrit "
                      f"(repli : --egales)", file=sys.stderr)
                return 1
            cases += [(x0, y0, x1, y1) for x0, x1 in bornes(largeur, gx)]
    if (h := inegales(hauteur, gy)):
        print(f"rangées inégales : {', '.join(map(str, h))} px (le prompt demande la même hauteur ; à dire à Voky)")
    rognes = [rogner(rgb, b) for b in cases]
    if any(r is None for r in rognes):
        print(f"une case est toute blanche : {cases} ; rien d'écrit", file=sys.stderr)
        return 1
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    for k, b in enumerate(rognes, a.premier):
        image.crop(tuple(int(v) for v in b)).save(dossier / f"miniature-{k}.png")
        print(f"miniature-{k}.png  x {b[0]}-{b[2]}  y {b[1]}-{b[3]}  ({b[2] - b[0]} × {b[3] - b[1]})")
    numerotee, rangees = numeroter(image, rognes, colonnes, a.premier)
    numerotee.save(dossier / "feuille-numerotee.png")
    print("feuille-numerotee.png")
    for r, boite in enumerate(rangees, 1):
        numerotee.crop(boite).save(dossier / f"rangee-{r}.png")
        print(f"rangee-{r}.png  ({boite[3] - boite[1] - BANDE} px de haut)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
